"""Module: src/cnn/dataset.py
Assigned owner: Trâm
Responsibility: Nạp tập độc lập
Input: load_split(manifest: Path, split: str) -> Dataset[tuple[Tensor, Tensor, str]]
Output: Dataset trả bộ (image_tensor, label_tensor, sample_id) và kiểm tra tính sạch của split.
Development status: A02_HARDENED
AI assistance: Codex generated INIT01/L01 interfaces; Trâm and Antigravity implemented validation, dataset loading, and PR #5 root-binding hardening.
"""

from __future__ import annotations

import csv
import hashlib
import os
import re
from collections import defaultdict
from pathlib import Path, PurePosixPath
from typing import Sequence

import numpy as np
import torch
from PIL import Image, UnidentifiedImageError
from torch import Tensor
from torch.utils.data import Dataset

from src.common.contracts import (
    ALPHABET,
    HEADERS,
    IMAGE_SIZE,
    LABEL_LENGTH,
    LEVELS,
    SPLITS,
    validate,
)

SOURCE_ID_RE = re.compile(r"^S(\d{5})$")
CHAR_TO_IDX = {ch: idx for idx, ch in enumerate(ALPHABET)}
IDX_TO_CHAR = {idx: ch for idx, ch in enumerate(ALPHABET)}


def encode_label(label: str) -> Tensor:
    """Encode a 5-character contract label into an int64 tensor of indices [0..31]."""
    if not isinstance(label, str) or len(label) != LABEL_LENGTH:
        raise ValueError(f"Label must be a {LABEL_LENGTH}-character string, got {label!r}")
    indices = []
    for ch in label:
        idx = CHAR_TO_IDX.get(ch)
        if idx is None:
            raise ValueError(f"Character {ch!r} is outside contract alphabet")
        indices.append(idx)
    return torch.tensor(indices, dtype=torch.int64)


def decode_indices(indices: Sequence[int] | Tensor) -> str:
    """Decode 5 integer class indices [0..31] into a CAPTCHA string."""
    seq = indices.tolist() if isinstance(indices, Tensor) else list(indices)
    if len(seq) != LABEL_LENGTH:
        raise ValueError(f"Expected {LABEL_LENGTH} predicted positions, got {len(seq)}")
    chars = []
    for idx in seq:
        if isinstance(idx, bool) or not isinstance(idx, int) or idx not in IDX_TO_CHAR:
            raise ValueError(f"Class index out of range [0..{len(ALPHABET) - 1}]: {idx!r}")
        chars.append(IDX_TO_CHAR[idx])
    return "".join(chars)


def image_to_tensor(image: Image.Image) -> Tensor:
    """Convert a validated 160x64 image to a float32 tensor of shape [1, 64, 160] in [0, 1]."""
    if not isinstance(image, Image.Image) or image.size != IMAGE_SIZE:
        raise ValueError(f"Expected PIL image of size {IMAGE_SIZE}")
    gray = image.convert("L")
    arr = np.asarray(gray, dtype=np.float32) / 255.0
    return torch.from_numpy(arr.copy()).unsqueeze(0)


def _find_project_and_data_root(
    manifest: Path,
    *,
    expected_root: Path | None = None,
) -> tuple[Path, Path, PurePosixPath]:
    """Locate and bind the workspace root and manifest's dataset directory without cwd fallback."""
    if not isinstance(manifest, Path):
        raise ValueError("manifest must be a pathlib.Path")
    if expected_root is not None and not isinstance(expected_root, Path):
        raise ValueError("expected_root must be a pathlib.Path or None")
    if manifest.is_symlink():
        raise ValueError(f"Manifest must not be a symbolic link: {manifest}")

    resolved_manifest = manifest.resolve()
    resolved_dir = resolved_manifest.parent

    if expected_root is not None:
        if expected_root.is_symlink():
            raise ValueError(f"expected_root must not be a symbolic link: {expected_root}")
        resolved_expected = expected_root.resolve()
        if resolved_dir != resolved_expected:
            raise ValueError(
                f"Manifest dataset root mismatch: manifest resides in {resolved_dir}, expected {resolved_expected}"
            )

    for ancestor in (resolved_dir, *resolved_dir.parents):
        candidate_data_root = (ancestor / "data" / "captchas").resolve()
        if resolved_dir == candidate_data_root or resolved_dir.is_relative_to(candidate_data_root):
            rel_dataset_dir = PurePosixPath(*resolved_dir.relative_to(ancestor).parts)
            return ancestor, resolved_dir, rel_dataset_dir

    raise ValueError(
        f"Manifest must reside inside a data/captchas/ dataset directory (found {resolved_dir})"
    )


def resolve_manifest_image(
    image_path: str,
    sample_id: str,
    manifest: Path,
    *,
    expected_root: Path | None = None,
) -> Path:
    """Resolve and validate a relative manifest image_path strictly bound to the verified dataset root."""
    if not isinstance(image_path, str) or not image_path or "\\" in image_path:
        raise ValueError(f"Invalid relative POSIX image_path: {image_path!r}")
    posix = PurePosixPath(image_path)
    if posix.is_absolute() or ".." in posix.parts or posix.name != f"{sample_id}.png":
        raise ValueError(f"Invalid or mismatched image_path {image_path!r} for {sample_id!r}")
    if len(posix.parts) < 3 or posix.parts[:2] != ("data", "captchas"):
        raise ValueError(f"image_path must reside inside data/captchas/: {image_path!r}")

    _, dataset_root, rel_dataset_dir = _find_project_and_data_root(
        manifest,
        expected_root=expected_root,
    )
    expected_posix = (rel_dataset_dir / "images" / f"{sample_id}.png").as_posix()
    if posix.as_posix() != expected_posix:
        raise ValueError(
            f"Image path {image_path!r} does not match dataset root {rel_dataset_dir.as_posix()!r}"
        )

    if os.path.islink(dataset_root):
        raise ValueError(f"Dataset root must not be a symbolic link: {dataset_root}")
    images_dir = dataset_root / "images"
    if not os.path.lexists(images_dir) or images_dir.is_symlink() or not images_dir.is_dir():
        raise FileNotFoundError(f"Images directory not found or redirected: {images_dir}")
    resolved_images_dir = images_dir.resolve(strict=True)
    if resolved_images_dir != images_dir:
        raise ValueError(f"Images directory redirected outside dataset root: {images_dir}")

    candidate = resolved_images_dir / f"{sample_id}.png"
    if candidate.is_symlink():
        raise ValueError(f"Image file must not be a symbolic link: {candidate}")
    if not os.path.lexists(candidate):
        raise FileNotFoundError(f"Image file not found: {candidate}")
    resolved = candidate.resolve(strict=True)
    if resolved != candidate or not resolved.is_relative_to(resolved_images_dir):
        raise ValueError(f"Image path redirected outside bound dataset root {resolved_images_dir}: {image_path!r}")
    if not resolved.is_file():
        raise OSError(f"Image path is not a regular file: {resolved}")
    return resolved


def _read_png_pixel_digest(path: Path) -> bytes:
    """Open and validate PNG 160x64 image, returning a SHA-256 digest of its grayscale pixels."""
    try:
        with Image.open(path) as img:
            if img.format != "PNG":
                raise ValueError(f"Expected PNG image format, got {img.format!r} for {path}")
            if img.size != IMAGE_SIZE:
                raise ValueError(f"Expected PNG size {IMAGE_SIZE}, got {img.size} for {path}")
            gray = img.convert("L")
            return hashlib.sha256(gray.tobytes()).digest()
    except (UnidentifiedImageError, OSError) as exc:
        raise OSError(f"Corrupt or unreadable PNG image {path}: {exc}") from exc


def _validate_manifest_row(
    row: dict[str, str],
    row_num: int,
    seen_samples: set[str],
    seen_source_levels: set[tuple[str, str]],
    seen_paths: set[str],
) -> None:
    """Validate single-row schema constraints per docs/DATA_CONTRACT.md."""
    if None in row or any(row.get(col) is None for col in HEADERS["manifest"]):
        raise ValueError(f"Manifest row {row_num} has missing or extra columns")
    for col in HEADERS["manifest"]:
        val = row[col]
        if not isinstance(val, str) or not val or val != val.strip():
            raise ValueError(f"Manifest row {row_num} field {col!r} is empty or has padding whitespace")

    source_id = row["source_id"]
    match = SOURCE_ID_RE.fullmatch(source_id)
    if not match or int(match.group(1)) < 1:
        raise ValueError(f"Manifest row {row_num} invalid source_id: {source_id!r}")

    level = row["level"]
    if level not in LEVELS:
        raise ValueError(f"Manifest row {row_num} invalid level: {level!r}")

    sample_id = row["sample_id"]
    if sample_id != f"{source_id}_{level}":
        raise ValueError(f"Manifest row {row_num} sample_id {sample_id!r} mismatches {source_id}_{level}")
    if sample_id in seen_samples:
        raise ValueError(f"Duplicate sample_id in manifest: {sample_id!r}")
    seen_samples.add(sample_id)

    pair = (source_id, level)
    if pair in seen_source_levels:
        raise ValueError(f"Duplicate (source_id, level) pair in manifest: {pair}")
    seen_source_levels.add(pair)

    split_name = row["split"]
    if split_name not in SPLITS:
        raise ValueError(f"Manifest row {row_num} invalid split: {split_name!r}")

    label = row["label"]
    if len(label) != LABEL_LENGTH or set(label) - set(ALPHABET):
        raise ValueError(f"Manifest row {row_num} invalid label {label!r}")

    image_path = row["image_path"]
    if image_path in seen_paths:
        raise ValueError(f"Duplicate image_path in manifest: {image_path!r}")
    seen_paths.add(image_path)

    # Cross-check against shared L04A contract validator.
    validate(row, "manifest")


def validate_manifest(
    manifest: Path,
    *,
    require_all_splits: bool = False,
    require_ratio: bool = False,
    verify_pixel_disjointness: bool = False,
    decode_splits: set[str] | None = None,
    expected_root: Path | None = None,
) -> list[tuple[dict[str, str], Path]]:
    """Validate manifest schema, source-split isolation, and image integrity.

    Returns a list of ``(row, resolved_image_path)`` pairs.
    """
    if not isinstance(manifest, Path):
        raise ValueError("manifest must be a pathlib.Path")
    if not manifest.exists():
        raise FileNotFoundError(f"Manifest not found: {manifest}")
    if not manifest.is_file():
        raise OSError(f"Manifest is not a regular file: {manifest}")
    _, bound_dataset_root, _ = _find_project_and_data_root(manifest, expected_root=expected_root)

    with manifest.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != list(HEADERS["manifest"]):
            raise ValueError(
                f"Invalid manifest header: expected {list(HEADERS['manifest'])}, got {reader.fieldnames}"
            )
        rows = list(reader)

    if not rows:
        raise ValueError("Manifest is empty")

    seen_samples: set[str] = set()
    seen_source_levels: set[tuple[str, str]] = set()
    seen_paths: set[str] = set()
    source_split: dict[str, str] = {}
    source_label: dict[str, str] = {}
    source_levels: dict[str, set[str]] = defaultdict(set)
    level_split_counts: dict[str, dict[str, int]] = {
        lvl: {sp: 0 for sp in SPLITS} for lvl in LEVELS
    }

    records: list[tuple[dict[str, str], Path]] = []
    file_hashes_by_split: dict[str, set[bytes]] = defaultdict(set)
    pixel_hashes_by_split: dict[str, set[bytes]] = defaultdict(set)

    for idx, row in enumerate(rows, start=2):
        _validate_manifest_row(row, idx, seen_samples, seen_source_levels, seen_paths)
        source_id = row["source_id"]
        split_name = row["split"]
        level = row["level"]
        label = row["label"]

        prev_split = source_split.get(source_id)
        if prev_split is not None and prev_split != split_name:
            raise ValueError(
                f"Source leakage across splits: source_id={source_id!r} appears in both {prev_split!r} and {split_name!r}"
            )
        source_split[source_id] = split_name

        prev_label = source_label.get(source_id)
        if prev_label is not None and prev_label != label:
            raise ValueError(
                f"Inconsistent label for source_id={source_id!r}: {prev_label!r} vs {label!r}"
            )
        source_label[source_id] = label
        source_levels[source_id].add(level)
        level_split_counts[level][split_name] += 1

        resolved = resolve_manifest_image(
            row["image_path"],
            row["sample_id"],
            manifest,
            expected_root=bound_dataset_root,
        )
        raw_digest = hashlib.sha256(resolved.read_bytes()).digest()
        file_hashes_by_split[split_name].add(raw_digest)

        should_decode = verify_pixel_disjointness or (decode_splits is not None and split_name in decode_splits)
        if should_decode:
            pix_digest = _read_png_pixel_digest(resolved)
            if verify_pixel_disjointness:
                pixel_hashes_by_split[split_name].add(pix_digest)

        records.append((row, resolved))

    for i, sp_a in enumerate(SPLITS):
        for sp_b in SPLITS[i + 1 :]:
            if file_hashes_by_split[sp_a] & file_hashes_by_split[sp_b]:
                raise ValueError(f"Duplicate image file content detected across splits {sp_a!r} and {sp_b!r}")
            if verify_pixel_disjointness and (pixel_hashes_by_split[sp_a] & pixel_hashes_by_split[sp_b]):
                raise ValueError(f"Duplicate decoded image pixels detected across splits {sp_a!r} and {sp_b!r}")

    if require_all_splits or require_ratio:
        for sp in SPLITS:
            if not any(row["split"] == sp for row, _ in records):
                raise ValueError(f"Manifest is missing split {sp!r}")
        for source_id, lvls in source_levels.items():
            if lvls != set(LEVELS):
                raise ValueError(
                    f"Source {source_id!r} missing required noise levels: got {sorted(lvls)}"
                )

    if require_ratio:
        for level in LEVELS:
            counts = level_split_counts[level]
            total = sum(counts.values())
            if total == 0 or counts["train"] * 10 != total * 8 or counts["validation"] * 10 != total or counts["test"] * 10 != total:
                raise ValueError(
                    f"Split ratio violation for level {level!r}: {counts} does not match 80/10/10"
                )

    return records


def verify_split_integrity(manifest: Path, *, expected_root: Path | None = None) -> dict[str, object]:
    """Full split-isolation audit (TC11): validates schema, source disjointness, pixel hashes, and 80/10/10 ratios."""
    records = validate_manifest(
        manifest,
        require_all_splits=True,
        require_ratio=True,
        verify_pixel_disjointness=True,
        expected_root=expected_root,
    )
    counts: dict[str, dict[str, int]] = {sp: {lvl: 0 for lvl in LEVELS} for sp in SPLITS}
    sources_per_split: dict[str, set[str]] = {sp: set() for sp in SPLITS}
    for row, _ in records:
        counts[row["split"]][row["level"]] += 1
        sources_per_split[row["split"]].add(row["source_id"])
    return {
        "total_samples": len(records),
        "total_sources": sum(len(v) for v in sources_per_split.values()),
        "sources_per_split": {sp: len(v) for sp, v in sources_per_split.items()},
        "counts_by_split_level": counts,
    }


def validate_common_ids(manifest: Path, common: Path) -> list[str]:
    """Validate common.csv IDs against the test split in manifest.csv."""
    if not isinstance(common, Path):
        raise ValueError("common must be a pathlib.Path")
    if not common.exists():
        raise FileNotFoundError(f"common.csv not found: {common}")

    records = validate_manifest(manifest, decode_splits=None)
    test_levels = {row["sample_id"]: row["level"] for row, _ in records if row["split"] == "test"}

    with common.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != list(HEADERS["common"]):
            raise ValueError(f"Invalid common.csv header: {reader.fieldnames}")
        rows = list(reader)

    ids = [row["sample_id"] for row in rows]
    if len(ids) != 15 or len(set(ids)) != 15:
        raise ValueError(f"common.csv must contain exactly 15 unique sample_id entries, got {len(ids)}")

    level_counts = {lvl: 0 for lvl in LEVELS}
    for sid in ids:
        if sid not in test_levels:
            raise ValueError(f"common.csv sample_id {sid!r} is not in manifest test split")
        level_counts[test_levels[sid]] += 1

    if any(count != 5 for count in level_counts.values()):
        raise ValueError(f"common.csv must have 5 samples per level, got {level_counts}")
    return ids


class CaptchaDataset(Dataset[tuple[Tensor, Tensor, str]]):
    """Lazy-loading PyTorch Dataset yielding (image_tensor, label_tensor, sample_id)."""

    def __init__(self, samples: Sequence[tuple[Path, Tensor, str]]) -> None:
        self._samples = list(samples)

    def __len__(self) -> int:
        return len(self._samples)

    def __getitem__(self, index: int) -> tuple[Tensor, Tensor, str]:
        image_path, target, sample_id = self._samples[index]
        with Image.open(image_path) as img:
            if img.format != "PNG" or img.size != IMAGE_SIZE:
                raise ValueError(f"Invalid PNG or image dimensions for {image_path}")
            tensor = image_to_tensor(img)
        return tensor, target.clone(), sample_id


def load_split(
    manifest: Path,
    split: str,
    *,
    expected_root: Path | None = None,
) -> Dataset[tuple[Tensor, Tensor, str]]:
    """Từ một split sạch trả tập các bộ ảnh, nhãn và sample_id.

    Raises ValueError or OSError on invalid split, schema violation, split leakage, or missing/corrupt PNGs.
    """
    if split not in SPLITS:
        raise ValueError(f"Unknown split {split!r}; expected one of {SPLITS}")

    records = validate_manifest(
        manifest,
        require_all_splits=False,
        require_ratio=False,
        verify_pixel_disjointness=False,
        decode_splits={split},
        expected_root=expected_root,
    )
    samples: list[tuple[Path, Tensor, str]] = []
    for row, resolved_path in records:
        if row["split"] == split:
            samples.append((resolved_path, encode_label(row["label"]), row["sample_id"]))

    if not samples:
        raise ValueError(f"Manifest contains no samples for split {split!r}")
    return CaptchaDataset(samples)
