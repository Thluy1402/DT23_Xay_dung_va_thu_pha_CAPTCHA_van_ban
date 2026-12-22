"""L04B-01: reproduce preliminary summaries from the reviewed handoff only."""
import io
import json
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from src.evaluation.comparison import compare
from src.evaluation.ocr_bundle import V3_CSV, V3_METADATA
from src.survey.bundle import digest

CNN_ZIP = "7dabfccb7530f71443e9f25e73370567e7723ac25a0aba6af90db49c4c9cb434"
CHECKPOINT = "713cc2587b3eacca601615e73b1845d64d27116540b3bf59ae4ee2020f82e509"
CNN_RUN = "full_l03_seed42_py311_f5"
HUMAN_V2 = "07ab1356f1a68d8f47dbc8244ec8e850a106d8046b11a8d1fd2fb52eba5e1360"


def _locked_bytes(path, expected):
    body = path.read_bytes()
    if digest(body) != expected:
        raise ValueError(f"Unapproved handoff: {path.name}")
    return body


@contextmanager
def locked_inputs(handoff: Path):
    """Pin inputs before reading ZIP members. Never extract untrusted member paths."""
    import torch
    from src.cnn.evaluator import _load_compatible_model
    from src.cnn.model import validate_cnn_config

    root = Path("data/captchas")
    with TemporaryDirectory(prefix="dt23-locked-") as tmp:
        work = Path(tmp)
        ocr = work/"results_v3.csv"
        for suffix, expected in [(".csv", V3_CSV), (".metadata.json", V3_METADATA)]:
            target = ocr.with_suffix(suffix)
            target.write_bytes(_locked_bytes(handoff/"Trung_OCR"/target.name, expected))

        package = _locked_bytes(handoff/"Tram_CNN/L05_cnn_handoff.zip", CNN_ZIP)
        cnn = work/"results.csv"
        checkpoint = work/"cnn_best.pt"
        with ZipFile(io.BytesIO(package)) as archive:
            for target in (cnn, cnn.with_suffix(".metadata.json")):
                target.write_bytes(archive.read(f"{CNN_RUN}/{target.name}"))
            checkpoint.write_bytes(archive.read(checkpoint.name))
            meta = json.loads(cnn.with_suffix(".metadata.json").read_bytes())
            if (meta["run_id"] != CNN_RUN or meta["checkpoint_sha256"] != CHECKPOINT
                    or meta["checkpoint"]["sha256"] != CHECKPOINT
                    or digest(checkpoint.read_bytes()) != CHECKPOINT
                    or meta["error_log_sha256"] != digest(archive.read(f"{CNN_RUN}/errors.json"))):
                raise ValueError("CNN run or checkpoint mismatch")
            config = json.loads(archive.read("cnn.json"))
            if config != json.loads(Path("config/cnn.json").read_bytes()):
                raise ValueError("CNN config mismatch")
        identity = json.loads(ocr.with_suffix(".metadata.json").read_bytes())["dataset_identity"]
        _, payload, _ = _load_compatible_model(
            checkpoint, validate_cnn_config(config), torch.device("cpu"),
            manifest=root/"manifest.csv", manifest_sha256=identity["manifest_sha256"],
            verified_root=root.resolve(), expected_identity=identity)
        if payload["checkpoint_id"] != meta["checkpoint"]["checkpoint_id"]:
            raise ValueError("CNN checkpoint ID mismatch")

        package = _locked_bytes(handoff/"Quan_Survey/Human-FINAL-v2.zip", HUMAN_V2)
        human = work/"Human.zip"
        with ZipFile(io.BytesIO(package)) as archive:
            human.write_bytes(archive.read(human.name))
            # This registry supports internal reconciliation only, not proof of distinct people.
            sessions = json.loads(archive.read("sessions.json"))
        yield human, ocr, cnn, sessions


def preliminary(handoff: Path, output: Path):
    base = Path("data/captchas")
    with locked_inputs(handoff) as inputs:
        return compare(base/"manifest.csv", base/"common.csv", *inputs, output,
                       official=False, charts=True)
