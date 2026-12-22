import csv
import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import pytest
from PIL import Image

from src.ocr.evaluator import evaluate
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


@pytest.mark.parametrize(
    "mock_output,expected_pred",
    [
        (" ab34k \n", "AB34K"),
        ("   \n", ""),
        ("AB3", "AB3"),
    ],
)
def test_fixture_recognize_outputs(tmp_path: Path, mock_output: str, expected_pred: str):
    """Unit test nhanh bằng fixture kiểm tra interface recognize(image, config) -> str."""
    img_path = tmp_path / "sample.png"
    Image.new("RGB", (120, 40), color="white").save(img_path)

    with (
        patch("src.ocr.recognizer._resolve_tesseract_cmd", return_value="tesseract"),
        patch("src.ocr.recognizer.pytesseract.image_to_string", return_value=mock_output),
    ):
        pred = recognize(img_path, {"lang": "eng", "oem": 3, "psm": 7})

    assert isinstance(pred, str)
    assert pred == expected_pred


def test_regression_reject_smoke_manifest_masquerading_as_full(tmp_path: Path):
    """Regression test: chặn lỗi smoke manifest sửa split=test, thiếu common.csv nhưng mang identity full."""
    fake_dir = tmp_path / "fake_smoke"
    fake_dir.mkdir()
    fake_img = fake_dir / "S00001_Low.png"
    Image.new("RGB", (120, 40), color="white").save(fake_img)

    fake_manifest = fake_dir / "manifest.csv"
    with fake_manifest.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["sample_id", "level", "split", "label", "image_path"]
        )
        writer.writeheader()
        writer.writerow(
            {
                "sample_id": "S00001_Low",
                "level": "Low",
                "split": "test",
                "label": "AB34K",
                "image_path": str(fake_img),
            }
        )

    out_csv = tmp_path / "out" / "results.csv"
    fake_identity = {
        "dataset_version": "full-fake",
        "manifest": "0" * 64,
        "common": "1" * 64,
    }
    with patch("src.ocr.evaluator.dataset_identity", return_value=fake_identity):
        with pytest.raises(ValueError, match="common.csv|SHA-256"):
            evaluate(fake_manifest, {"profile": "full"}, "run_fake", out_csv)

    assert not out_csv.exists()
    assert not out_csv.with_name("results.metadata.json").exists()


def test_tc07(tmp_path: Path):
    """TC07: Thiếu file ảnh đầu vào -> ném FileNotFoundError."""
    missing_file = tmp_path / "does_not_exist.png"
    with patch("src.ocr.recognizer._resolve_tesseract_cmd", return_value="tesseract"):
        with pytest.raises(FileNotFoundError):
            recognize(missing_file)


def test_tc08(tmp_path: Path):
    """TC08: Ảnh hỏng/sai định dạng -> ném ValueError."""
    corrupt_file = tmp_path / "corrupt.png"
    corrupt_file.write_bytes(b"not a valid image content")
    with patch("src.ocr.recognizer._resolve_tesseract_cmd", return_value="tesseract"):
        with pytest.raises(ValueError):
            recognize(corrupt_file)


def test_fixture_engine_error(tmp_path: Path):
    """Kiểm tra lỗi engine khi không tìm thấy Tesseract."""
    img_path = tmp_path / "sample.png"
    Image.new("RGB", (120, 40), color="white").save(img_path)
    with patch(
        "src.ocr.recognizer._resolve_tesseract_cmd",
        side_effect=FileNotFoundError("no tesseract"),
    ):
        with pytest.raises(FileNotFoundError):
            recognize(img_path)


@pytest.mark.skipif(
    not (
        Path("evidence/ocr/results.csv").is_file()
        and Path("data/captchas/manifest.csv").is_file()
    ),
    reason="Cần dữ liệu thật data/captchas/manifest.csv và evidence/ocr/results.csv",
)
def test_tc06():
    """TC06: Kiểm tra toàn diện kết quả thật trên 1.500 ảnh test, nhãn manifest, Common Set và metadata."""
    results_path = Path("evidence/ocr/results.csv")
    meta_path = Path("evidence/ocr/results.metadata.json")
    manifest_path = Path("data/captchas/manifest.csv")
    common_path = Path("data/captchas/common.csv")

    assert meta_path.is_file(), "Thiếu evidence/ocr/results.metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    actual_sha = hashlib.sha256(results_path.read_bytes()).hexdigest()
    assert meta["results_csv_sha256"] == actual_sha
    assert meta["method"] == "OCR"

    with manifest_path.open("r", encoding="utf-8", newline="") as f:
        test_map = {r["sample_id"]: r for r in csv.DictReader(f) if r["split"] == "test"}
    assert len(test_map) == 1500

    with results_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == EXPECTED_HEADER
        rows = list(reader)

    assert len(rows) == 1500
    seen_ids = set()
    level_counts = {"Low": 0, "Medium": 0, "High": 0}
    run_ids = set()

    for row in rows:
        sid = row["sample_id"]
        assert sid in test_map, f"sample_id không có trong tập test: {sid}"
        assert sid not in seen_ids, f"Trùng sample_id: {sid}"
        seen_ids.add(sid)

        ref = test_map[sid]
        assert row["level"] == ref["level"]
        assert row["method"] == "OCR"
        run_ids.add(row["run_id"])
        level_counts[row["level"]] += 1

        status = row["status"]
        label = ref["label"].strip().upper()
        if status == "answered":
            assert row["prediction"] != ""
            assert row["correct"] == ("1" if row["prediction"] == label else "0")
            assert float(row["duration_ms"]) >= 0
        elif status == "blank":
            assert row["prediction"] == ""
            assert row["correct"] == "0"
            assert float(row["duration_ms"]) >= 0
        elif status == "technical_error":
            assert row["prediction"] == ""
            assert row["correct"] == ""
            assert row["duration_ms"] == ""
        else:
            pytest.fail(f"status không hợp lệ: {status}")

    assert len(run_ids) == 1
    assert level_counts == {"Low": 500, "Medium": 500, "High": 500}

    if common_path.is_file():
        with common_path.open("r", encoding="utf-8", newline="") as f:
            common_ids = {r["sample_id"] for r in csv.DictReader(f)}
        assert common_ids.issubset(seen_ids), "Thiếu mẫu Common Set trong results.csv"