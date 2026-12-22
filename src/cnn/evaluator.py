"""Module: src/cnn/evaluator.py
Assigned owner: Trâm
Responsibility: Đo CNN
Input: evaluate(manifest: Path, config: Config, checkpoint: Path, run_id: str, output: Path) -> Path
Output: Tệp CSV kết quả suy luận CNN trên tập test và JSON metadata theo từng run.
Development status: A04_HARDENED
AI assistance: Codex generated INIT01/L01 interfaces; Trâm and Antigravity implemented evaluation, identity enforcement, and run metadata.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
from datetime import datetime, timezone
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
from .train import (
    _OFFICIAL_RESULTS_PATH,
    _atomic_write_json,
    _collect_runtime_environment,
    _detect_canonical_profile,
    _resolve_dataset_identity,
    _sha256_file,
)

RUN_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


def _load_compatible_model(
    checkpoint: Path,
    norm_config: dict[str, Any],
    device: torch.device,
    *,
    manifest_sha256: str,
    expected_identity: dict[str, str] | None = None,
) -> tuple[torch.nn.Module, dict[str, Any], str]:
    """Load checkpoint and verify architecture, manifest checksum, and dataset identity."""
    if not checkpoint.exists() or not checkpoint.is_file():
        raise RuntimeError(f"Checkpoint file does not exist: {checkpoint}")
    checkpoint_sha256 = _sha256_file(checkpoint)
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

    ckpt_manifest_sha256 = payload.get("manifest_sha256")
    if not isinstance(ckpt_manifest_sha256, str) or ckpt_manifest_sha256 != manifest_sha256:
        raise RuntimeError(
            "Incompatible checkpoint manifest_sha256: "
            f"expected {manifest_sha256!r}, got {ckpt_manifest_sha256!r}"
        )

    ckpt_identity = payload.get("dataset_identity")
    if expected_identity is not None:
        if not isinstance(ckpt_identity, dict):
            raise RuntimeError("Incompatible checkpoint: missing required dataset_identity")
        require_same_dataset(ckpt_identity, expected_identity)
    elif ckpt_identity is not None:
        if not isinstance(ckpt_identity, dict):
            raise RuntimeError("Incompatible checkpoint: invalid dataset_identity type")
        require_same_dataset(ckpt_identity, ckpt_identity)
        if ckpt_identity.get("manifest_sha256") != manifest_sha256:
            raise RuntimeError(
                "Incompatible checkpoint dataset_identity.manifest_sha256 for evaluated manifest"
            )

    state_dict = payload.get("state_dict")
    if not isinstance(state_dict, dict):
        raise RuntimeError("Incompatible checkpoint: missing state_dict")

    model = build_model(norm_config).to(device)
    try:
        model.load_state_dict(state_dict, strict=True)
    except Exception as exc:
        raise RuntimeError(f"Incompatible checkpoint state_dict: {exc}") from exc
    model.eval()
    return model, payload, checkpoint_sha256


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


def evaluate(
    manifest: Path,
    config: Config,
    checkpoint: Path,
    run_id: str,
    output: Path,
    *,
    error_log: Path | None = None,
    dataset_meta: dict[str, str] | None = None,
    metadata_path: Path | None = None,
) -> Path:
    """Nạp trọng số tương thích, xác thực identity/checksum và test khóa, trả CSV CNN theo run."""
    if not isinstance(manifest, Path) or not isinstance(checkpoint, Path) or not isinstance(output, Path):
        raise ValueError("manifest, checkpoint, and output must be pathlib.Path instances")
    if error_log is not None and not isinstance(error_log, Path):
        raise ValueError("error_log must be a pathlib.Path or None")
    if metadata_path is not None and not isinstance(metadata_path, Path):
        raise ValueError("metadata_path must be a pathlib.Path or None")
    if not isinstance(run_id, str) or not RUN_ID_RE.fullmatch(run_id):
        raise ValueError(f"run_id must match ^[A-Za-z0-9_-]{{1,64}}$, got {run_id!r}")
    resolved_meta_path = metadata_path if metadata_path is not None else output.with_suffix(".metadata.json")
    if resolved_meta_path.resolve() == output.resolve():
        raise ValueError("metadata_path must differ from output CSV path")
    if output.exists():
        raise FileExistsError(output)
    if resolved_meta_path.exists():
        raise FileExistsError(resolved_meta_path)
    if error_log is not None and error_log.exists():
        raise FileExistsError(error_log)

    norm = validate_cnn_config(config)
    device_name = norm["device"]
    if device_name == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA device requested in config but CUDA is not available")
    device = torch.device(device_name)

    resolved_identity, manifest_sha256 = _resolve_dataset_identity(
        manifest,
        dataset_meta,
        artifact_path=output,
        official_artifact_path=_OFFICIAL_RESULTS_PATH,
    )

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
    model, payload, checkpoint_sha256 = _load_compatible_model(
        checkpoint,
        norm,
        device,
        manifest_sha256=manifest_sha256,
        expected_identity=resolved_identity,
    )

    eval_start = perf_counter()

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

    total_eval_s = perf_counter() - eval_start
    _atomic_write_csv(results, output, [r for r, _ in records])
    results_csv_sha256 = _sha256_file(output)

    written_error_log: Path | None = None
    if error_log is not None:
        _atomic_write_json(errors, error_log, sort_keys=False)
        written_error_log = error_log
    elif errors:
        fallback_err = output.with_suffix(".errors.json")
        _atomic_write_json(errors, fallback_err, sort_keys=False)
        written_error_log = fallback_err

    common_path = manifest.parent / "common.csv"
    common_sha256 = _sha256_file(common_path) if common_path.is_file() else None
    effective_identity = (
        dict(resolved_identity)
        if resolved_identity is not None
        else (dict(payload["dataset_identity"]) if isinstance(payload.get("dataset_identity"), dict) else None)
    )
    answered_count = sum(1 for row in results if row["status"] == "answered")
    blank_count = sum(1 for row in results if row["status"] == "blank")
    tech_err_count = sum(1 for row in results if row["status"] == "technical_error")
    correct_count = sum(1 for row in results if row["correct"] == "1")

    run_metadata: dict[str, Any] = {
        "contract_version": CONTRACT_VERSION,
        "run_id": run_id,
        "method": "CNN",
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dataset_identity": effective_identity,
        "manifest": {
            "path": manifest.as_posix(),
            "sha256": manifest_sha256,
            "common_sha256": common_sha256,
            "test_samples": len(test_records),
        },
        "checkpoint": {
            "path": checkpoint.as_posix(),
            "sha256": checkpoint_sha256,
            "checkpoint_id": payload.get("checkpoint_id"),
            "selected_epoch": payload.get("selected_epoch"),
            "best_val_loss": payload.get("best_val_loss"),
            "best_val_char_acc": payload.get("best_val_char_acc"),
            "best_val_seq_acc": payload.get("best_val_seq_acc"),
            "train_manifest_sha256": payload.get("manifest_sha256"),
        },
        "checkpoint_sha256": checkpoint_sha256,
        "config": {
            **norm,
            "model_spec": extract_model_spec(norm),
        },
        "environment": _collect_runtime_environment(device),
        "output_csv": output.as_posix(),
        "results_csv_sha256": results_csv_sha256,
        "error_log_path": written_error_log.as_posix() if written_error_log is not None else None,
        "error_log_sha256": _sha256_file(written_error_log) if written_error_log is not None else None,
        "summary": {
            "total_rows": len(results),
            "answered": answered_count,
            "blank": blank_count,
            "technical_error": tech_err_count,
            "correct": correct_count,
            "total_eval_seconds": round(total_eval_s, 3),
        },
    }
    _atomic_write_json(run_metadata, resolved_meta_path, sort_keys=True)

    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate trained CaptchaCNN on locked test split")
    parser.add_argument("--manifest", type=Path, default=Path("data/captchas/manifest.csv"))
    parser.add_argument("--config", type=Path, default=Path("config/cnn.json"))
    parser.add_argument("--checkpoint", type=Path, default=Path("models/cnn_best.pt"))
    parser.add_argument("--run-id", type=str, default="cnn_eval_01")
    parser.add_argument("--output", type=Path, default=Path("evidence/cnn/results.csv"))
    parser.add_argument("--error-log", type=Path, default=None)
    parser.add_argument("--metadata", type=Path, default=None)
    args = parser.parse_args()

    profile = _detect_canonical_profile(args.manifest)
    # Full dataset verification is unconditionally enforced inside evaluate().
    identity = dataset_identity(profile) if profile == "smoke" else None

    config = json.loads(args.config.read_text(encoding="utf-8"))
    out = evaluate(
        args.manifest,
        config,
        args.checkpoint,
        args.run_id,
        args.output,
        error_log=args.error_log,
        dataset_meta=identity,
        metadata_path=args.metadata,
    )
    print(f"Saved CNN evaluation CSV: {out}")


if __name__ == "__main__":
    main()
