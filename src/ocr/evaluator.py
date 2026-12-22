from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import platform
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

import pytesseract
from PIL import Image, UnidentifiedImageError

from src.common.contracts import read_machine, validate_table
from src.common.utils import dataset_identity, require_same_dataset, resolve_image
from src.ocr.recognizer import _resolve_tesseract_cmd, recognize_with_timing

EXPECTED_HEADER = [
    "run_id",
    "sample_id",
    "level",
    "method",
    "prediction",
    "status",
    "correct",
    "duration_ms",
]


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_csv_rows(path: Path, label: str) -> list[dict[str, str]]:
    if not path.is_file():
        raise FileNotFoundError(f"Không tìm thấy {label}: {path}")
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _load_ocr_config(config: dict[str, Any] | Path | None) -> dict[str, Any]:
    if config is None:
        return json.loads(Path("config/ocr.json").read_text(encoding="utf-8"))
    if isinstance(config, Path):
        return json.loads(config.read_text(encoding="utf-8"))
    if isinstance(config, dict):
        return config
    raise TypeError("config phải là dict hoặc Path tới file JSON.")


def _protected_dataset_dirs(manifest: Path) -> list[Path]:
    """F1: Bảo vệ cả thư mục chứa manifest lẫn thư mục dataset chính thức data/captchas."""
    dirs = [manifest.resolve().parent]
    official_dir = Path("data/captchas").resolve()
    if official_dir not in dirs:
        dirs.append(official_dir)
    return dirs


def _assert_outside_datasets(targets: tuple[Path, ...], protected_dirs: list[Path]) -> None:
    """F1: Chặn toàn bộ đường dẫn đầu ra nằm trong bất kỳ thư mục dataset được bảo vệ nào."""
    for target in targets:
        resolved_target = target.resolve()
        for protected in protected_dirs:
            if resolved_target == protected or resolved_target.is_relative_to(protected):
                raise ValueError(
                    f"Không được phép ghi đầu ra bên trong thư mục dataset ({protected}): {resolved_target}"
                )


def _create_unique_temp(parent: Path, prefix: str, suffix: str) -> Path:
    """Tạo file tạm duy nhất thuộc riêng phiên chạy hiện tại, không ghi đè file .tmp có sẵn."""
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=parent,
        prefix=prefix,
        suffix=suffix,
        delete=False,
    ) as tmp:
        return Path(tmp.name)


def _publish_no_overwrite(tmp_path: Path, target_path: Path) -> tuple[int, int]:
    """F2a/F2b: Tạo hard link nguyên tử không ghi đè và trả về (st_dev, st_ino) để định danh quyền sở hữu.

    Không xóa tmp_path tại đây để tránh lỗi dọn file tạm làm rollback không nhất quán giữa CSV và metadata.
    """
    try:
        os.link(tmp_path, target_path)
    except FileExistsError as exc:
        raise FileExistsError(
            f"Phát hiện file đích vừa xuất hiện trước khi công bố, hủy để tránh ghi đè: {target_path}"
        ) from exc
    st = os.lstat(target_path)
    return (st.st_dev, st.st_ino)


def _rollback_owned_file(target_path: Path, expected_id: tuple[int, int]) -> None:
    """F2a: Chỉ xóa file nếu đúng là file do chính phiên chạy hiện tại tạo (khớp st_dev, st_ino)."""
    try:
        st = os.lstat(target_path)
    except FileNotFoundError:
        return
    if (st.st_dev, st.st_ino) == expected_id:
        target_path.unlink(missing_ok=True)


def _decode_image(img_path: Path) -> Image.Image:
    """F4: Giải mã PNG vào bộ nhớ trước khi gọi engine để tách bạch hoàn toàn [IMAGE_ERROR] và [ENGINE_ERROR]."""
    if not img_path.is_file():
        raise FileNotFoundError(f"Không tìm thấy ảnh: {img_path}")
    try:
        with Image.open(img_path) as raw:
            raw.load()
            return raw.copy()
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as exc:
        raise ValueError(f"Ảnh hỏng hoặc sai định dạng: {img_path}") from exc


def _verify_full_dataset_binding(
    manifest: Path,
    cfg: dict[str, Any],
) -> tuple[dict[str, str], list[dict[str, str]], list[dict[str, str]]]:
    """Ràng buộc chặt chẽ manifest thực tế, common.csv và gốc ảnh với dataset_identity('full')."""
    profile = str(cfg.get("profile", "full"))
    local_identity = dataset_identity(profile)

    common_path = manifest.parent / "common.csv"
    if not common_path.is_file():
        raise ValueError(
            f"Thiếu common.csv cạnh manifest ({common_path}). "
            "Không cho phép chạy hoặc gắn nhãn identity full khi thiếu Common Set."
        )

    actual_manifest_sha = _sha256_file(manifest)
    actual_common_sha = _sha256_file(common_path)

    expected_manifest_sha = local_identity.get("manifest") or local_identity.get("manifest_sha256")
    expected_common_sha = local_identity.get("common") or local_identity.get("common_sha256")
    if expected_manifest_sha and actual_manifest_sha != expected_manifest_sha:
        raise ValueError(
            f"manifest SHA-256 không khớp với dataset {profile}! "
            f"Thực tế={actual_manifest_sha}, Kỳ vọng={expected_manifest_sha}"
        )
    if expected_common_sha and actual_common_sha != expected_common_sha:
        raise ValueError(
            f"common.csv SHA-256 không khớp với dataset {profile}! "
            f"Thực tế={actual_common_sha}, Kỳ vọng={expected_common_sha}"
        )

    ref_checksum_path = Path("evidence/generator/approved/L03/checksums.json")
    if profile == "full" and ref_checksum_path.is_file():
        ref_data = json.loads(ref_checksum_path.read_text(encoding="utf-8"))
        if actual_manifest_sha != ref_data["manifest"]:
            raise ValueError(
                f"manifest thực tế ({manifest}) không khớp L03 checksums.json!"
            )
        if actual_common_sha != ref_data["common"]:
            raise ValueError(
                f"common.csv thực tế ({common_path}) không khớp L03 checksums.json!"
            )
        ref_identity = {
            "dataset_version": ref_data["dataset_version"],
            "manifest": ref_data["manifest"],
            "common": ref_data["common"],
        }
        if set(ref_identity.keys()).issubset(local_identity.keys()):
            require_same_dataset(local_identity, ref_identity)

    all_rows = _load_csv_rows(manifest, "manifest")
    test_rows = [r for r in all_rows if r.get("split") == "test"]
    common_rows = _load_csv_rows(common_path, "common.csv")

    if profile == "full":
        if len(test_rows) != 1500:
            raise ValueError(
                f"Tập test của profile full phải có đúng 1.500 ảnh, nhưng nhận được {len(test_rows)}."
            )
        if len(common_rows) != 15:
            raise ValueError(
                f"Common Set của profile full phải có đúng 15 ảnh, nhưng nhận được {len(common_rows)}."
            )

    test_ids = {r["sample_id"] for r in test_rows}
    common_ids = {r["sample_id"] for r in common_rows}
    if not common_ids.issubset(test_ids):
        raise ValueError("Common Set không nằm trọn trong tập test của manifest.")

    return local_identity, test_rows, common_rows


def evaluate(
    manifest: Path,
    config: dict[str, Any] | Path,
    run_id: str,
    output: Path,
) -> Path:
    """Chạy đánh giá OCR theo đúng interface: evaluate(manifest, config, run_id, output) -> Path."""
    manifest = Path(manifest).resolve()
    output = Path(output).resolve()
    cfg = _load_ocr_config(config)

    protected_dirs = _protected_dataset_dirs(manifest)
    metadata_path = output.with_name(f"{output.stem}.metadata.json")
    error_log_path = output.with_name(f"{output.stem}.errors.log")

    # F1: Chặn ghi đầu ra vào cả thư mục chứa manifest lẫn thư mục dataset chính thức data/captchas
    _assert_outside_datasets((output, metadata_path, error_log_path), protected_dirs)

    # Kiểm tra TOÀN BỘ đường dẫn đầu ra trước khi ghi (không ghi đè kết quả cũ)
    for target in (output, metadata_path, error_log_path):
        if target.exists():
            raise FileExistsError(
                f"Đường dẫn đầu ra đã tồn tại: {target}. Hãy dùng run_id hoặc đường dẫn mới."
            )

    # Xác minh toàn vẹn manifest, common.csv và dataset_identity TRƯỚC khi chạy OCR
    local_identity, test_rows, common_rows = _verify_full_dataset_binding(manifest, cfg)

    output.parent.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, str]] = []
    errors: list[str] = []

    for row in test_rows:
        sample_id = row["sample_id"]
        level = row["level"]
        label = row["label"].strip().upper()
        rel_path = row.get("image_path") or row.get("path") or ""

        # F4: Giải mã PNG ngay ở khối IMAGE_ERROR để PNG hỏng không bao giờ bị gắn nhầm ENGINE_ERROR
        try:
            img_path = Path(resolve_image(rel_path))
            decoded_img = _decode_image(img_path)
        except (FileNotFoundError, ValueError, OSError, SyntaxError) as exc:
            errors.append(f"{sample_id} ({level}) [IMAGE_ERROR]: {type(exc).__name__}: {exc}")
            results.append(
                {
                    "run_id": run_id,
                    "sample_id": sample_id,
                    "level": level,
                    "method": "OCR",
                    "prediction": "",
                    "status": "technical_error",
                    "correct": "",
                    "duration_ms": "",
                }
            )
            continue

        try:
            pred, duration_ms = recognize_with_timing(decoded_img, cfg)
            if pred == "":
                status = "blank"
                correct = "0"
            else:
                status = "answered"
                correct = "1" if pred == label else "0"
            results.append(
                {
                    "run_id": run_id,
                    "sample_id": sample_id,
                    "level": level,
                    "method": "OCR",
                    "prediction": pred,
                    "status": status,
                    "correct": correct,
                    "duration_ms": f"{duration_ms:.4f}",
                }
            )
        except Exception as exc:
            errors.append(f"{sample_id} ({level}) [ENGINE_ERROR]: {type(exc).__name__}: {exc}")
            results.append(
                {
                    "run_id": run_id,
                    "sample_id": sample_id,
                    "level": level,
                    "method": "OCR",
                    "prediction": "",
                    "status": "technical_error",
                    "correct": "",
                    "duration_ms": "",
                }
            )

    # F3: Quản lý file tạm ngay trong try...except để dọn sạch kể cả khi lần tạo file tạm sau bị lỗi
    session_temps: list[Path] = []
    published: list[tuple[Path, tuple[int, int]]] = []

    try:
        tmp_csv = _create_unique_temp(output.parent, f".{output.stem}_", ".csv.tmp")
        session_temps.append(tmp_csv)

        tmp_meta = _create_unique_temp(output.parent, f".{output.stem}_", ".metadata.json.tmp")
        session_temps.append(tmp_meta)

        tmp_err: Path | None = None
        if errors:
            tmp_err = _create_unique_temp(output.parent, f".{output.stem}_", ".errors.log.tmp")
            session_temps.append(tmp_err)

        _assert_outside_datasets(tuple(session_temps), protected_dirs)

        with tmp_csv.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=EXPECTED_HEADER)
            writer.writeheader()
            writer.writerows(results)

        with tmp_csv.open("r", encoding="utf-8", newline="") as f:
            parsed = read_machine(f, "OCR", test_rows)
        validate_table(parsed, "machine", manifest=test_rows, common=common_rows)

        tess_cmd = _resolve_tesseract_cmd(cfg)
        tess_ver = subprocess.check_output([tess_cmd, "--version"], text=True).splitlines()[0]

        metadata = {
            "dataset_identity": local_identity,
            "manifest_sha256": _sha256_file(manifest),
            "common_sha256": _sha256_file(manifest.parent / "common.csv"),
            "method": "OCR",
            "run_id": run_id,
            "total_rows": len(results),
            "technical_errors": len(errors),
            "results_csv_sha256": _sha256_file(tmp_csv),
            "ocr_config": cfg,
            "timing_note": "Đo bằng time.perf_counter() sau giải mã PNG vào bộ nhớ, trước chuyển ảnh xám và tiền xử lý (bao gồm thời gian gọi tiến trình con Tesseract).",
            "environment": {
                "python": platform.python_version(),
                "tesseract": tess_ver,
                "pytesseract": pytesseract.__version__,
                "os": platform.platform(),
            },
        }
        tmp_meta.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")

        if tmp_err is not None:
            tmp_err.write_text("\n".join(errors) + "\n", encoding="utf-8")

        # F2a: Công bố toàn bộ bằng os.link và lưu (st_dev, st_ino) để rollback không xóa nhầm file tiến trình khác
        csv_id = _publish_no_overwrite(tmp_csv, output)
        published.append((output, csv_id))

        meta_id = _publish_no_overwrite(tmp_meta, metadata_path)
        published.append((metadata_path, meta_id))

        if tmp_err is not None:
            err_id = _publish_no_overwrite(tmp_err, error_log_path)
            published.append((error_log_path, err_id))
    except Exception:
        for path, owned_id in reversed(published):
            _rollback_owned_file(path, owned_id)
        for p in session_temps:
            try:
                if p.exists():
                    p.unlink(missing_ok=True)
            except OSError:
                pass
        raise
    else:
        # F2b: Chỉ dọn file tạm sau khi TẤT CẢ file đích đã công bố nhất quán.
        # Lỗi dọn file tạm không được rollback bộ CSV + metadata đã công bố hợp lệ.
        for p in session_temps:
            try:
                if p.exists():
                    p.unlink(missing_ok=True)
            except OSError:
                pass

    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy đánh giá OCR trên bộ dữ liệu DT23.")
    parser.add_argument("--manifest", type=Path, default=Path("data/captchas/manifest.csv"))
    parser.add_argument("--config", type=Path, default=Path("config/ocr.json"))
    parser.add_argument(
        "--run-id",
        type=str,
        default=f"ocr_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
    )
    parser.add_argument("--output", type=Path, default=Path("evidence/ocr/results.csv"))
    args = parser.parse_args()

    out = evaluate(args.manifest, args.config, args.run_id, args.output)
    print(f"Đã xuất kết quả OCR tại: {out}")
    print(f"Đã xuất metadata tại: {out.with_name(f'{out.stem}.metadata.json')}")


if __name__ == "__main__":
    main()