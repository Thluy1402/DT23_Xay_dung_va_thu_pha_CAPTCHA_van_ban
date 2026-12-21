"""Module: tests/test_ocr.py
Assigned owner: Trung
Responsibility: Kiểm thử ocr
Input: fixture nội bộ
Output: kết quả pytest
Development status: IN_PROGRESS
AI assistance: Codex generated INIT01 under Lũy's direction.
"""

import json
from pathlib import Path

import pytest

from src.ocr.recognizer import recognize


def _load_ocr_config() -> dict:
    config_path = Path("config/ocr.json")
    return json.loads(config_path.read_text(encoding="utf-8"))


@pytest.mark.skip(reason="NOT_IMPLEMENTED: TC06 - chờ manifest test ở T03")
def test_tc06():
    """TODO: OCR mẫu đã biết."""
    raise NotImplementedError


def test_tc07(tmp_path):
    """TC07: OCR thiếu ảnh phải báo FileNotFoundError."""
    missing_file = tmp_path / "does_not_exist.png"
    config = _load_ocr_config()

    with pytest.raises(FileNotFoundError):
        recognize(missing_file, config)


def test_tc08(tmp_path):
    """TC08: OCR ảnh lỗi phải báo lỗi định dạng (ValueError)."""
    corrupt_file = tmp_path / "corrupt.png"
    corrupt_file.write_bytes(b"not a valid png image")
    config = _load_ocr_config()

    with pytest.raises(ValueError):
        recognize(corrupt_file, config)