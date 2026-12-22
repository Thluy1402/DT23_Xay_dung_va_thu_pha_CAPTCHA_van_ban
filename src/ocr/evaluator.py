from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

import pytesseract

from src.common.contracts import read_machine, validate_table
from src.common.utils import dataset_identity, require_same_dataset, resolve_image
from src.ocr.recognizer import _resolve_tesseract_cmd, recognize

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


def _load_manifest(manifest_path: Path) -> list[dict[str, str]]:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Chưa tìm thấy {manifest_path} (cần sinh dataset trước).")
    with manifest_path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _load_ocr_config(config: dict[str, Any] | Path | None) -> dict[str, Any]:
    if config is None:
        config_path = Path("config/ocr.json")
        return json.loads(config_path.read_text(encoding="utf-8"))
    if isinstance(config, Path):
        return json.loads(config.read_text(encoding="utf-8"))
    if isinstance(config, dict):
        return config
    raise TypeError("config phải là dict hoặc Path tới file JSON.")


def evaluate(
    manifest: Path,
    config: dict[str, Any] | Path,
    run_id: str,
    output: Path,
) -> Path:
    """Chạy đánh giá OCR trên tập split=test theo đúng interface và DATA_CONTRACT."""
    manifest = Path(manifest)
    output = Path(output)
    cfg = _load_ocr_config(config)

    # Kiểm tra trùng đường dẫn đầu ra (không ghi đè file kết quả đã có)
    if output.exists():
        raise FileExistsError(f"Đường dẫn đầu ra đã tồn tại: {output}. Hãy dùng run_id hoặc đường dẫn mới.")

    # Xác minh dataset chính thức bằng Common Module
    profile = str(cfg.get("profile", "full"))
    local_identity = dataset_identity(profile)
    ref_checksum_path = Path("evidence/generator/approved/L03/checksums.json")
    if profile == "full" and ref_checksum_path.is_file():
        ref_data = json.loads(ref_checksum_path.read_text(encoding="utf-8"))
        ref_identity = {
            "dataset_version": ref_data["dataset_version"],
            "manifest": ref_data["manifest"],
            "common": ref_data["common"],
        }
        # Chỉ kiểm tra nếu dataset_identity có cùng các khóa
        if set(ref_identity.keys()).issubset(local_identity.keys()):
            require_same_dataset(local_identity, ref_identity)

    all_rows = _load_manifest(manifest)
    test_rows = [r for r in all_rows if r.get("split") == "test"]
    if not test_rows:
        raise ValueError(f"Không có dòng nào có split=test trong {manifest}")

    # Tải common.csv nếu tồn tại để validate_table
    common_path = manifest.parent / "common.csv"
    common_rows: list[dict[str, str]] = []
    if common_path.is_file():
        with common_path.open("r", encoding="utf-8", newline="") as f:
            common_rows = list(csv.DictReader(f))

    output.parent.mkdir(parents=True, exist_ok=True)
    metadata_path = output.with_name(f"{output.stem}.metadata.json")
    error_log_path = output.with_name(f"{output.stem}.errors.log")

    results: list[dict[str, str]] = []
    errors: list[str] = []

    for row in test_rows:
        sample_id = row["sample_id"]
        level = row["level"]
        label = row["label"].strip().upper()
        rel_path = row.get("image_path") or row.get("path") or ""

        try:
            img_path = resolve_image(rel_path)
            pred, duration_ms = recognize(img_path, cfg)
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
            errors.append(f"{sample_id} ({level}): {type(exc).__name__}: {exc}")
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

    # Ghi tạm và kiểm tra lại bằng Common Module (read_machine & validate_table)
    tmp_output = output.with_suffix(".csv.tmp")
    with tmp_output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=EXPECTED_HEADER)
        writer.writeheader()
        writer.writerows(results)

    with tmp_output.open("r", encoding="utf-8", newline="") as f:
        parsed = read_machine(f, "OCR", test_rows)
    validate_table(parsed, "machine", manifest=test_rows, common=common_rows)

    tmp_output.replace(output)

    if errors:
        error_log_path.write_text("\n".join(errors) + "\n", encoding="utf-8")

    # Lấy phiên bản Tesseract thực tế
    tess_cmd = _resolve_tesseract_cmd(cfg)
    tess_ver = subprocess.check_output([tess_cmd, "--version"], text=True).splitlines()[0]

    metadata = {
        "dataset_identity": local_identity,
        "method": "OCR",
        "run_id": run_id,
        "total_rows": len(results),
        "technical_errors": len(errors),
        "results_csv_sha256": _sha256_file(output),
        "ocr_config": cfg,
        "timing_note": "Đo bằng time.perf_counter() sau giải mã PNG vào bộ nhớ, trước chuyển ảnh xám và tiền xử lý (bao gồm thời gian gọi tiến trình con Tesseract).",
        "environment": {
            "python": platform.python_version(),
            "tesseract": tess_ver,
            "pytesseract": pytesseract.__version__,
            "os": platform.platform(),
        },
    }
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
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