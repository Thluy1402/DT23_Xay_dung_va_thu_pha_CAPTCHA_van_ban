"""Module: src/generator/dataset_builder.py
Assigned owner: Lũy
Responsibility: Lập danh mục ảnh
Input: build_dataset(config: Config, profile: str, root: Path) -> tuple[Path, Path]
Output: Hai đường dẫn manifest và common của smoke hoặc full.
Development status: L03 smoke and full
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces and implemented L02 and L03.
"""

import argparse
import os
from datetime import datetime, timezone
import csv
import io
from contextlib import contextmanager
import hashlib
import json
import platform
from tempfile import TemporaryDirectory
from pathlib import Path
from random import Random
from time import perf_counter

import PIL
from PIL import Image, features

from src.common.contracts import (
    ALPHABET, CONTRACT_VERSION, DEFAULT_SEED, HEADERS, IMAGE_SIZE, LABEL_LENGTH, LEVELS, Config,
)
from .captcha_generator import _check, _font, generate
from .noise import apply_noise

FULL = Path("data/captchas")
ROOT = FULL / "smoke"
PROFILES = {"smoke": (ROOT, 50), "full": (FULL, 5000)}
PARTS = ("images", "manifest.csv", "common.csv", "metadata.json")
RATIOS = {"train": 0.8, "validation": 0.1, "test": 0.1}
# Independent release references for the locked L02 rendering environment.
REFERENCE = {
    "smoke": "smoke-07ef1688697a5e4fa9529d27fc73491e8ac1eaef38a6f0cd1e6e1f4cd0cd76d2",
    "full": "full-bf488be714c2bb22696d85802644af1c1688f2d41bff5dca41fd498efbc5f24a",
}
CONFIG_PATH = Path("config/captcha.json")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _csv(path: Path, schema: str, rows: list[dict[str, str]]) -> None:
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=HEADERS[schema], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _splits(profile: str) -> dict[str, str]:
    count = PROFILES[profile][1]
    sources = [f"S{i:05d}" for i in range(1, count + 1)]
    Random(DEFAULT_SEED).shuffle(sources)
    groups = [name for name, ratio in RATIOS.items() for _ in range(round(count * ratio))]
    return dict(zip(sources, groups, strict=True))


def _labels(count: int):
    rng = Random(DEFAULT_SEED)
    seen = set()
    while len(seen) < count:
        label = "".join(rng.choices(ALPHABET, k=LABEL_LENGTH))
        if label not in seen:
            seen.add(label)
            yield label


def _profile_labels(profile: str):
    # PA1 reserves the first 50 distinct draws, exactly the L02 smoke stream.
    skip = PROFILES["smoke"][1] if profile == "full" else 0
    stream = _labels(PROFILES[profile][1] + skip)
    for _ in range(skip):
        next(stream)
    yield from stream


def _common(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    rng = Random(DEFAULT_SEED)
    selected = []
    for level in LEVELS:
        ids = sorted(row["sample_id"] for row in rows
                     if row["split"] == "test" and row["level"] == level)
        selected.extend({"sample_id": key} for key in rng.sample(ids, 5))
    return selected


def _inputs(config: Config, profile: str, root: Path) -> None:
    if not isinstance(profile, str) or profile not in PROFILES or not isinstance(root, Path):
        raise ValueError("Expected smoke or full and a Path")
    expected = PROFILES[profile][0]
    if root not in (expected, Path.cwd() / expected) or root.resolve() != Path.cwd().resolve() / expected:
        raise ValueError("Invalid or redirected profile path")
    _check(config, config.get("seed") if isinstance(config, dict) else None)
    if config["seed"] != DEFAULT_SEED or config.get("split") != RATIOS:
        raise ValueError("Expected seed 42 and source split 80/10/10")
    if profile == "full" and config.get("per_level") != PROFILES["full"][1]:
        raise ValueError("Invalid full source count")


def _marker(profile: str) -> Path:
    return FULL / f".{profile}.lock"


class _RollbackError(OSError):
    """Keep the exclusive lock until manual recovery."""


def _recovery(profile: str) -> Path:
    return FULL / f".{profile}.recovery"


@contextmanager
def _lock(profile: str):
    marker = _marker(profile)
    if os.path.lexists(_recovery(profile)):
        raise FileExistsError("Manual recovery required")
    with marker.open("x", encoding="ascii") as stream:
        json.dump({"pid": os.getpid(), "profile": profile,
                   "started_at": datetime.now(timezone.utc).isoformat()}, stream)
    retain = False
    try:
        yield
    except _RollbackError:
        retain = True
        with _recovery(profile).open("x", encoding="ascii") as stream:
            stream.write("Rollback interrupted. Preserve files and lock for manual recovery.")
        raise
    finally:
        if not retain:
            marker.unlink()


def _require_empty(profile: str, root: Path) -> None:
    targets = [root] if profile == "smoke" else [root / name for name in PARTS]
    for path in targets:
        if path.exists() or path.is_symlink():
            raise FileExistsError(path)


def _publish_full(staged: Path, root: Path) -> None:
    """Move only owned components. Metadata is the final completion marker."""
    moved = []
    try:
        for name in PARTS:
            target = root / name
            if target.exists() or target.is_symlink():
                raise FileExistsError(target)
            (staged / name).rename(target)
            moved.append(name)
    except BaseException:
        try:
            for name in reversed(moved):
                (root / name).rename(staged / name)
        except BaseException as exc:
            raise _RollbackError("Rollback interrupted") from exc
        raise


def build_dataset(config: Config, profile: str, root: Path) -> tuple[Path, Path]:
    """Build a new profile with exclusive writer access and pre-publication checks."""
    _inputs(config, profile, root)
    _require_empty(profile, root)
    FULL.mkdir(parents=True, exist_ok=True)
    with _lock(profile), TemporaryDirectory(dir=FULL, prefix=f".{profile}-") as tmp:
        _require_empty(profile, root)
        staged = Path(tmp) / "dataset"
        staged.mkdir()
        _write(config, profile, staged)
        _verify(config, profile, staged)
        _require_empty(profile, root)
        if profile == "smoke":
            staged.rename(root)
        else:
            _publish_full(staged, root)
    return root / "manifest.csv", root / "common.csv"


def _write(config: Config, profile: str, root: Path) -> None:
    splits = _splits(profile)
    rows = []
    images = root / "images"
    images.mkdir()
    sources = zip(sorted(splits), _profile_labels(profile), strict=True)
    for i, (source, label) in enumerate(sources, start=1):
        seed = DEFAULT_SEED + 4 * i
        base = generate(label, config, seed)
        for offset, level in enumerate(LEVELS, start=1):
            sample = f"{source}_{level}"
            path = images / f"{sample}.png"
            image = apply_noise(base, level, config, seed + offset)
            with path.open("xb") as stream:
                image.save(stream, format="PNG")
            rows.append({
                "sample_id": sample, "source_id": source, "level": level,
                "image_path": (PROFILES[profile][0] / "images" / path.name).as_posix(),
                "label": label, "split": splits[source],
            })

    manifest, common = root / "manifest.csv", root / "common.csv"
    _csv(manifest, "manifest", rows)
    _csv(common, "common", _common(rows))
    files = [manifest, common, *sorted(images.glob("*.png"))]
    hashes = {p.relative_to(root).as_posix(): _sha(p.read_bytes()) for p in files}
    metadata = _metadata(config, profile, hashes)
    with (root / "metadata.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(metadata, stream, sort_keys=True, indent=2)
        stream.write("\n")


def _metadata(config: Config, profile: str, hashes: dict[str, str]) -> dict:
    font = _font()
    config_bytes = json.dumps(config, sort_keys=True, allow_nan=False).encode()
    command = "python -m src.generator.dataset_builder"
    version = _sha(json.dumps(hashes, sort_keys=True).encode())
    return {
        **({"generation_policy_version": "PA1-v1"} if profile == "full" else {}),
        "contract_version": CONTRACT_VERSION, "profile": profile,
        "dataset_version": profile + "-" + version, "seed": DEFAULT_SEED,
        "python": platform.python_version(), "pillow": PIL.__version__,
        "freetype": features.version("freetype2"),
        "font": "Pillow embedded Aileron Regular 30 px",
        "font_sha256": _sha(font.font_bytes), "config_sha256": _sha(config_bytes),
        "generator_sha256": {
            p.name: _sha(p.read_bytes()) for p in sorted(Path(__file__).parent.glob("*.py"))
        },
        "command": command if profile == "smoke" else command + " --profile full",
        "sha256": hashes,
    }


def _read_table(root: Path, schema: str) -> list[dict[str, str]]:
    path = root / (schema + ".csv")
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != list(HEADERS[schema]):
            raise ValueError(f"Invalid {schema} header")
        rows = list(reader)
    if any(None in row or not all(row.values()) for row in rows):
        raise ValueError(f"Invalid {schema} fields")
    return rows


def _check_rows(profile: str, rows: list[dict[str, str]]) -> set[str]:
    splits = _splits(profile)
    labels = dict(zip(sorted(splits), _profile_labels(profile), strict=True))
    if len(rows) != len(splits) * len(LEVELS):
        raise ValueError("Invalid sample count")
    names = set()
    for row in rows:
        source, level = row["source_id"], row["level"]
        if source not in splits or level not in LEVELS:
            raise ValueError("Invalid source or level")
        sample = source + "_" + level
        name = sample + ".png"
        if row["sample_id"] != sample or name in names:
            raise ValueError("Invalid or duplicate sample")
        names.add(name)
        if labels[source] != row["label"]:
            raise ValueError("Incorrect label for source")
        if splits[source] != row["split"]:
            raise ValueError("Incorrect split for source")
        if row["image_path"] != (PROFILES[profile][0] / "images" / name).as_posix():
            raise ValueError("Invalid image path")
    return names


def _verify(config: Config, profile: str, root: Path) -> dict:
    """Read one PNG at a time. CSV paths are checked, never used for file access."""
    for name in PARTS:
        path = root / name
        if path.resolve() != root.resolve() / name:
            raise ValueError("Redirected dataset path")
    rows = _read_table(root, "manifest")
    names = _check_rows(profile, rows)
    if _read_table(root, "common") != _common(rows):
        raise ValueError("Invalid common set or order")
    images = root / "images"
    if not images.is_dir() or {p.name for p in images.iterdir()} != names:
        raise ValueError("Missing or extra images")
    hashes = {key: _sha((root / key).read_bytes()) for key in ("manifest.csv", "common.csv")}
    pixels = set()
    previous = None
    for row in rows:
        name = row["sample_id"] + ".png"
        seed = 42 + 4 * int(row["source_id"][1:])
        if row["source_id"] != previous:
            base = generate(row["label"], config, seed)
        previous = row["source_id"]
        offset = {"Low": 1, "Medium": 2, "High": 3}[row["level"]]
        expected_image = apply_noise(base, row["level"], config, seed + offset)
        path = images / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("Invalid image path")
        data = path.read_bytes()
        try:
            with Image.open(io.BytesIO(data)) as image:
                if image.format != "PNG" or image.size != IMAGE_SIZE or image.mode != "RGB":
                    raise ValueError(f"Invalid PNG format: {name}")
                image.verify()
            with Image.open(io.BytesIO(data)) as image:
                digest = _sha(image.tobytes())
        except (OSError, SyntaxError) as exc:
            raise ValueError(f"Invalid PNG: {name}") from exc
        if digest in pixels:
            raise ValueError(f"Duplicate pixel content: {name}")
        if digest != _sha(expected_image.tobytes()):
            raise ValueError(f"Unexpected pixel content: {name}")
        pixels.add(digest)
        hashes["images/" + name] = _sha(data)
    metadata = json.loads((root / "metadata.json").read_bytes())
    expected = _metadata(config, profile, hashes)
    # Preserve provenance of the exact historical L02 smoke release.
    if profile == "smoke" and _sha((root / "metadata.json").read_bytes()) == (
        "35ec81500ad39e81b53c089c02b46d3ca707e201735f8fedccd7a5bc02703eed"
    ):
        expected["generator_sha256"] = metadata["generator_sha256"]
    if metadata != expected:
        raise ValueError("Invalid metadata, provenance or checksums")
    if expected["dataset_version"] != REFERENCE[profile]:
        raise ValueError("Reference mismatch. Check configuration, rendering and PNG versions.")
    return metadata


def verify_dataset(config: Config, profile: str) -> dict:
    """Verify a completed dataset in its canonical location."""
    if profile not in PROFILES:
        raise ValueError("Invalid profile")
    root = PROFILES[profile][0]
    _inputs(config, profile, root)
    if os.path.lexists(_recovery(profile)):
        raise ValueError("Manual recovery required")
    if os.path.lexists(_marker(profile)):
        raise ValueError("Active or interrupted dataset lock")
    return _verify(config, profile, root)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Local DT23 dataset")
    parser.add_argument("--profile", choices=PROFILES, default="smoke")
    parser.add_argument("--verify", action="store_true", help="Read-only validation")
    args = parser.parse_args()
    settings = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    start = perf_counter()
    if args.verify:
        version = verify_dataset(settings, args.profile)["dataset_version"]
        print(f"Verified {version} in {perf_counter() - start:.6f} s")
    else:
        paths = build_dataset(settings, args.profile, PROFILES[args.profile][0])
        print(f"{args.profile} build including validation: {perf_counter() - start:.6f} s", *paths)
