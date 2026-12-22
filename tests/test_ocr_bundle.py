"""L04B-01: publication checks on disposable OCR fixtures only."""
import hashlib
import json
from pathlib import Path

import pytest

from src.common.utils import _reference
from src.evaluation import comparison as ev


def sha(body):
    return hashlib.sha256(body).hexdigest()


@pytest.fixture
def bundle(tmp_path):
    ident = _reference("full")
    sample = "S00001_Low"
    data = [dict(sample_id=sample, source_id="S00001", level="Low", label="ABCDE",
                 image_path=f"data/captchas/images/{sample}.png", split="test")]
    path = tmp_path / "results.csv"
    path.write_bytes(b"run_id,sample_id,level,method,prediction,status,correct,duration_ms\n"
                     b"demo,S00001_Low,Low,OCR,,technical_error,,\n")
    log = tmp_path / "results.errors.log"
    log.write_bytes(b"S00001_Low (Low) [ENGINE_ERROR]: RuntimeError: fixture\n")
    meta = dict(method="OCR", run_id="demo", dataset_identity=ident.copy(),
                manifest_sha256=ident["manifest_sha256"], common_sha256=ident["common_sha256"],
                results_csv_sha256=sha(path.read_bytes()), total_rows=1, technical_errors=1,
                publication_status="COMPLETE", artifacts={
                    "csv": dict(filename=path.name, sha256=sha(path.read_bytes())),
                    "error_log": dict(filename=log.name, sha256=sha(log.read_bytes()))})
    return path, log, meta, ident, data


def load(bundle):
    path, _, meta, ident, data = bundle
    path.with_suffix(".metadata.json").write_text(json.dumps(meta), encoding="utf8")
    return ev.load_results(path, "OCR", ident, data, [])


@pytest.mark.parametrize("fault", [
    "missing_log", "changed_log", "partial", "stripped", "wrong_csv_hash", "wrong_name",
    "traversal", "bad_count", "false_count", "wrong_total", "undeclared", "extra",
    "wrong_log_id", "wrong_run", "wrong_data", "wrong_common", "not_v3", "missing_row",
    "mixed_version", "bad_body", "bad_manifest", "invalid_meta", "wrong_log_hash",
])
def test_reject_invalid_ocr_bundle(bundle, fault):
    path, log, m, ident, data = bundle
    files = m["artifacts"]
    if fault == "missing_log":
        log.unlink()
    elif fault == "changed_log":
        log.write_bytes(b"changed")
    elif fault == "partial":
        m["publication_status"] = "INCOMPLETE"
    elif fault in ("stripped", "not_v3"):
        del m["publication_status"], m["artifacts"]
        if fault == "not_v3":
            m["run_id"] = "ocr_20261222_v3"
            path.write_bytes(path.read_bytes().replace(b"demo,", b"ocr_20261222_v3,"))
            m["results_csv_sha256"] = sha(path.read_bytes())
    elif fault == "wrong_csv_hash":
        files["csv"]["sha256"] = "0" * 64
    elif fault == "wrong_name":
        files["csv"]["filename"] = "another.csv"
    elif fault == "traversal":
        files["error_log"]["filename"] = "../results.errors.log"
    elif fault == "bad_count":
        m["technical_errors"] = 0
    elif fault == "false_count":
        m["technical_errors"] = True
    elif fault == "wrong_total":
        m["total_rows"] = 2
    elif fault == "undeclared":
        del files["error_log"]
    elif fault == "extra":
        files["other"] = files["csv"]
    elif fault == "wrong_log_id":
        log.write_bytes(log.read_bytes().replace(b"S00001", b"S00002"))
        files["error_log"]["sha256"] = sha(log.read_bytes())
    elif fault == "wrong_run":
        m["run_id"] = "another"
    elif fault == "wrong_data":
        m["dataset_identity"]["profile"] = "smoke"
    elif fault == "wrong_common":
        m["common_sha256"] = "0" * 64
    elif fault == "missing_row":
        data.append(dict(data[0], sample_id="S00001_High", level="High",
                         image_path="data/captchas/images/S00001_High.png"))
    elif fault == "mixed_version":
        m["dataset_identity"]["dataset_version"] = "full-" + "0"*64
    elif fault == "bad_body":
        path.write_bytes(path.read_bytes()+b"\n")
    elif fault == "bad_manifest":
        del m["manifest_sha256"]
    elif fault == "invalid_meta":
        m["artifacts"] = None
    elif fault == "wrong_log_hash":
        files["error_log"]["sha256"] = "0" * 64
    with pytest.raises((ValueError, FileNotFoundError)):
        load(bundle)


def test_valid_error_and_blank_bundles(bundle):
    path, log, m, *_ = bundle
    assert load(bundle)[0]["status"] == "technical_error"
    log.unlink()
    del m["artifacts"]["error_log"]
    path.write_bytes(path.read_bytes().replace(b"technical_error,,", b"blank,0,0"))
    m["technical_errors"] = 0
    m["results_csv_sha256"] = m["artifacts"]["csv"]["sha256"] = sha(path.read_bytes())
    assert load(bundle)[0]["status"] == "blank"


def test_byte_reader_cannot_bypass_log(bundle):
    path, _, m, ident, data = bundle
    with pytest.raises(ValueError):
        ev.verified_input(path.read_bytes(), m, "OCR", ident, data, [])


def test_compare_rejects_missing_log_before_cnn(bundle, monkeypatch, tmp_path):
    path, log, m, ident, data = bundle
    load(bundle)
    log.unlink()
    monkeypatch.setattr(ev, "dataset_identity", lambda _: ident)
    monkeypatch.setattr(ev, "read_table", lambda p, schema: data if schema == "manifest" else [])
    monkeypatch.setattr(ev, "validate_table", lambda *args: None)
    base = Path("data/captchas")
    with pytest.raises(ValueError, match="OCR"):
        ev.compare(base/"manifest.csv", base/"common.csv", tmp_path/"unused.zip",
                   path, tmp_path/"unused.csv", {}, tmp_path/"report")
    assert not (tmp_path/"report").exists()


@pytest.mark.parametrize("fault", [
    "consistent", "raw_incomplete", "dict_incomplete", "bad_sha", "bad_identity",
    "missing_log", "changed_log", "malformed", "missing_field", "duplicate_key",
    "replaced_sidecar", "missing_sidecar", "replaced_csv", "stale_raw", "extra_test_id",
])
def test_direct_and_disk_reader_agree(bundle, fault):
    path, log, meta, ident, data = bundle
    body = path.read_bytes()
    sidecar = path.with_suffix(".metadata.json")
    disk = json.loads(json.dumps(meta))
    if fault == "raw_incomplete":
        disk["publication_status"] = "INCOMPLETE"
    elif fault == "dict_incomplete":
        meta["publication_status"] = "INCOMPLETE"
    elif fault == "bad_sha":
        disk["artifacts"]["csv"]["sha256"] = "0" * 64
    elif fault == "bad_identity":
        disk["dataset_identity"]["profile"] = "smoke"
    elif fault == "missing_log":
        log.unlink()
    elif fault == "changed_log":
        log.write_bytes(log.read_bytes() + b"changed")
    elif fault == "missing_field":
        del disk["technical_errors"]
    elif fault == "extra_test_id":
        data[0]["split"] = "train"
    raw = json.dumps(disk).encode()
    if fault == "malformed":
        raw = b"{"
    elif fault == "duplicate_key":
        raw = b'{"publication_status":"INCOMPLETE",' + raw[1:]
    if fault != "missing_sidecar":
        sidecar.write_bytes(raw)
    if fault == "replaced_sidecar":
        sidecar.write_bytes(b"{}")
    elif fault == "replaced_csv":
        path.write_bytes(body + b"changed")
    elif fault == "stale_raw":
        raw = b"{}"

    def direct():
        return ev.verified_input(body, meta, "OCR", ident, data, [], path=path, raw_metadata=raw)

    if fault == "consistent":
        assert direct() == ev.load_results(path, "OCR", ident, data, [])
        return
    if fault in ("dict_incomplete", "stale_raw"):
        assert len(ev.load_results(path, "OCR", ident, data, [])) == 1
    else:
        with pytest.raises((ValueError, FileNotFoundError)):
            ev.load_results(path, "OCR", ident, data, [])
    with pytest.raises((ValueError, FileNotFoundError)):
        direct()
