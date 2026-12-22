"""L04A · Lũy · Synthetic contract fixtures only. AI assistance: Codex."""

import io
import os
import subprocess
from uuid import uuid4

import pytest
from PIL import Image

from src.common.contracts import validate, normalize, validate_table, validate_summary, read_machine
from src.common.utils import resolve_image, dataset_identity, require_same_dataset

ID = "S00001_Low"
PATH = f"data/captchas/images/{ID}.png"
M = dict(sample_id=ID, source_id="S00001", level="Low", split="test",
         label="ABCDE", image_path=PATH)
R = dict(sample_id=ID, level="Low", method="OCR", run_id="demo_1",
         prediction="ABCDE", correct="1", status="answered", duration_ms="0.25")


@pytest.fixture
def human():
    return dict(sample_id=ID, level="Low", method="Human", session_id=str(uuid4()),
                trial_id=str(uuid4()), participant_id=str(uuid4()), correct="0",
                status="blank", duration_ms="0")


def test_copy():
    assert validate(M, "manifest") == M
    assert validate(R, "machine") is not R
    assert validate({"sample_id": ID}, "common") == {"sample_id": ID}


@pytest.mark.parametrize("bad", [None, [], {}, dict(R, extra=""), dict(R, correct=1)])
def test_fields(bad):
    with pytest.raises(ValueError):
        validate(bad, "machine")


@pytest.mark.parametrize("change", [
    dict(label="ABCD"), dict(label="ABCD0"), dict(level="High"), dict(split="dev"),
    dict(sample_id="S00000_Low"), dict(source_id="S00002"), dict(image_path="../a.png"),
    dict(sample_id="S05001_Low", source_id="S05001"),
])
def test_manifest_invalid(change):
    with pytest.raises(ValueError):
        validate(M | change, "manifest")


@pytest.mark.parametrize("change", [
    dict(method="Human"), dict(status="missing"), dict(run_id=""), dict(run_id="a b"),
    dict(prediction=""), dict(prediction=" abc "), dict(correct="2"),
    dict(status="blank", prediction=""), dict(status="technical_error"),
    dict(prediction="?", correct="1"),
])
def test_machine_invalid(change):
    with pytest.raises(ValueError):
        validate(R | change, "machine")


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-1", "1e999", "1_0", "", "1,5"])
def test_duration(value):
    with pytest.raises(ValueError, match="duration_ms"):
        validate(dict(R, duration_ms=value), "machine")


@pytest.mark.parametrize("value", ["O0I1", "AB?", "ABCDEF", "X Y"])
def test_wrong_answer_is_valid(value):
    assert normalize(" "+value.lower()+"\t") == value
    assert validate(dict(R, prediction=value, correct="0"), "machine")["prediction"] == value


def test_blank_and_error(human):
    assert normalize("  ") == ""
    assert validate(dict(R, prediction="", status="blank", correct="0"), "machine")
    for schema, row in [("human", human), ("machine", dict(R, prediction=""))]:
        error = dict(row, status="technical_error", correct="", duration_ms="")
        assert validate(error, schema)
        with pytest.raises(ValueError):
            validate(dict(error, duration_ms="0"), schema)


def test_machine_join():
    validate_table([R, dict(R, run_id="r2"), dict(R, method="CNN")], "machine", [M])
    for row in [dict(R, correct="0"), dict(R, sample_id="S00002_Low")]:
        with pytest.raises(ValueError):
            validate_table([row], "machine", [M])
    with pytest.raises(ValueError):
        validate_table([R], "machine", [dict(M, split="train")])


def test_manifest_keys():
    with pytest.raises(ValueError):
        validate_table([M, M], "manifest")
    second = dict(M, level="High", sample_id="S00001_High",
                  image_path=PATH.replace("Low", "High"), split="train")
    with pytest.raises(ValueError):
        validate_table([M, second], "manifest")


def test_human_keys(human):
    common = [{"sample_id": ID}]
    other = dict(human, trial_id=str(uuid4()))
    error = dict(other, status="technical_error", correct="", duration_ms="")
    validate_table([error, human], "human", [M], common)
    for bad in [human, other, dict(other, participant_id=str(uuid4())), dict(other, trial_id="bad")]:
        with pytest.raises(ValueError):
            validate_table([human, bad], "human", [M], common)
    with pytest.raises(ValueError):
        validate_table([human], "human", [M], [])


def test_summary():
    row = dict(method="CNN", level="Low", expected="1", valid="1", correct="1",
               wrong="0", blank="0", missing="0", technical_errors="0", excluded="0",
               accuracy_pct="100", error_pct="0", mean_ms="2", median_ms="2")
    validate_summary([row])
    for rows in [[row, row], [dict(row, missing="1")], [dict(row, accuracy_pct="0")]]:
        with pytest.raises(ValueError):
            validate_summary(rows)


@pytest.fixture
def image(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    path = tmp_path / PATH
    path.parent.mkdir(parents=True)
    Image.new("RGB", (160, 64)).save(path)
    return path


@pytest.mark.parametrize("bad", ["../"+PATH, "/"+PATH, "C:/"+PATH, PATH.replace("/", "\\"),
                                  PATH.replace("images", "fallback/images"), PATH+"/.."])
def test_reject_path(image, bad):
    with pytest.raises(ValueError):
        resolve_image(bad)


def test_png(image):
    assert resolve_image(PATH) == image
    with pytest.raises(FileNotFoundError):
        resolve_image(PATH.replace("Low", "High"))
    image.write_bytes(b"bad")
    with pytest.raises(ValueError):
        resolve_image(PATH)
    image.unlink()
    image.mkdir()
    with pytest.raises(ValueError):
        resolve_image(PATH)


def test_symlink_escape(image, tmp_path):
    outside = tmp_path / "outside.png"
    image.rename(outside)
    try:
        image.symlink_to(outside)
    except OSError:
        pytest.skip("Symlink creation unavailable")
    with pytest.raises(ValueError):
        resolve_image(PATH)


@pytest.mark.parametrize("profile", ["fallback", "history", "other"])
def test_not_approved(profile):
    with pytest.raises(ValueError):
        dataset_identity(profile)


@pytest.mark.parametrize("field", ["dataset_version", "manifest_sha256", "common_sha256",
                                    "profile", "contract_version"])
def test_identity_mismatch(field):
    identity = smoke_identity()
    require_same_dataset(identity, identity.copy())
    with pytest.raises(ValueError, match=field):
        require_same_dataset(identity, identity | {field: "full"})


def smoke_identity():
    return dict(profile="smoke", contract_version="1.0.0",
                dataset_version="smoke-07ef1688697a5e4fa9529d27fc73491e8ac1eaef38a6f0cd1e6e1f4cd0cd76d2",
                manifest_sha256="c0b33ba298a5b2910a947f37b49e7c3a05b8e82bff3168bee8399161bd925b98",
                common_sha256="79201b733b592290e36c2c26db78db4359b6995233d89363cfe58096a94b12ae")


def test_reject_identical_unapproved_release():
    bad = dict(smoke_identity(), profile="full", dataset_version="full-a5ab9a6e")
    with pytest.raises(ValueError):
        require_same_dataset(bad, bad)


def test_reject_foreign_common_key():
    with pytest.raises(ValueError, match="sample_id"):
        validate_table([{"sample_id": "S00002_Low"}], "common", [M])


def test_summary_zero_denominator():
    row = dict(method="Human", level="Low", expected="1", valid="0", correct="0",
               wrong="0", blank="0", missing="1", technical_errors="0", excluded="0",
               accuracy_pct="CHƯA ĐO", error_pct="0", mean_ms="CHƯA ĐO", median_ms="CHƯA ĐO")
    validate_summary([row])


def test_human_trial_id_reuse_after_error(human):
    error = dict(human, status="technical_error", correct="", duration_ms="")
    with pytest.raises(ValueError, match="duplicate human"):
        validate_table([error, human], "human", [M], [{"sample_id": ID}])


def test_one_csv_one_run():
    header = "run_id,sample_id,level,method,prediction,status,correct,duration_ms\n"
    record = "a,S00001_Low,Low,OCR,ABCDE,answered,1,0\n"
    assert len(read_machine(io.StringIO(header + record), "OCR", [M])) == 1
    for text in [record, header + record.replace("OCR", "CNN"),
                 header + record + record.replace("a,", "b,")]:
        with pytest.raises(ValueError):
            read_machine(io.StringIO(text), "OCR", [M])


@pytest.mark.skipif(os.name != "nt", reason="Windows junction")
def test_junction_escape(image, tmp_path):
    outside = tmp_path / "outside"
    image.parent.rename(outside)
    subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                    "New-Item -ItemType Junction -Path data/captchas/images -Target (Resolve-Path outside).Path -ErrorAction Stop"],
                   check=True, capture_output=True)
    with pytest.raises(ValueError, match="redirected"):
        resolve_image(PATH)


@pytest.mark.parametrize("schema", ["manifest", "common", "summary"])
def test_empty_reference_or_report(schema):
    with pytest.raises(ValueError, match="empty"):
        if schema == "summary":
            validate_summary(iter(()))
        else:
            validate_table(iter(()), schema, [M])


def test_missing_results_do_not_become_blank():
    validate_table([], "machine", [M])
    validate_table([], "human", [M], [{"sample_id": ID}])
    header = "run_id,sample_id,level,method,prediction,status,correct,duration_ms\n"
    assert read_machine(io.StringIO(header), "OCR", [M]) == []


def test_review_prediction_and_input_preservation():
    row = dict(R, prediction="O?1", correct="0")
    original = row.copy()
    validate_table([row], "machine", [M])
    assert row == original
    with pytest.raises(ValueError, match="correct"):
        validate_table([dict(R, prediction="ABCDF")], "machine", [M])
    with pytest.raises(ValueError, match="duration_ms"):
        validate({k: v for k, v in R.items() if k != "duration_ms"}, "machine")


@pytest.mark.parametrize("field", ["contract_version", "profile", "dataset_version",
                                   "manifest_sha256", "common_sha256"])
def test_identical_incomplete_identity(field):
    incomplete = smoke_identity()
    del incomplete[field]
    with pytest.raises(ValueError):
        require_same_dataset(incomplete, incomplete.copy())


@pytest.mark.parametrize("change", [
    dict(wrong="-1"), dict(valid="2"), dict(accuracy_pct="101"),
    dict(error_pct="0"), dict(mean_ms="NaN"), dict(error_pct="-1"),
])
def test_summary_invariants(change):
    row = dict(method="OCR", level="Low", expected="4", valid="3", correct="2",
               wrong="1", blank="0", missing="0", technical_errors="1", excluded="0",
               accuracy_pct=str(200 / 3), error_pct="25", mean_ms="2", median_ms="2")
    validate_summary([row])
    with pytest.raises(ValueError):
        validate_summary([row | change])


def test_no_expected_trials():
    row = dict(method="Human", level="Low", expected="0", valid="0", correct="0",
               wrong="0", blank="0", missing="0", technical_errors="0", excluded="0",
               accuracy_pct="CHƯA ĐO", error_pct="CHƯA ĐO", mean_ms="CHƯA ĐO", median_ms="CHƯA ĐO")
    validate_summary([row])
    with pytest.raises(ValueError, match="error_pct"):
        validate_summary([dict(row, error_pct="0")])


@pytest.mark.parametrize("prefix", ["//server/share/", "C:", "data/captchas/history/"])
def test_review_noncanonical_path(prefix):
    with pytest.raises(ValueError):
        resolve_image(prefix + PATH)


def test_review_bad_png_dimensions(image):
    Image.new("RGB", (159, 64)).save(image)
    with pytest.raises(ValueError, match="160x64"):
        resolve_image(PATH)


def test_review_session_mapping_after_failure(human):
    failure = dict(human, status="technical_error", correct="", duration_ms="")
    retry = dict(human, trial_id=str(uuid4()), participant_id=str(uuid4()))
    with pytest.raises(ValueError, match="participant_id"):
        validate_table([failure, retry], "human", [M], [{"sample_id": ID}])


def test_summary_pa1():
    """Keep calculation precision in CSV and round only for display."""
    row = dict(method="OCR", level="Low", expected="3", valid="3", correct="2",
               wrong="1", blank="0", missing="0", technical_errors="0", excluded="0",
               accuracy_pct="66.66666666666667", error_pct="0", mean_ms="2", median_ms="2")

    validate_summary([row])
    for display_value in ("66.67", "66.67%"):
        with pytest.raises(ValueError, match="accuracy_pct"):
            validate_summary([dict(row, accuracy_pct=display_value)])
