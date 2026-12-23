"""Module: src/common/contracts.py
Assigned owner: Lũy
Responsibility: Kiểm tra bản ghi
Input: validate(record: Row, schema: str) -> Row
Output: Theo chữ ký bên dưới, L04A.
Development status: IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces and implemented L04A.
"""

import csv
import math
import re
from collections.abc import Iterable
from typing import TextIO, TypeAlias
from uuid import UUID

Config: TypeAlias = dict[str, object]
Row: TypeAlias = dict[str, str]

CONTRACT_VERSION = "1.0.0"
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
LABEL_LENGTH = 5
DEFAULT_SEED = 42
DEFAULT_BATCH_SIZE = 16
DEFAULT_NUM_WORKERS = 0
IMAGE_SIZE = (160, 64)
LEVELS = ("Low", "Medium", "High")
SPLITS = ("train", "validation", "test")
STATUSES = ("answered", "blank", "technical_error")
HEADERS = {
    "manifest": (
        "sample_id",
        "source_id",
        "level",
        "image_path",
        "label",
        "split",
    ),
    "common": (
        "sample_id",
    ),
    "machine": (
        "run_id",
        "sample_id",
        "level",
        "method",
        "prediction",
        "status",
        "correct",
        "duration_ms",
    ),
    "human": (
        "session_id",
        "trial_id",
        "participant_id",
        "sample_id",
        "level",
        "method",
        "status",
        "correct",
        "duration_ms",
    ),
}


def normalize(value: str) -> str:
    """Normalize a raw answer before scoring, never repair it."""
    if not isinstance(value, str):
        raise ValueError("prediction: expected string")
    return value.strip().upper()


def _number(value: str, field: str) -> float:
    """Read a finite nonnegative decimal, excluding Python-specific literals."""
    if not re.fullmatch(r"[+]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?", value):
        raise ValueError(f"{field}: expected nonnegative decimal")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{field}: not finite")
    return result


def _fields(record: Row, names: tuple[str, ...], extra: bool = False) -> None:
    """Check raw string fields without type coercion."""
    if not isinstance(record, dict):
        raise ValueError("record: expected dict")
    for field in names:
        if field not in record or not isinstance(record[field], str):
            raise ValueError(f"{field}: missing or not a string")
    if not extra and len(record) != len(names):
        raise ValueError("record: unexpected field")


def _result(row: Row, machine: bool) -> None:
    """Enforce status-dependent nullability for one machine or human trial."""
    if machine:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", row["run_id"]):
            raise ValueError("run_id: invalid format")
        if row["method"] not in ("OCR", "CNN"):
            raise ValueError("method: expected OCR or CNN")
    else:
        if row["method"] != "Human":
            raise ValueError("method: expected Human")
        for field in ("trial_id", "participant_id", "session_id"):
            try:
                uid = UUID(row[field])
            except ValueError:
                raise ValueError(f"{field}: expected UUID4") from None
            if uid.version != 4 or str(uid) != row[field]:
                raise ValueError(f"{field}: expected canonical UUID4")
    status = row["status"]
    if status not in STATUSES:
        raise ValueError("status: unknown result")
    if machine:
        answer = row["prediction"]
        if answer != normalize(answer) or bool(answer) != (status == "answered"):
            raise ValueError("prediction: inconsistent with status or not normalized")
        if row["correct"] == "1" and (len(answer) != LABEL_LENGTH or set(answer) - set(ALPHABET)):
            raise ValueError("correct: impossible match")
    if status == "technical_error":
        if row["correct"] or row["duration_ms"]:
            raise ValueError("correct/duration_ms: must be empty for technical_error")
    else:
        if row["correct"] not in (("0",) if status == "blank" else ("0", "1")):
            raise ValueError("correct: inconsistent with status")
        _number(row["duration_ms"], "duration_ms")


def validate(record: Row, schema: str) -> Row:
    """Validate a single string record and return an independent copy."""
    if not isinstance(schema, str) or schema not in HEADERS:
        raise ValueError("schema: unsupported")
    _fields(record, HEADERS[schema])
    sample = record["sample_id"]
    source, _, level = sample.partition("_")
    if not re.fullmatch(r"S[0-9]{5}", source) or not 1 <= int(source[1:]) <= 5000 or level not in LEVELS:
        raise ValueError("sample_id: invalid source or level")
    if schema != "common" and level != record["level"]:
        raise ValueError("level: sample_id mismatch")
    if schema == "manifest":
        if source != record["source_id"]:
            raise ValueError("source_id: sample_id mismatch")
        if record["split"] not in SPLITS:
            raise ValueError("split: unknown")
        if len(record["label"]) != LABEL_LENGTH or set(record["label"]) - set(ALPHABET):
            raise ValueError("label: invalid length or alphabet")
        path = record["image_path"]
        prefix = "data/captchas/"
        if path.startswith(prefix + "smoke/"):
            prefix += "smoke/"
            if int(source[1:]) > 50:
                raise ValueError("source_id: outside smoke")
        if path != f"{prefix}images/{sample}.png":
            raise ValueError("image_path: invalid profile or filename")
    elif schema in ("machine", "human"):
        _result(record, schema == "machine")
    return record.copy()


def validate_table(rows: Iterable[Row], schema: str, manifest: Iterable[Row] = (),
                   common: Iterable[Row] = ()) -> None:
    """Check keys and references. Empty result sets represent missing observations."""
    if not isinstance(schema, str) or schema not in HEADERS:
        raise ValueError("schema: unsupported")
    sources: dict[str, tuple[str, str]] = {}
    labels: dict[str, str] = {}
    sessions: dict[str, str] = {}
    keys: set[tuple[str, ...]] = set()
    valid: set[tuple[str, ...]] = set()
    profile = None
    index = {}
    allowed = set()
    if schema != "manifest":
        data = list(manifest)
        validate_table(data, "manifest")
        index = {m["sample_id"]: m for m in data}
        if schema == "human":
            selection = list(common)
            validate_table(selection, "common", data)
            allowed = {c["sample_id"] for c in selection}
    for line, raw in enumerate(rows, 2):
        try:
            row = validate(raw, schema)
            sample = row["sample_id"]
            key = (sample,)
            if schema == "manifest":
                source, label = row["source_id"], row["label"]
                pair = (label, row["split"])
                if sources.setdefault(source, pair) != pair or labels.setdefault(label, source) != source:
                    raise ValueError("source_id: inconsistent split or label")
                folder = row["image_path"].rsplit("/", 1)[0]
                if profile is not None and folder != profile:
                    raise ValueError("image_path: mixed profiles")
                profile = folder
            elif sample not in index or index[sample]["split"] != "test":
                raise ValueError("sample_id: not in test manifest")
            elif schema == "machine":
                key = (row["run_id"], row["method"], sample)
                if row["status"] == "answered":
                    match = row["prediction"] == index[sample]["label"]
                    if row["correct"] != str(int(match)):
                        raise ValueError("correct: manifest mismatch")
            elif schema == "human":
                if sample not in allowed:
                    raise ValueError("sample_id: not in common")
                key = (row["trial_id"],)
                session, person = row["session_id"], row["participant_id"]
                if sessions.setdefault(session, person) != person:
                    raise ValueError("participant_id: session mismatch")
                slot = (session, person, sample)
                if row["status"] != "technical_error":
                    if slot in valid:
                        raise ValueError("duplicate valid session/participant/sample")
                    valid.add(slot)
            if key in keys:
                raise ValueError(f"duplicate {schema} key")
            keys.add(key)
        except ValueError as exc:
            raise ValueError(f"{schema} line {line}: {exc}") from exc
    if schema in ("manifest", "common") and not keys:
        raise ValueError(f"{schema}: empty reference table")


def validate_summary(rows: Iterable[Row]) -> None:
    """Check nonempty summary rows with unrounded rates and group denominators."""
    counts = ("expected", "valid", "correct", "wrong", "blank", "missing", "technical_errors", "excluded")
    stats = ("accuracy_pct", "error_pct", "mean_ms", "median_ms")
    seen = set()
    for line, row in enumerate(rows, 2):
        _fields(row, ("method", "level") + counts + stats, extra=True)
        key = row["method"], row["level"]
        if key in seen or key[0] not in ("OCR", "CNN", "Human") or key[1] not in LEVELS:
            raise ValueError(f"summary line {line}: invalid or duplicate method/level")
        seen.add(key)
        for field in counts:
            if not re.fullmatch("[0-9]+", row[field]):
                raise ValueError(f"{field}: expected nonnegative integer")
        total, n, good, wrong, blank, missing, errors, excluded = (int(row[k]) for k in counts)
        if total != n + missing + errors + excluded or n != good + wrong + blank:
            raise ValueError(f"summary line {line}: expected or valid mismatch")
        for field, denominator in zip(stats, (n, total, n, n), strict=True):
            if not denominator:
                if row[field] != "CHƯA ĐO":
                    raise ValueError(f"{field}: undefined denominator")
                continue
            value = _number(row[field], field)
            if field.endswith("_pct"):
                numerator = good if field == "accuracy_pct" else errors
                if value > 100 or not math.isclose(value, 100 * numerator / denominator):
                    raise ValueError(f"{field}: inconsistent percentage")
    if not seen:
        raise ValueError("summary: empty report")


def read_machine(stream: TextIO, method: str, manifest: Iterable[Row]) -> list[Row]:
    """Check a single CSV header, method and run before validating its keys."""
    if method not in ("OCR", "CNN"):
        raise ValueError("method: expected OCR or CNN")
    try:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != list(HEADERS["machine"]):
            raise ValueError("machine: invalid header")
        rows = list(reader)
    except csv.Error as exc:
        raise ValueError("machine: malformed CSV") from exc
    validate_table(rows, "machine", manifest)
    for line, row in enumerate(rows, 2):
        if row["method"] != method or row["run_id"] != rows[0]["run_id"]:
            raise ValueError(f"machine line {line}: inconsistent method or run_id")
    return rows
