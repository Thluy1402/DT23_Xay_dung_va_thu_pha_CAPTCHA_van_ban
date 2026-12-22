"""Module: src/cnn/train.py
Assigned owner: Trâm
Responsibility: Huấn luyện cục bộ
Input: train(manifest: Path, config: Config, checkpoint: Path) -> Path
Output: Đường dẫn checkpoint trọng số tốt nhất theo tập validation.
Development status: A03_HARDENED
AI assistance: Codex generated INIT01/L01 interfaces; Trâm and Antigravity implemented training, validation selection, and PR #5 identity hardening.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import Any

import numpy as np
import torch
from PIL import Image
from torch import Tensor, nn
from torch.utils.data import DataLoader

from src.common.contracts import CONTRACT_VERSION, Config
from src.common.utils import _reference, dataset_identity, require_same_dataset
from .dataset import load_split, validate_manifest
from .model import build_model, extract_model_spec, validate_cnn_config

_OFFICIAL_FULL_MANIFEST_PATH = Path("data/captchas/manifest.csv")
_OFFICIAL_SMOKE_MANIFEST_PATH = Path("data/captchas/smoke/manifest.csv")
_OFFICIAL_CHECKPOINT_PATH = Path("models/cnn_best.pt")
_OFFICIAL_RESULTS_PATH = Path("evidence/cnn/results.csv")


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _collect_runtime_environment(device: torch.device) -> dict[str, Any]:
    return {
        "contract_version": CONTRACT_VERSION,
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "in_virtualenv": sys.prefix != sys.base_prefix,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "torch_version": torch.__version__,
        "numpy_version": np.__version__,
        "pillow_version": Image.__version__,
        "device": str(device),
        "torch_num_threads": int(torch.get_num_threads()),
    }


def _detect_canonical_profile(manifest: Path) -> str | None:
    resolved = manifest.resolve()
    cwd = Path.cwd().resolve()
    if resolved == (cwd / _OFFICIAL_FULL_MANIFEST_PATH).resolve():
        return "full"
    if resolved == (cwd / _OFFICIAL_SMOKE_MANIFEST_PATH).resolve():
        return "smoke"
    return None


def _verify_dataset_meta_matches_files(
    dataset_meta: dict[str, str],
    manifest: Path,
    manifest_sha256: str,
) -> None:
    """Verify caller-supplied dataset_meta against approved identity constants and actual CSV files."""
    require_same_dataset(dataset_meta, dataset_meta)
    if dataset_meta.get("manifest_sha256") != manifest_sha256:
        raise ValueError(
            "dataset_meta manifest_sha256 mismatch: "
            f"expected {dataset_meta.get('manifest_sha256')!r}, actual {manifest_sha256!r}"
        )
    common_path = manifest.parent / "common.csv"
    if not common_path.is_file():
        raise ValueError(
            f"dataset_meta common_sha256 cannot be verified; missing sibling file: {common_path}"
        )
    common_sha256 = _sha256_file(common_path)
    if dataset_meta.get("common_sha256") != common_sha256:
        raise ValueError(
            "dataset_meta common_sha256 mismatch: "
            f"expected {dataset_meta.get('common_sha256')!r}, actual {common_sha256!r}"
        )


def _resolve_dataset_identity(
    manifest: Path,
    dataset_meta: dict[str, str] | None,
    *,
    artifact_path: Path | None = None,
    official_artifact_path: Path | None = None,
) -> tuple[dict[str, str] | None, str]:
    """Enforce dataset identity and manifest/common SHA-256 checks for CLI and direct calls."""
    if not manifest.exists() or not manifest.is_file():
        raise FileNotFoundError(manifest)
    manifest_sha256 = _sha256_file(manifest)

    if dataset_meta is not None:
        _verify_dataset_meta_matches_files(dataset_meta, manifest, manifest_sha256)

    full_ref = _reference("full")
    canonical_profile = _detect_canonical_profile(manifest)
    cwd = Path.cwd().resolve()
    is_official_artifact = (
        artifact_path is not None
        and official_artifact_path is not None
        and artifact_path.resolve() == (cwd / official_artifact_path).resolve()
    )
    is_official_full = (
        canonical_profile == "full"
        or manifest_sha256 == full_ref["manifest_sha256"]
        or (isinstance(dataset_meta, dict) and dataset_meta.get("profile") == "full")
        or is_official_artifact
    )

    if is_official_full:
        verified = dict(dataset_identity("full"))
        if verified.get("manifest_sha256") != manifest_sha256:
            raise ValueError(
                "Official full verification failed: manifest_sha256 does not match full dataset"
            )
        common_path = manifest.parent / "common.csv"
        if not common_path.is_file() or _sha256_file(common_path) != verified.get("common_sha256"):
            raise ValueError(
                "Official full verification failed: sibling common.csv does not match full dataset"
            )
        if dataset_meta is not None:
            require_same_dataset(verified, dataset_meta)
        return verified, manifest_sha256

    if dataset_meta is not None:
        return dict(dataset_meta), manifest_sha256

    return None, manifest_sha256


def _set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def _evaluate_loader(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    device: torch.device,
) -> dict[str, float]:
    model.eval()
    total_loss = 0.0
    total_samples = 0
    correct_chars = 0
    total_chars = 0
    correct_seqs = 0

    with torch.no_grad():
        for images, targets, _ in loader:
            images = images.to(device)
            targets = targets.to(device)
            logits = model(images)
            loss = criterion(logits.reshape(-1, logits.shape[-1]), targets.reshape(-1))

            batch_n = images.shape[0]
            total_loss += float(loss.item()) * batch_n
            total_samples += batch_n

            preds = logits.argmax(dim=-1)
            matches = preds == targets
            correct_chars += int(matches.sum().item())
            total_chars += int(matches.numel())
            correct_seqs += int(matches.all(dim=1).sum().item())

    if total_samples == 0:
        raise RuntimeError("DataLoader yielded 0 samples")
    return {
        "loss": total_loss / total_samples,
        "char_acc": correct_chars / total_chars,
        "seq_acc": correct_seqs / total_samples,
    }


def _atomic_write_checkpoint(payload: dict[str, Any], checkpoint: Path) -> None:
    if checkpoint.exists():
        raise FileExistsError(checkpoint)
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=checkpoint.parent, prefix=".cnn-ckpt-") as tmp_dir:
        staging = Path(tmp_dir) / checkpoint.name
        torch.save(payload, staging)
        if checkpoint.exists():
            raise FileExistsError(checkpoint)
        staging.replace(checkpoint)


def _atomic_write_json(data: Any, path: Path, *, sort_keys: bool = True) -> None:
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent, prefix=".cnn-log-") as tmp_dir:
        staging = Path(tmp_dir) / path.name
        staging.write_text(json.dumps(data, indent=2, sort_keys=sort_keys) + "\n", encoding="utf-8")
        if path.exists():
            raise FileExistsError(path)
        staging.replace(path)


def train(
    manifest: Path,
    config: Config,
    checkpoint: Path,
    *,
    log_path: Path | None = None,
    dataset_meta: dict[str, str] | None = None,
) -> Path:
    """Sau kiểm giao nguồn và toàn vẹn tập, học trên train và chọn theo validation, trả đường dẫn checkpoint.

    Learns strictly on the train split and selects checkpoint strictly on validation metrics;
    pre-training checks only verify dataset integrity and split isolation on disk and never use
    test samples or labels to train or tune the model.
    """
    if not isinstance(manifest, Path) or not isinstance(checkpoint, Path):
        raise ValueError("manifest and checkpoint must be pathlib.Path instances")
    if log_path is not None and not isinstance(log_path, Path):
        raise ValueError("log_path must be a pathlib.Path or None")
    if checkpoint.exists():
        raise FileExistsError(checkpoint)
    if log_path is not None and log_path.exists():
        raise FileExistsError(log_path)

    norm = validate_cnn_config(config)
    device_name = norm["device"]
    if device_name == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA device requested in config but CUDA is not available")
    device = torch.device(device_name)

    resolved_identity, manifest_sha256 = _resolve_dataset_identity(
        manifest,
        dataset_meta,
        artifact_path=checkpoint,
        official_artifact_path=_OFFICIAL_CHECKPOINT_PATH,
    )

    # Pre-training split isolation gate (TC11): validates sources, 80/10/10 ratios, and raw file hashes
    # across all splits without accessing test labels or decoding test pixels.
    validate_manifest(
        manifest,
        require_all_splits=True,
        require_ratio=True,
        verify_pixel_disjointness=False,
    )

    train_ds = load_split(manifest, "train")
    val_ds = load_split(manifest, "validation")

    seed = int(norm["seed"])
    _set_seed(seed)
    loader_gen = torch.Generator().manual_seed(seed)

    batch_size = int(norm["batch_size"])
    num_workers = int(norm["num_workers"])
    train_loader = DataLoader(
        train_ds,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        generator=loader_gen,
        drop_last=False,
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        drop_last=False,
    )

    model = build_model(norm).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=float(norm["learning_rate"]),
        weight_decay=float(norm["weight_decay"]),
    )

    epochs = int(norm["epochs"])
    history: list[dict[str, Any]] = []
    best_score: tuple[float, float, float] | None = None
    best_epoch = 0
    best_val_metrics: dict[str, float] = {}
    best_state_dict: dict[str, Tensor] | None = None

    train_start = perf_counter()
    for epoch in range(1, epochs + 1):
        epoch_start = perf_counter()
        model.train()
        running_loss = 0.0
        total_samples = 0
        correct_chars = 0
        total_chars = 0
        correct_seqs = 0

        for images, targets, _ in train_loader:
            images = images.to(device)
            targets = targets.to(device)
            optimizer.zero_grad(set_to_none=True)
            logits = model(images)
            loss = criterion(logits.reshape(-1, logits.shape[-1]), targets.reshape(-1))
            loss.backward()
            optimizer.step()

            batch_n = images.shape[0]
            running_loss += float(loss.item()) * batch_n
            total_samples += batch_n
            with torch.no_grad():
                preds = logits.argmax(dim=-1)
                matches = preds == targets
                correct_chars += int(matches.sum().item())
                total_chars += int(matches.numel())
                correct_seqs += int(matches.all(dim=1).sum().item())

        train_ms = (perf_counter() - epoch_start) * 1000.0
        train_loss = running_loss / total_samples
        train_char_acc = correct_chars / total_chars
        train_seq_acc = correct_seqs / total_samples

        val_start = perf_counter()
        val_metrics = _evaluate_loader(model, val_loader, criterion, device)
        val_ms = (perf_counter() - val_start) * 1000.0

        score = (val_metrics["seq_acc"], val_metrics["char_acc"], -val_metrics["loss"])
        if best_score is None or score > best_score:
            best_score = score
            best_epoch = epoch
            best_val_metrics = dict(val_metrics)
            best_state_dict = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}

        history.append({
            "epoch": epoch,
            "train_loss": round(train_loss, 6),
            "train_char_acc": round(train_char_acc, 6),
            "train_seq_acc": round(train_seq_acc, 6),
            "val_loss": round(val_metrics["loss"], 6),
            "val_char_acc": round(val_metrics["char_acc"], 6),
            "val_seq_acc": round(val_metrics["seq_acc"], 6),
            "train_duration_ms": round(train_ms, 3),
            "val_duration_ms": round(val_ms, 3),
            "selected": False,
        })

    if best_state_dict is None or best_epoch == 0:
        raise RuntimeError("Training completed without selecting a valid checkpoint")
    history[best_epoch - 1]["selected"] = True
    total_train_s = perf_counter() - train_start

    param_count = sum(int(p.numel()) for p in model.parameters())
    model_spec = extract_model_spec(norm)
    created_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    payload: dict[str, Any] = {
        "contract_version": CONTRACT_VERSION,
        "checkpoint_id": checkpoint.stem,
        "model_architecture": "CaptchaCNN",
        "model_spec": model_spec,
        "train_config": {
            "device": device_name,
            "seed": seed,
            "batch_size": batch_size,
            "num_workers": num_workers,
            "epochs": epochs,
            "learning_rate": float(norm["learning_rate"]),
            "weight_decay": float(norm["weight_decay"]),
        },
        "manifest_sha256": manifest_sha256,
        **({"dataset_identity": dict(resolved_identity)} if resolved_identity is not None else {}),
        "train_samples": len(train_ds),
        "validation_samples": len(val_ds),
        "parameter_count": param_count,
        "selected_epoch": best_epoch,
        "best_val_loss": round(best_val_metrics["loss"], 6),
        "best_val_char_acc": round(best_val_metrics["char_acc"], 6),
        "best_val_seq_acc": round(best_val_metrics["seq_acc"], 6),
        "total_train_seconds": round(total_train_s, 3),
        "created_utc": created_utc,
        "history": history,
        "state_dict": best_state_dict,
    }
    _atomic_write_checkpoint(payload, checkpoint)

    if log_path is not None:
        log_record = {k: v for k, v in payload.items() if k != "state_dict"}
        log_record["checkpoint_path"] = checkpoint.as_posix()
        log_record["checkpoint_sha256"] = _sha256_file(checkpoint)
        log_record["environment"] = _collect_runtime_environment(device)
        _atomic_write_json(log_record, log_path)

    return checkpoint


def main() -> None:
    parser = argparse.ArgumentParser(description="Train CaptchaCNN on train split and select by validation")
    parser.add_argument("--manifest", type=Path, default=Path("data/captchas/manifest.csv"))
    parser.add_argument("--config", type=Path, default=Path("config/cnn.json"))
    parser.add_argument("--checkpoint", type=Path, default=Path("models/cnn_best.pt"))
    parser.add_argument("--log", type=Path, default=None)
    args = parser.parse_args()

    profile = _detect_canonical_profile(args.manifest)
    # Full dataset verification is unconditionally enforced inside train().
    identity = dataset_identity(profile) if profile == "smoke" else None

    config = json.loads(args.config.read_text(encoding="utf-8"))
    ckpt = train(args.manifest, config, args.checkpoint, log_path=args.log, dataset_meta=identity)
    print(f"Saved validation-selected checkpoint: {ckpt}")


if __name__ == "__main__":
    main()
