import csv
import hashlib
import json
import multiprocessing
import os
from pathlib import Path
from unittest.mock import patch

import pytest
from PIL import Image

from src.ocr import evaluator
from src.ocr.evaluator import _publish_no_overwrite, evaluate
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


def _worker_case1_replace_after_csv_created(
    out_csv_str: str,
    meta_path_str: str,
    other_csv_str: str,
    go_ev,
    done_ev,
    result_q,
) -> None:
    """Tiến trình B (Windows): tạo metadata để ép conflict và thử thay/xóa CSV ngay sau CreateFileW."""
    if not go_ev.wait(timeout=10):
        result_q.put({"error": "timeout waiting go_ev"})
        done_ev.set()
        return

    out_csv = Path(out_csv_str)
    meta_path = Path(meta_path_str)
    other_csv = Path(other_csv_str)

    meta_path.write_text("other-proc-meta", encoding="utf-8")
    try:
        os.replace(other_csv, out_csv)
        replace_err = None
    except Exception as exc:
        replace_err = type(exc).__name__

    try:
        os.unlink(out_csv)
        unlink_err = None
    except Exception as exc:
        unlink_err = type(exc).__name__

    result_q.put(
        {
            "pid": os.getpid(),
            "replace_err": replace_err,
            "unlink_err": unlink_err,
        }
    )
    done_ev.set()


def _worker_case2_replace_during_rollback(
    out_csv_str: str,
    meta_path_str: str,
    other_csv_str: str,
    create_meta_ev,
    meta_done_ev,
    replace_ev,
    replace_done_ev,
    result_q,
) -> None:
    """Tiến trình B (Windows): tạo metadata để ép rollback, rồi thử thay/xóa CSV ngay trước CloseHandle."""
    if not create_meta_ev.wait(timeout=10):
        result_q.put({"error": "timeout waiting create_meta_ev"})
        meta_done_ev.set()
        replace_done_ev.set()
        return

    out_csv = Path(out_csv_str)
    meta_path = Path(meta_path_str)
    other_csv = Path(other_csv_str)

    meta_path.write_text("other-proc-meta", encoding="utf-8")
    meta_done_ev.set()

    if not replace_ev.wait(timeout=10):
        result_q.put({"error": "timeout waiting replace_ev"})
        replace_done_ev.set()
        return

    try:
        os.replace(other_csv, out_csv)
        replace_err = None
    except Exception as exc:
        replace_err = type(exc).__name__

    try:
        os.unlink(out_csv)
        unlink_err = None
    except Exception as exc:
        unlink_err = type(exc).__name__

    result_q.put(
        {
            "pid": os.getpid(),
            "replace_err": replace_err,
            "unlink_err": unlink_err,
        }
    )
    replace_done_ev.set()


def _prepare_custom_eval_fixture(tmp_path: Path):
    dataset_dir = tmp_path / "dataset"
    dataset_dir.mkdir()
    manifest = dataset_dir / "manifest.csv"
    manifest.write_text("sample_id,level,split,label,image_path\n", encoding="utf-8")
    common = dataset_dir / "common.csv"
    common.write_text("sample_id\n", encoding="utf-8")
    ok_img = dataset_dir / "S1.png"
    Image.new("RGB", (120, 40), color="white").save(ok_img)

    out_dir = tmp_path / "out"
    out_dir.mkdir()
    out_csv = out_dir / "results.csv"

    fake_identity = {
        "dataset_version": "custom-f2a",
        "manifest": "a" * 64,
        "common": "b" * 64,
    }
    test_rows = [
        {
            "sample_id": "S1",
            "level": "Low",
            "split": "test",
            "label": "AB34K",
            "image_path": "S1.png",
        }
    ]
    return manifest, ok_img, out_dir, out_csv, fake_identity, test_rows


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


def test_regression_preserve_preexisting_tmp_file(tmp_path: Path):
    """TEAM-REVIEW-03: File .csv.tmp tồn tại từ trước không được bị ghi đè hoặc xóa khi phiên chạy lỗi."""
    dataset_dir = tmp_path / "dataset"
    dataset_dir.mkdir()
    manifest = dataset_dir / "manifest.csv"
    manifest.write_text("sample_id,level,split,label,image_path\n", encoding="utf-8")
    common = dataset_dir / "common.csv"
    common.write_text("sample_id\n", encoding="utf-8")

    ok_img = dataset_dir / "S1.png"
    Image.new("RGB", (120, 40), color="white").save(ok_img)

    out_dir = tmp_path / "out"
    out_dir.mkdir()
    out_csv = out_dir / "results.csv"
    preexisting_tmp = out_dir / "results.csv.tmp"
    preexisting_tmp.write_text("do-not-touch", encoding="utf-8")

    manifest_sha = hashlib.sha256(manifest.read_bytes()).hexdigest()
    common_sha = hashlib.sha256(common.read_bytes()).hexdigest()
    fake_identity = {
        "dataset_version": "custom-test",
        "manifest": manifest_sha,
        "common": common_sha,
    }
    test_rows = [
        {
            "sample_id": "S1",
            "level": "Low",
            "split": "test",
            "label": "AB34K",
            "image_path": "S1.png",
        }
    ]

    with (
        patch("src.ocr.evaluator.dataset_identity", return_value=fake_identity),
        patch(
            "src.ocr.evaluator._verify_full_dataset_binding",
            return_value=(fake_identity, test_rows, []),
        ),
        patch("src.ocr.evaluator.resolve_image", return_value=ok_img),
        patch("src.ocr.evaluator.recognize_with_timing", return_value=("AB34K", 10.0)),
        patch("src.ocr.evaluator.read_machine", side_effect=RuntimeError("boom")),
    ):
        with pytest.raises(RuntimeError, match="boom"):
            evaluate(manifest, {"profile": "custom"}, "run_tmp_guard", out_csv)

    assert preexisting_tmp.exists()
    assert preexisting_tmp.read_text(encoding="utf-8") == "do-not-touch"
    assert not out_csv.exists()


def test_regression_reject_output_inside_dataset_dir(tmp_path: Path):
    """TEAM-REVIEW-03: Chặn mọi đường dẫn đầu ra nằm bên trong thư mục dataset."""
    dataset_dir = tmp_path / "dataset"
    dataset_dir.mkdir()
    manifest = dataset_dir / "manifest.csv"
    manifest.write_text("sample_id,level,split,label,image_path\n", encoding="utf-8")

    inside_output = dataset_dir / "results.csv"
    with pytest.raises(ValueError, match="bên trong thư mục dataset"):
        evaluate(manifest, {"profile": "full"}, "run_inside", inside_output)

    assert not inside_output.exists()


def test_f1_reject_output_inside_official_dataset_when_manifest_is_copy(tmp_path: Path):
    """F1 HIGH: Dùng manifest bản sao ngoài dataset nhưng vẫn chặn ghi vào data/captchas chính thức."""
    copy_dir = tmp_path / "manifest_copy"
    copy_dir.mkdir()
    manifest_copy = copy_dir / "manifest.csv"
    manifest_copy.write_text("sample_id,level,split,label,image_path\n", encoding="utf-8")

    official_target = Path("data/captchas/ocr_should_fail.csv")
    with pytest.raises(ValueError, match="bên trong thư mục dataset"):
        evaluate(manifest_copy, {"profile": "full"}, "run_f1", official_target)

    assert not official_target.exists()


def test_f2_publish_no_overwrite_raises_when_target_exists(tmp_path: Path):
    """F2 HIGH: Không ghi đè file đích nếu file đích đã tồn tại."""
    tmp_file = tmp_path / "new.tmp"
    tmp_file.write_text("new-data", encoding="utf-8")
    target = tmp_path / "results.csv"
    target.write_text("existing-data", encoding="utf-8")

    with pytest.raises(FileExistsError, match="ghi đè"):
        _publish_no_overwrite(tmp_file, target)

    assert target.read_text(encoding="utf-8") == "existing-data"
    assert tmp_file.exists()


@pytest.mark.skipif(os.name != "nt", reason="Regression test khóa độc quyền NTFS dành riêng cho Windows")
def test_f2a_multiproc_replace_blocked_after_csv_created(tmp_path: Path):
    """F2a (Case 1, 2 tiến trình Windows): chặn tiến trình B thay/xóa CSV ngay sau CreateFileW."""
    manifest, ok_img, out_dir, out_csv, fake_identity, test_rows = _prepare_custom_eval_fixture(tmp_path)
    meta_path = out_csv.with_name("results.metadata.json")
    other_csv = out_dir / "other_proc.csv"
    other_csv.write_text("other-proc-csv", encoding="utf-8")

    ctx = multiprocessing.get_context("spawn")
    go_ev = ctx.Event()
    done_ev = ctx.Event()
    result_q = ctx.Queue()

    proc = ctx.Process(
        target=_worker_case1_replace_after_csv_created,
        args=(str(out_csv), str(meta_path), str(other_csv), go_ev, done_ev, result_q),
    )
    proc.start()

    real_set_delete = evaluator._set_delete_disposition
    triggered = {"done": False}

    def wrapped_set_delete(handle: int, delete: bool) -> None:
        if not triggered["done"] and delete:
            triggered["done"] = True
            go_ev.set()
            assert done_ev.wait(timeout=10), "Tiến trình B timeout ở Case 1"
        real_set_delete(handle, delete)

    try:
        with (
            patch(
                "src.ocr.evaluator._verify_full_dataset_binding",
                return_value=(fake_identity, test_rows, []),
            ),
            patch("src.ocr.evaluator.resolve_image", return_value=ok_img),
            patch("src.ocr.evaluator.recognize_with_timing", return_value=("AB34K", 5.0)),
            patch("src.ocr.evaluator.read_machine", return_value=[]),
            patch("src.ocr.evaluator.validate_table", return_value=None),
            patch("src.ocr.evaluator._resolve_tesseract_cmd", return_value="tesseract"),
            patch("src.ocr.evaluator.subprocess.check_output", return_value="tesseract v5.5.3\n"),
            patch("src.ocr.evaluator._set_delete_disposition", side_effect=wrapped_set_delete),
        ):
            with pytest.raises(FileExistsError):
                evaluate(manifest, {"profile": "custom"}, "run_f2a_case1", out_csv)
    finally:
        go_ev.set()
        proc.join(timeout=10)
        if proc.is_alive():
            proc.terminate()
            proc.join(timeout=5)

    res = result_q.get(timeout=5)
    assert res["pid"] != os.getpid()
    assert res["replace_err"] == "PermissionError"
    assert res["unlink_err"] == "PermissionError"
    assert not out_csv.exists()
    assert meta_path.read_text(encoding="utf-8") == "other-proc-meta"
    assert other_csv.read_text(encoding="utf-8") == "other-proc-csv"
    assert list(out_dir.glob("*.tmp")) == []


@pytest.mark.skipif(os.name != "nt", reason="Regression test khóa độc quyền NTFS dành riêng cho Windows")
def test_f2a_multiproc_replace_blocked_during_rollback(tmp_path: Path):
    """F2a (Case 2, 2 tiến trình Windows): chặn tiến trình B thay/xóa CSV ngay trước CloseHandle khi rollback."""
    manifest, ok_img, out_dir, out_csv, fake_identity, test_rows = _prepare_custom_eval_fixture(tmp_path)
    meta_path = out_csv.with_name("results.metadata.json")
    other_csv = out_dir / "other_proc.csv"
    other_csv.write_text("other-proc-csv", encoding="utf-8")

    ctx = multiprocessing.get_context("spawn")
    create_meta_ev = ctx.Event()
    meta_done_ev = ctx.Event()
    replace_ev = ctx.Event()
    replace_done_ev = ctx.Event()
    result_q = ctx.Queue()

    proc = ctx.Process(
        target=_worker_case2_replace_during_rollback,
        args=(
            str(out_csv),
            str(meta_path),
            str(other_csv),
            create_meta_ev,
            meta_done_ev,
            replace_ev,
            replace_done_ev,
            result_q,
        ),
    )
    proc.start()

    real_set_delete = evaluator._set_delete_disposition
    real_close = evaluator._close_win_handle
    meta_triggered = {"done": False}
    close_triggered = {"done": False}

    def wrapped_set_delete(handle: int, delete: bool) -> None:
        real_set_delete(handle, delete)
        if not meta_triggered["done"] and delete:
            meta_triggered["done"] = True
            create_meta_ev.set()
            assert meta_done_ev.wait(timeout=10), "Tiến trình B timeout khi tạo metadata"

    def wrapped_close(handle: int) -> None:
        if not close_triggered["done"]:
            close_triggered["done"] = True
            replace_ev.set()
            assert replace_done_ev.wait(timeout=10), "Tiến trình B timeout khi thử thay CSV"
        real_close(handle)

    try:
        with (
            patch(
                "src.ocr.evaluator._verify_full_dataset_binding",
                return_value=(fake_identity, test_rows, []),
            ),
            patch("src.ocr.evaluator.resolve_image", return_value=ok_img),
            patch("src.ocr.evaluator.recognize_with_timing", return_value=("AB34K", 5.0)),
            patch("src.ocr.evaluator.read_machine", return_value=[]),
            patch("src.ocr.evaluator.validate_table", return_value=None),
            patch("src.ocr.evaluator._resolve_tesseract_cmd", return_value="tesseract"),
            patch("src.ocr.evaluator.subprocess.check_output", return_value="tesseract v5.5.3\n"),
            patch("src.ocr.evaluator._set_delete_disposition", side_effect=wrapped_set_delete),
            patch("src.ocr.evaluator._close_win_handle", side_effect=wrapped_close),
        ):
            with pytest.raises(FileExistsError):
                evaluate(manifest, {"profile": "custom"}, "run_f2a_case2", out_csv)
    finally:
        create_meta_ev.set()
        replace_ev.set()
        proc.join(timeout=10)
        if proc.is_alive():
            proc.terminate()
            proc.join(timeout=5)

    res = result_q.get(timeout=5)
    assert res["pid"] != os.getpid()
    assert res["replace_err"] == "PermissionError"
    assert res["unlink_err"] == "PermissionError"
    assert not out_csv.exists()
    assert meta_path.read_text(encoding="utf-8") == "other-proc-meta"
    assert other_csv.read_text(encoding="utf-8") == "other-proc-csv"
    assert list(out_dir.glob("*.tmp")) == []

    # Sau khi rollback đóng handle, đường dẫn CSV không bị kẹt khóa
    out_csv.write_text("later-ok", encoding="utf-8")
    assert out_csv.read_text(encoding="utf-8") == "later-ok"


def test_f2b_temp_unlink_failure_does_not_leave_csv_without_metadata(tmp_path: Path):
    """F2b MEDIUM: Nếu unlink file tạm thất bại sau khi công bố, bộ CSV + metadata vẫn nhất quán."""
    dataset_dir = tmp_path / "dataset"
    dataset_dir.mkdir()
    manifest = dataset_dir / "manifest.csv"
    manifest.write_text("sample_id,level,split,label,image_path\n", encoding="utf-8")
    common = dataset_dir / "common.csv"
    common.write_text("sample_id\n", encoding="utf-8")

    ok_img = dataset_dir / "S1.png"
    Image.new("RGB", (120, 40), color="white").save(ok_img)

    out_dir = tmp_path / "out"
    out_dir.mkdir()
    out_csv = out_dir / "results.csv"

    fake_identity = {"dataset_version": "custom-f2b", "manifest": "a" * 64, "common": "b" * 64}
    test_rows = [
        {"sample_id": "S1", "level": "Low", "split": "test", "label": "AB34K", "image_path": "S1.png"}
    ]

    real_unlink = Path.unlink

    def fail_tmp_unlink(self: Path, missing_ok: bool = False) -> None:
        if self.name.endswith(".tmp"):
            raise OSError("locked temp file")
        real_unlink(self, missing_ok=missing_ok)

    with (
        patch(
            "src.ocr.evaluator._verify_full_dataset_binding",
            return_value=(fake_identity, test_rows, []),
        ),
        patch("src.ocr.evaluator.resolve_image", return_value=ok_img),
        patch("src.ocr.evaluator.recognize_with_timing", return_value=("AB34K", 5.0)),
        patch("src.ocr.evaluator.read_machine", return_value=[]),
        patch("src.ocr.evaluator.validate_table", return_value=None),
        patch("src.ocr.evaluator._resolve_tesseract_cmd", return_value="tesseract"),
        patch("src.ocr.evaluator.subprocess.check_output", return_value="tesseract v5.5.3\n"),
        patch.object(Path, "unlink", fail_tmp_unlink),
    ):
        evaluate(manifest, {"profile": "custom"}, "run_f2b", out_csv)

    meta_path = out_csv.with_name("results.metadata.json")
    assert out_csv.exists()
    assert meta_path.exists()
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    assert meta["publication_status"] == "COMPLETE"
    assert meta["artifacts"]["csv"]["filename"] == out_csv.name
    assert meta["artifacts"]["csv"]["sha256"] == meta["results_csv_sha256"]


def test_f3_cleanup_first_temp_when_second_temp_creation_fails(tmp_path: Path):
    """F3 LOW: Dọn sạch file tạm đầu tiên nếu lần tạo file tạm tiếp theo thất bại."""
    dataset_dir = tmp_path / "dataset"
    dataset_dir.mkdir()
    manifest = dataset_dir / "manifest.csv"
    manifest.write_text("sample_id,level,split,label,image_path\n", encoding="utf-8")

    out_dir = tmp_path / "out"
    out_dir.mkdir()
    out_csv = out_dir / "results.csv"

    created_temps: list[Path] = []
    real_create = evaluator._create_unique_temp

    def flaky_create(parent: Path, prefix: str, suffix: str) -> Path:
        if len(created_temps) == 1:
            raise OSError("disk full on second temp")
        p = real_create(parent, prefix, suffix)
        created_temps.append(p)
        return p

    fake_identity = {"dataset_version": "custom-f3", "manifest": "a" * 64, "common": "b" * 64}
    test_rows = [
        {"sample_id": "S1", "level": "Low", "split": "test", "label": "AB34K", "image_path": "S1.png"}
    ]
    fake_img = dataset_dir / "S1.png"
    Image.new("RGB", (120, 40), color="white").save(fake_img)

    with (
        patch(
            "src.ocr.evaluator._verify_full_dataset_binding",
            return_value=(fake_identity, test_rows, []),
        ),
        patch("src.ocr.evaluator.resolve_image", return_value=fake_img),
        patch("src.ocr.evaluator.recognize_with_timing", return_value=("AB34K", 5.0)),
        patch("src.ocr.evaluator._create_unique_temp", side_effect=flaky_create),
    ):
        with pytest.raises(OSError, match="disk full"):
            evaluate(manifest, {"profile": "custom"}, "run_f3", out_csv)

    assert len(created_temps) == 1
    assert not created_temps[0].exists()


def test_f4_distinguish_image_error_from_engine_error(tmp_path: Path):
    """F4 MEDIUM: Phân loại rõ [IMAGE_ERROR] và [ENGINE_ERROR] trong file error log."""
    dataset_dir = tmp_path / "dataset"
    dataset_dir.mkdir()
    manifest = dataset_dir / "manifest.csv"
    manifest.write_text("sample_id,level,split,label,image_path\n", encoding="utf-8")
    common = dataset_dir / "common.csv"
    common.write_text("sample_id\n", encoding="utf-8")

    ok_img = dataset_dir / "S2.png"
    Image.new("RGB", (120, 40), color="white").save(ok_img)

    out_dir = tmp_path / "out"
    out_dir.mkdir()
    out_csv = out_dir / "results.csv"

    fake_identity = {"dataset_version": "custom-f4", "manifest": "a" * 64, "common": "b" * 64}
    test_rows = [
        {"sample_id": "S1", "level": "Low", "split": "test", "label": "AB34K", "image_path": "missing.png"},
        {"sample_id": "S2", "level": "Low", "split": "test", "label": "AB34K", "image_path": "S2.png"},
    ]

    with (
        patch(
            "src.ocr.evaluator._verify_full_dataset_binding",
            return_value=(fake_identity, test_rows, []),
        ),
        patch(
            "src.ocr.evaluator.resolve_image",
            side_effect=[dataset_dir / "missing.png", ok_img],
        ),
        patch(
            "src.ocr.evaluator.recognize_with_timing",
            side_effect=RuntimeError("tesseract crashed"),
        ),
        patch("src.ocr.evaluator.read_machine", return_value=[]),
        patch("src.ocr.evaluator.validate_table", return_value=None),
        patch("src.ocr.evaluator._resolve_tesseract_cmd", return_value="tesseract"),
        patch(
            "src.ocr.evaluator.subprocess.check_output",
            return_value="tesseract v5.5.3\n",
        ),
    ):
        evaluate(manifest, {"profile": "custom"}, "run_f4", out_csv)

    err_log = out_csv.with_name("results.errors.log").read_text(encoding="utf-8")
    assert "[IMAGE_ERROR]" in err_log
    assert "[ENGINE_ERROR]" in err_log
    meta = json.loads(out_csv.with_name("results.metadata.json").read_text(encoding="utf-8"))
    assert meta["publication_status"] == "COMPLETE"
    assert meta["artifacts"]["error_log"]["filename"] == "results.errors.log"


def test_f4_corrupt_png_classified_as_image_error(tmp_path: Path):
    """F4 MEDIUM: File PNG hỏng phải được phân loại [IMAGE_ERROR], tuyệt đối không phải [ENGINE_ERROR]."""
    dataset_dir = tmp_path / "dataset"
    dataset_dir.mkdir()
    manifest = dataset_dir / "manifest.csv"
    manifest.write_text("sample_id,level,split,label,image_path\n", encoding="utf-8")
    common = dataset_dir / "common.csv"
    common.write_text("sample_id\n", encoding="utf-8")

    corrupt_png = dataset_dir / "corrupt.png"
    corrupt_png.write_bytes(b"\x89PNG\r\n\x1a\ncorrupt-payload")

    out_dir = tmp_path / "out"
    out_dir.mkdir()
    out_csv = out_dir / "results.csv"

    fake_identity = {"dataset_version": "custom-f4-png", "manifest": "a" * 64, "common": "b" * 64}
    test_rows = [
        {"sample_id": "S_BAD", "level": "Low", "split": "test", "label": "AB34K", "image_path": "corrupt.png"}
    ]

    with (
        patch(
            "src.ocr.evaluator._verify_full_dataset_binding",
            return_value=(fake_identity, test_rows, []),
        ),
        patch("src.ocr.evaluator.resolve_image", return_value=corrupt_png),
        patch("src.ocr.evaluator.read_machine", return_value=[]),
        patch("src.ocr.evaluator.validate_table", return_value=None),
        patch("src.ocr.evaluator._resolve_tesseract_cmd", return_value="tesseract"),
        patch("src.ocr.evaluator.subprocess.check_output", return_value="tesseract v5.5.3\n"),
    ):
        evaluate(manifest, {"profile": "custom"}, "run_f4_png", out_csv)

    err_log = out_csv.with_name("results.errors.log").read_text(encoding="utf-8")
    assert "[IMAGE_ERROR]" in err_log
    assert "[ENGINE_ERROR]" not in err_log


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