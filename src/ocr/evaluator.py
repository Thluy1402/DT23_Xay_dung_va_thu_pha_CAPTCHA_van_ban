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

if os.name == "nt":
    import ctypes
    from ctypes import wintypes

    _GENERIC_WRITE = 0x40000000
    _DELETE = 0x00010000
    _CREATE_NEW = 1
    _FILE_ATTRIBUTE_NORMAL = 0x80
    _INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value
    _ERROR_FILE_EXISTS = 80
    _ERROR_ALREADY_EXISTS = 183
    _FILE_DISPOSITION_INFO_CLASS = 4

    class _FILE_DISPOSITION_INFO(ctypes.Structure):
        _fields_ = [("DeleteFile", ctypes.c_ubyte)]

    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]
    _kernel32.CreateFileW.restype = wintypes.HANDLE
    _kernel32.WriteFile.argtypes = [
        wintypes.HANDLE,
        wintypes.LPCVOID,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        wintypes.LPVOID,
    ]
    _kernel32.WriteFile.restype = wintypes.BOOL
    _kernel32.FlushFileBuffers.argtypes = [wintypes.HANDLE]
    _kernel32.FlushFileBuffers.restype = wintypes.BOOL
    _kernel32.SetFileInformationByHandle.argtypes = [
        wintypes.HANDLE,
        ctypes.c_int,
        wintypes.LPVOID,
        wintypes.DWORD,
    ]
    _kernel32.SetFileInformationByHandle.restype = wintypes.BOOL
    _kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    _kernel32.CloseHandle.restype = wintypes.BOOL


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


def _win_long_path(path: Path) -> str:
    resolved = str(path.resolve())
    if len(resolved) >= 240 and not resolved.startswith("\\\\?\\"):
        return "\\\\?\\" + resolved
    return resolved


def _set_delete_disposition(handle: int, delete: bool) -> None:
    """Bật/tắt cờ xóa khi đóng trên chính handle độc quyền NTFS (không thao tác theo đường dẫn)."""
    if os.name != "nt":
        raise NotImplementedError("Chỉ hỗ trợ Windows NTFS.")
    info = _FILE_DISPOSITION_INFO(1 if delete else 0)
    ok = _kernel32.SetFileInformationByHandle(
        handle,
        _FILE_DISPOSITION_INFO_CLASS,
        ctypes.byref(info),
        ctypes.sizeof(info),
    )
    if not ok:
        err = ctypes.get_last_error()
        raise OSError(err, ctypes.FormatError(err))


def _close_win_handle(handle: int) -> None:
    if os.name != "nt":
        raise NotImplementedError("Chỉ hỗ trợ Windows NTFS.")
    if not _kernel32.CloseHandle(handle):
        raise ctypes.WinError(ctypes.get_last_error())


def _create_exclusive_win_file(target_path: Path) -> int:
    """Tạo file mới và giữ khóa độc quyền (dwShareMode=0) trong cùng 1 syscall."""
    if os.name != "nt":
        raise NotImplementedError("Chỉ hỗ trợ Windows NTFS.")
    handle = _kernel32.CreateFileW(
        _win_long_path(target_path),
        _GENERIC_WRITE | _DELETE,
        0,
        None,
        _CREATE_NEW,
        _FILE_ATTRIBUTE_NORMAL,
        None,
    )
    if handle is None or handle == _INVALID_HANDLE_VALUE:
        err = ctypes.get_last_error()
        if err in (_ERROR_FILE_EXISTS, _ERROR_ALREADY_EXISTS):
            raise FileExistsError(
                f"Phát hiện file đích đã tồn tại, hủy để tránh ghi đè: {target_path}"
            )
        raise OSError(err, ctypes.FormatError(err), str(target_path))
    return int(handle)


def _write_and_flush_win_handle(handle: int, src_path: Path) -> None:
    with src_path.open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            offset = 0
            while offset < len(chunk):
                written = wintypes.DWORD(0)
                data = chunk if offset == 0 else chunk[offset:]
                ok = _kernel32.WriteFile(
                    handle,
                    data,
                    len(data),
                    ctypes.byref(written),
                    None,
                )
                if not ok:
                    err = ctypes.get_last_error()
                    raise OSError(err, ctypes.FormatError(err))
                if written.value == 0:
                    raise OSError("WriteFile ghi được 0 byte.")
                offset += written.value
    if not _kernel32.FlushFileBuffers(handle):
        err = ctypes.get_last_error()
        raise OSError(err, ctypes.FormatError(err))


def _publish_bundle_windows(plan: list[tuple[Path, Path]]) -> None:
    """F2a: Công bố cả bộ (error_log -> csv -> metadata) bằng handle độc quyền NTFS.

    Không còn tạo hard link, kiểm tra inode hay xóa file đích theo đường dẫn nên tránh TOCTOU:
    - Khi đang giữ handle với dwShareMode=0, tiến trình khác không thể thay thế/xóa/ghi đè.
    - Rollback chỉ đóng handle đang bật DeleteFile=True để NTFS xóa đúng file object của phiên này.
    - Chỉ khi mọi file đã ghi và flush đủ mới tắt DeleteFile=False rồi đóng (metadata đóng cuối cùng).
    """
    opened: list[tuple[int, Path]] = []
    close_attempts = 0
    try:
        for _, target_path in plan:
            handle = _create_exclusive_win_file(target_path)
            opened.append((handle, target_path))
            _set_delete_disposition(handle, delete=True)

        for (src_path, _), (handle, _) in zip(plan, opened):
            _write_and_flush_win_handle(handle, src_path)

        # The last handle is the commit record. Keep it delete-on-close
        # until every preceding artifact has closed successfully.
        for handle, _ in opened[:-1]:
            _set_delete_disposition(handle, delete=False)

        for handle, target in opened:
            if close_attempts == len(opened) - 1:
                _set_delete_disposition(handle, delete=False)
            # Never retry an ambiguous close: Windows may reuse the handle value.
            close_attempts += 1
            try:
                _close_win_handle(handle)
            except BaseException as error:
                error.add_note(f"CloseHandle failed for {target.name}. Verify publication before reuse.")
                raise
    except BaseException as primary:
        if close_attempts:
            names = ", ".join(path.name for _, path in opened[:close_attempts])
            primary.add_note(f"Already closed or unconfirmed targets (not retried): {names}")

        # Keep the original exception, including interrupts. Only act on handles
        # we still own. This also covers failure of the initial delete flag.
        for handle, target in reversed(opened[close_attempts:]):
            try:
                _set_delete_disposition(handle, delete=True)
            except BaseException as recovery:
                primary.add_note(f"Rollback may leave {target.name}: {recovery!r}")
            finally:
                try:
                    _close_win_handle(handle)
                except BaseException as closing:
                    primary.add_note(f"CloseHandle unconfirmed for {target.name}: {closing!r}")
        raise


def _publish_bundle_posix(plan: list[tuple[Path, Path]]) -> None:
    """Fallback POSIX: công bố theo thứ tự (error_log -> csv -> metadata) bằng O_CREAT|O_EXCL.

    Không ghi đè và không xóa file đích theo đường dẫn để tránh TOCTOU; phiên chạy chỉ coi là
    hoàn tất khi metadata.json mang publication_status='COMPLETE' và khớp SHA-256 của mọi artifact.
    """
    for src_path, target_path in plan:
        fd = os.open(
            str(target_path),
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            0o644,
        )
        with os.fdopen(fd, "wb") as dst:
            with src_path.open("rb") as src:
                while True:
                    chunk = src.read(1024 * 1024)
                    if not chunk:
                        break
                    dst.write(chunk)
            dst.flush()
            os.fsync(dst.fileno())


def _publish_bundle_exclusive(plan: list[tuple[Path, Path]]) -> None:
    if os.name == "nt":
        _publish_bundle_windows(plan)
    else:
        _publish_bundle_posix(plan)


def _publish_no_overwrite(tmp_path: Path, target_path: Path) -> None:
    """Công bố 1 file an toàn không ghi đè, không xóa file tạm (F2b) và không xóa file đích theo đường dẫn."""
    _publish_bundle_exclusive([(tmp_path, target_path)])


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

        if tmp_err is not None:
            tmp_err.write_text("\n".join(errors) + "\n", encoding="utf-8")

        tess_cmd = _resolve_tesseract_cmd(cfg)
        tess_ver = subprocess.check_output([tess_cmd, "--version"], text=True).splitlines()[0]

        csv_sha256 = _sha256_file(tmp_csv)
        artifacts: dict[str, dict[str, str]] = {
            "csv": {"filename": output.name, "sha256": csv_sha256},
        }
        if tmp_err is not None:
            artifacts["error_log"] = {
                "filename": error_log_path.name,
                "sha256": _sha256_file(tmp_err),
            }

        metadata = {
            "publication_status": "COMPLETE",
            "artifacts": artifacts,
            "dataset_identity": local_identity,
            "manifest_sha256": _sha256_file(manifest),
            "common_sha256": _sha256_file(manifest.parent / "common.csv"),
            "method": "OCR",
            "run_id": run_id,
            "total_rows": len(results),
            "technical_errors": len(errors),
            "results_csv_sha256": csv_sha256,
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

        # F2a: Công bố error_log -> csv -> metadata (metadata đóng cuối cùng làm commit record)
        publish_plan: list[tuple[Path, Path]] = []
        if tmp_err is not None:
            publish_plan.append((tmp_err, error_log_path))
        publish_plan.append((tmp_csv, output))
        publish_plan.append((tmp_meta, metadata_path))

        _publish_bundle_exclusive(publish_plan)
    except BaseException:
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