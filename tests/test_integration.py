"""Module: tests/test_integration.py
Assigned owner: Lũy
Responsibility: L04B-01 integration of locked, private handoffs.
AI assistance: Codex under Lũy's direction.
"""

import csv
import json
import os
from collections import Counter
from pathlib import Path
from statistics import mean, median

import pytest
from PIL import Image

from src.common.contracts import LEVELS
from src.evaluation import comparison
from src.survey.bundle import digest


def _read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def test_locked_preliminary(tmp_path):
    """Check both aggregate tables independently of the summary implementation."""
    if not os.getenv("DT23_HANDOFF"):
        pytest.skip("Set DT23_HANDOFF to the private L04B handoff directory")
    from src.evaluation.locked import locked_inputs

    root = Path("data/captchas")
    data = _read(root/"manifest.csv")
    selection = _read(root/"common.csv")
    test = [r for r in data if r["split"] == "test"]
    ids = {r["sample_id"] for r in test}
    common = {r["sample_id"] for r in selection}
    assert len(ids) == 1500 and common < ids
    assert Counter(r["level"] for r in test) == dict.fromkeys(LEVELS, 500)
    assert Counter(r["level"] for r in test if r["sample_id"] in common) == dict.fromkeys(LEVELS, 5)
    by_source = {}
    for r in test:
        by_source.setdefault(r["source_id"], set()).add((r["level"], r["label"]))
    assert len(by_source) == 500
    for group in by_source.values():
        assert {level for level, _ in group} == set(LEVELS)
        assert len({label for _, label in group}) == 1

    with locked_inputs(Path(os.environ["DT23_HANDOFF"])) as args:
        human, ocr, cnn, sessions = args
        identity = json.loads(ocr.with_suffix(".metadata.json").read_bytes())["dataset_identity"]
        people, registry, exports, counts = comparison.merge_batches(
            [human, human], identity, data, selection)
        assert registry == sessions and len(sessions) == 11 and len(exports) == 1
        assert counts == {"local": 2, "render": 0}
        assert len(people) == len({r["trial_id"] for r in people}) == 165
        assert all({r["sample_id"] for r in people if r["session_id"] == sid} == common
                   for sid in sessions)
        assert not comparison.eligible(people, sessions, {})
        raw = {"OCR": _read(ocr), "CNN": _read(cnn), "Human": people}
        metadata = ocr.with_suffix(".metadata.json").read_bytes()
        assert comparison.verified_input(
            ocr.read_bytes(), json.loads(metadata), "OCR", identity, data, selection,
            path=ocr, raw_metadata=metadata) == raw["OCR"]
        # Keep the locked CSV intact and vary only the in-memory expected test set.
        reduced = [r for r in data if r["sample_id"] != test[0]["sample_id"]]
        with pytest.raises(ValueError):
            comparison.load_results(ocr, "OCR", identity, reduced, selection)
        for method in ("OCR", "CNN"):
            assert Counter(r["sample_id"] for r in raw[method]) == Counter(ids)

        out = tmp_path/"report"
        paths = comparison.compare(root/"manifest.csv", root/"common.csv", *args, out, charts=True)
        report = json.loads((out/"report.json").read_bytes())
        assert report["status"] == "preliminary" and not report["survey_eligible"]
        assert report["withdrawals"] == 2
        for path, methods in zip(paths, (("OCR", "CNN"), ("Human", "OCR", "CNN")), strict=True):
            rows = _read(path)
            assert digest(path.read_bytes()) == report["checksums"][path.name]
            with Image.open(path.with_suffix(".png")) as chart:
                assert chart.format == "PNG"
                chart.verify()
            assert [(r["method"], r["level"]) for r in rows] == [
                (m, level) for m in methods for level in LEVELS]
            for row in rows:
                method = row["method"]
                scope = common if path.name == "common.csv" else ids
                group = [r for r in raw[method]
                         if r["level"] == row["level"] and r["sample_id"] in scope]
                n = len(group)
                assert n == (55 if method == "Human" else 5 if scope is common else 500)
                assert int(row["valid"]) == int(row["expected"]) == n
                assert all(int(row[k]) == 0 for k in ("missing", "excluded", "technical_errors"))
                assert float(row["error_pct"]) == 0
                correct = sum(r["correct"] == "1" for r in group)
                blank = sum(r["status"] == "blank" for r in group)
                assert (int(row["correct"]), int(row["wrong"]), int(row["blank"])) == (
                    correct, n-correct-blank, blank)
                assert float(row["accuracy_pct"]) == 100 * correct / n
                times = [float(r["duration_ms"]) for r in group]
                assert float(row["mean_ms"]) == mean(times)
                assert float(row["median_ms"]) == median(times)


def test_tc16(tmp_path):
    """Official path needs an independent, private coordinator record."""
    record = os.getenv("DT23_COORDINATOR_RECORD")
    if not record:
        pytest.skip("TC16: no independent coordinator sessions and verified_people")
    from src.evaluation.locked import locked_inputs

    evidence = json.loads(Path(record).read_bytes())
    base = Path("data/captchas")
    with locked_inputs(Path(os.environ["DT23_HANDOFF"])) as inputs:
        human, ocr, cnn, _ = inputs
        paths = comparison.compare(
            base/"manifest.csv", base/"common.csv", human, ocr, cnn,
            evidence["sessions"], tmp_path/"official", official=True,
            verified_people=evidence["verified_people"], charts=True)
        full, common = map(_read, paths)
        assert len(full) == 6 and len(common) == 9
        assert all(int(row["missing"]) == 0 for row in full + common)
        assert sum(int(row["valid"]) for row in common if row["method"] == "Human") >= 150
        for method in ("OCR", "CNN"):
            series = {row["level"]: row for row in full if row["method"] == method}
            assert set(series) == set(LEVELS)
            assert all(int(row["expected"]) == 500 for row in series.values())
            print(method, "High - Low", {
                key: float(series["High"][key]) - float(series["Low"][key])
                for key in ("accuracy_pct", "mean_ms", "median_ms")})


def test_incomplete_checkpoint_rejected_before_publication(tmp_path, monkeypatch):
    base = Path("data/captchas")
    monkeypatch.setattr(comparison, "dataset_identity", lambda _: {"manifest_sha256": "a"*64})
    monkeypatch.setattr(comparison, "read_table", lambda *args: [])
    monkeypatch.setattr(comparison, "validate_table", lambda *args: None)

    def inconsistent(path, method, *args):
        return [], dict(method=method, run_id="fixture", results_csv_sha256="a"*64,
                        checkpoint_sha256="a"*64, checkpoint={"sha256": "b"*64})

    monkeypatch.setattr(comparison, "_read_machine", inconsistent)
    with pytest.raises(ValueError, match="checkpoint"):
        comparison.compare(base/"manifest.csv", base/"common.csv", tmp_path/"human.zip",
                           tmp_path/"ocr.csv", tmp_path/"cnn.csv", {}, tmp_path/"output")
    assert not (tmp_path/"output").exists()
