import csv
from pathlib import Path

import pytest

from src.ocr.recognizer import recognize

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
VALID_STATUSES = {"answered", "blank", "technical_error"}
VALID_LEVELS = {"Low", "Medium", "High"}


def test_tc06():
    """TC06: Kiểm tra file kết quả OCR thật (1.500 ảnh test, đúng header, không trùng lặp)."""
    results_path = Path("evidence/ocr/results.csv")
    assert results_path.exists(), "Chưa có file evidence/ocr/results.csv"

    with results_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == EXPECTED_HEADER, f"Header sai: {reader.fieldnames}"
        rows = list(reader)

    assert len(rows) == 1500, f"Kỳ vọng 1500 dòng nhưng có {len(rows)}"

    seen_ids = set()
    level_counts = {"Low": 0, "Medium": 0, "High": 0}

    for row in rows:
        sample_id = row["sample_id"]
        assert sample_id, "sample_id bị rỗng"
        assert sample_id not in seen_ids, f"Trùng sample_id: {sample_id}"
        seen_ids.add(sample_id)

        assert row["method"] == "OCR", f"method không hợp lệ: {row['method']}"
        assert row["level"] in VALID_LEVELS, f"level không hợp lệ: {row['level']}"
        level_counts[row["level"]] += 1

        status = row["status"]
        assert status in VALID_STATUSES, f"status không hợp lệ: {status}"

        if status == "answered":
            assert row["prediction"] != "", f"answered nhưng prediction rỗng: {sample_id}"
            assert row["correct"] in {"0", "1"}
            assert float(row["duration_ms"]) >= 0
        elif status == "blank":
            assert row["prediction"] == "", f"blank nhưng prediction khác rỗng: {sample_id}"
            assert row["correct"] == "0"
            assert float(row["duration_ms"]) >= 0
        elif status == "technical_error":
            assert row["prediction"] == ""
            assert row["correct"] == ""
            assert row["duration_ms"] == ""

    assert level_counts == {"Low": 500, "Medium": 500, "High": 500}, f"Phân bố mức sai: {level_counts}"


def test_tc07(tmp_path: Path):
    """TC07: Thiếu file ảnh đầu vào -> ném FileNotFoundError."""
    missing_file = tmp_path / "does_not_exist.png"
    with pytest.raises(FileNotFoundError):
        recognize(missing_file)


def test_tc08(tmp_path: Path):
    """TC08: Ảnh hỏng/sai định dạng -> ném ValueError."""
    corrupt_file = tmp_path / "corrupt.png"
    corrupt_file.write_bytes(b"not a valid image content")
    with pytest.raises(ValueError):
        recognize(corrupt_file)