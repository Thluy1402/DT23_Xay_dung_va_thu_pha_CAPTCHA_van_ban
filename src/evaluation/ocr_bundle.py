"""OCR publication checks for the locked legacy run and complete v7 bundles."""
import hashlib
import re
from pathlib import Path

from src.common.utils import require_same_dataset

V3_RUN = "ocr_20261222_v3"
V3_CSV = "43c927d71ef284e6634759e9f248140ace68353aaa262b5a25b718a49a522667"
V3_METADATA = "9809dd9e0444b9828400cc0b3ae7ddd63a43b6b9c13f8ed74950b63627024ccf"


def _sha(body):
    return hashlib.sha256(body).hexdigest()


def _artifact(entry, path, body):
    if entry != {"filename": path.name, "sha256": _sha(body)}:
        raise ValueError("OCR artifact name or checksum mismatch")


def verify_ocr(path: Path, raw_metadata: bytes, body: bytes, meta, identity, rows, data):
    """Verify the exact bytes parsed by the reader. Never follow paths from JSON."""
    require_same_dataset(identity, meta.get("dataset_identity"))
    for key in ("manifest_sha256", "common_sha256"):
        if meta.get(key) != identity[key]:
            raise ValueError(f"OCR {key} mismatch")

    expected = {r["sample_id"] for r in data if r["split"] == "test"}
    if not expected or {r["sample_id"] for r in rows} != expected:
        raise ValueError("OCR test set mismatch")
    errors = {(r["sample_id"], r["level"]) for r in rows if r["status"] == "technical_error"}
    for field, count in (("total_rows", len(rows)), ("technical_errors", len(errors))):
        if type(meta.get(field)) is not int or meta[field] != count:
            raise ValueError(f"OCR {field} mismatch")

    if meta["run_id"] == V3_RUN:
        if _sha(body) != V3_CSV or _sha(raw_metadata) != V3_METADATA:
            raise ValueError("OCR v3 requires the exact approved CSV and metadata")
        return

    files = meta.get("artifacts")
    required = {"csv", "error_log"} if errors else {"csv"}
    if (meta.get("publication_status") != "COMPLETE" or
            not isinstance(files, dict) or set(files) != required):
        raise ValueError("OCR publication is incomplete or has unexpected artifacts")
    _artifact(files["csv"], path, body)
    log = path.with_suffix(".errors.log")
    if not errors:
        if log.exists() or log.is_symlink():
            raise ValueError("OCR found undeclared error log")
        return

    if log.is_symlink() or not log.is_file():
        raise ValueError("OCR missing or redirected error log")
    content = log.read_bytes()
    _artifact(files["error_log"], log, content)
    # Engine messages may span lines. Match only the publisher's record prefixes.
    entries = re.findall(r"^(\S+) \((Low|Medium|High)\) \[(?:IMAGE|ENGINE)_ERROR\]: ",
                         content.decode("utf-8"), re.MULTILINE)
    if len(entries) != len(errors) or set(entries) != errors:
        raise ValueError("OCR log does not match technical errors")
