"""Module: src/cnn/evaluator.py
Assigned owner: Trâm
Responsibility: Đo CNN
Input: evaluate(manifest: Path, config: Config, checkpoint: Path, run_id: str, output: Path) -> Path
Output: Tệp CSV kết quả suy luận CNN trên tập test theo chuẩn DATA_CONTRACT.md.
Development status: A04_IMPLEMENTED
AI assistance: Codex generated INIT01/L01 interfaces; Trâm and Antigravity implemented A04 evaluation.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import Any

import torch
from PIL import Image

from src.common.contracts import (
    CONTRACT_VERSION,
    HEADERS,
    Config,
    normalize,
    read_machine,
    validate,
)
from src.common.utils import dataset_identity, require_same_dataset
from .dataset import decode_indices, image_to_tensor, validate_manifest
from .model import build_model, extract_model_spec, validate_cnn_config
from .train import _detect_canonical_profile

RUN_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def _load_compatible_model(
    checkpoint: Path,
    norm_config: dict[str, Any],
    device: torch.device,
    dataset_meta: dict[str, str] | None = None,
) -> torch.nn.Module:
    """Load checkpoint and verify contract/architecture compatibility."""
    if not checkpoint.exists() or not checkpoint.is_file():
        raise RuntimeError(f"Checkpoint file does not exist: {checkpoint}")
    try:
        payload = torch.load(checkpoint, map_location=device, weights_only=True)
    except Exception as exc:
        raise RuntimeError(f"Failed to load checkpoint {checkpoint}: {exc}") from exc

    if not isinstance(payload, dict):
        raise RuntimeError("Incompatible checkpoint: expected dictionary payload")
    if payload.get("contract_version") != CONTRACT_VERSION:
        raise RuntimeError(
            f"Incompatible checkpoint contract_version: {payload.get('contract_version')!r}"
        )
    if payload.get("model_architecture") != "CaptchaCNN":
        raise RuntimeError(
            f"Incompatible checkpoint model_architecture: {payload.get('model_architecture')!r}"
        )
    expected_spec = extract_model_spec(norm_config)
    if payload.get("model_spec") != expected_spec:
        raise RuntimeError("Incompatible checkpoint model_spec for current config")
    ckpt_identity = payload.get("dataset_identity")
    if dataset_meta is not None and isinstance(ckpt_identity, dict):
        require_same_dataset(ckpt_identity, dataset_meta)

    state_dict = payload.get("state_dict")
    if not isinstance(state_dict, dict):
        raise RuntimeError("Incompatible checkpoint: missing state_dict")

    model = build_model(norm_config).to(device)
    try:
        model.load_state_dict(state_dict, strict=True)
    except Exception as exc:
        raise RuntimeError(f"Incompatible checkpoint state_dict: {exc}") from exc
    model.eval()
    return model


def _predict_single(
    decoded_image: Image.Image,
    model: torch.nn.Module,
    device: torch.device,
) -> str:
    """Preprocess decoded PIL image, run forward pass, and decode 5-char prediction."""
    tensor = image_to_tensor(decoded_image).unsqueeze(0).to(device)
    with torch.no_grad():
        logits = model(tensor)
    if logits.ndim != 3 or logits.shape[0] != 1:
        raise RuntimeError(f"Unexpected logits shape: {tuple(logits.shape)}")
    indices = logits.argmax(dim=-1).squeeze(0).cpu().tolist()
    return decode_indices(indices)


def _atomic_write_csv(
    rows: list[dict[str, str]],
    output: Path,
    manifest_rows: list[dict[str, str]],
) -> None:
    if output.exists():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent, prefix=".cnn-eval-") as tmp_dir:
        staging = Path(tmp_dir) / output.name
        with staging.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=HEADERS["machine"], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        with staging.open("r", encoding="utf-8", newline="") as stream:
            read_machine(stream, "CNN", manifest_rows)
        if output.exists():
            raise FileExistsError(output)
        staging.replace(output)


def _atomic_write_errors(errors: list[dict[str, str]], path: Path) -> None:
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent, prefix=".cnn-err-") as tmp_dir:
        staging = Path(tmp_dir) / path.name
        staging.write_text(json.dumps(errors, indent=2) + "\n", encoding="utf-8")
        if path.exists():
            raise FileExistsError(path)
        staging.replace(path)


def evaluate(
    manifest: Path,
    config: Config,
    checkpoint: Path,
    run_id: str,
    output: Path,
    *,
    error_log: Path | None = None,
    dataset_meta: dict[str, str] | None = None,
) -> Path:
    """Nạp trọng số tương thích và test khóa, trả CSV CNN theo run."""
    if not isinstance(manifest, Path) or not isinstance(checkpoint, Path) or not isinstance(output, Path):
        raise ValueError("manifest, checkpoint, and output must be pathlib.Path instances")
    if error_log is not None and not isinstance(error_log, Path):
        raise ValueError("error_log must be a pathlib.Path or None")
    if not isinstance(run_id, str) or not RUN_ID_RE.fullmatch(run_id):
        raise ValueError(f"run_id must match ^[A-Za-z0-9_-]{{1,64}}$, got {run_id!r}")
    if output.exists():
        raise FileExistsError(output)
    if error_log is not None and error_log.exists():
        raise FileExistsError(error_log)

    norm = validate_cnn_config(config)
    device_name = norm["device"]
    if device_name == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA device requested in config but CUDA is not available")
    device = torch.device(device_name)

    # Validate manifest schema and verify every test PNG decodes cleanly before evaluation.
    records = validate_manifest(
        manifest,
        require_all_splits=False,
        require_ratio=False,
        verify_pixel_disjointness=False,
        decode_splits={"test"},
    )
    test_records = [(row, path) for row, path in records if row["split"] == "test"]
    if not test_records:
        raise ValueError("Manifest contains no test samples")

    # Load weights once outside the per-sample latency timer.
    model = _load_compatible_model(checkpoint, norm, device, dataset_meta=dataset_meta)

    results: list[dict[str, str]] = []
    errors: list[dict[str, str]] = []
    seen_keys: set[tuple[str, str, str]] = set()

    for row, img_path in test_records:
        sample_id = row["sample_id"]
        level = row["level"]
        key = (run_id, "CNN", sample_id)
        if key in seen_keys:
            raise ValueError(f"Duplicate output key {key}")
        seen_keys.add(key)

        with Image.open(img_path) as img:
            img.load()
            decoded_image = img.copy()

        try:
            start = perf_counter()
            raw_pred = _predict_single(decoded_image, model, device)
            prediction = normalize(raw_pred)
            duration_ms = (perf_counter() - start) * 1000.0
            if not math.isfinite(duration_ms) or duration_ms < 0.0:
                raise RuntimeError(f"Invalid measured duration_ms: {duration_ms}")

            if prediction == "":
                status = "blank"
                correct = "0"
            else:
                status = "answered"
                correct = "1" if prediction == row["label"] else "0"
            duration_str = f"{duration_ms:.3f}"
        except Exception as exc:
            prediction = ""
            status = "technical_error"
            correct = ""
            duration_str = ""
            errors.append({
                "run_id": run_id,
                "sample_id": sample_id,
                "level": level,
                "error_type": type(exc).__name__,
                "reason": str(exc),
            })

        out_row = validate({
            "run_id": run_id,
            "sample_id": sample_id,
            "level": level,
            "method": "CNN",
            "prediction": prediction,
            "status": status,
            "correct": correct,
            "duration_ms": duration_str,
        }, "machine")
        results.append(out_row)

    _atomic_write_csv(results, output, [r for r, _ in records])
    if error_log is not None:
        _atomic_write_errors(errors, error_log)
    elif errors:
        _atomic_write_errors(errors, output.with_suffix(".errors.json"))

    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate trained CaptchaCNN on locked test split")
    parser.add_argument("--manifest", type=Path, default=Path("data/captchas/manifest.csv"))
    parser.add_argument("--config", type=Path, default=Path("config/cnn.json"))
    parser.add_argument("--checkpoint", type=Path, default=Path("models/cnn_best.pt"))
    parser.add_argument("--run-id", type=str, default="cnn_eval_01")
    parser.add_argument("--output", type=Path, default=Path("evidence/cnn/results.csv"))
    parser.add_argument("--error-log", type=Path, default=None)
    parser.add_argument("--skip-identity", action="store_true")
    args = parser.parse_args()

    identity = None
    profile = _detect_canonical_profile(args.manifest)
    if profile is not None and not args.skip_identity:
        identity = dataset_identity(profile)

    config = json.loads(args.config.read_text(encoding="utf-8"))
    out = evaluate(
        args.manifest,
        config,
        args.checkpoint,
        args.run_id,
        args.output,
        error_log=args.error_log,
        dataset_meta=identity,
    )
    print(f"Saved CNN evaluation CSV: {out}")


if __name__ == "__main__":
    main()
