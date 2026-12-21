"""Module: src/generator/dataset_builder.py
Assigned owner: Lũy
Responsibility: Lập danh mục ảnh
Input: build_dataset(config: Config, profile: str, root: Path) -> tuple[Path, Path]
Output: Hai đường dẫn manifest và common của smoke.
Development status: L02 smoke
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces and implemented L02.
"""

import csv
import hashlib
import json
import platform
from tempfile import TemporaryDirectory
from pathlib import Path
from random import Random
from time import perf_counter

import PIL
from PIL import features

from src.common.contracts import (
    ALPHABET, CONTRACT_VERSION, DEFAULT_SEED, HEADERS, LABEL_LENGTH, LEVELS, Config,
)
from .captcha_generator import _check, _font, generate
from .noise import apply_noise

ROOT = Path("data/captchas/smoke")
CONFIG_PATH = Path("config/captcha.json")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _csv(path: Path, schema: str, rows: list[dict[str, str]]) -> None:
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=HEADERS[schema], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _splits() -> dict[str, str]:
    sources = [f"S{i:05d}" for i in range(1, 51)]
    Random(DEFAULT_SEED).shuffle(sources)
    return dict(zip(sources, ["train"] * 40 + ["validation"] * 5 + ["test"] * 5, strict=True))


def _common(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    rng = Random(DEFAULT_SEED)
    selected = []
    for level in LEVELS:
        ids = sorted(row["sample_id"] for row in rows
                     if row["split"] == "test" and row["level"] == level)
        selected.extend({"sample_id": key} for key in rng.sample(ids, 5))
    return selected


def build_dataset(config: Config, profile: str, root: Path) -> tuple[Path, Path]:
    """Build only a fresh smoke tree relative to the current lab workspace."""
    if profile != "smoke" or not isinstance(root, Path):
        raise ValueError("Expected smoke profile and a Path")
    if root not in (ROOT, Path.cwd() / ROOT) or root.resolve() != Path.cwd().resolve() / ROOT:
        raise ValueError("Expected data/captchas/smoke without redirected parents")
    _check(config, config.get("seed") if isinstance(config, dict) else None)
    if config["seed"] != DEFAULT_SEED or config.get("split") != {
        "train": 0.8, "validation": 0.1, "test": 0.1,
    }:
        raise ValueError("Smoke requires seed 42 and source split 80/10/10")

    if root.exists():
        raise FileExistsError(root)
    root.parent.mkdir(parents=True, exist_ok=True)
    # Publish only after every file is closed. A failed write leaves no smoke root.
    with TemporaryDirectory(dir=root.parent, prefix=".l02-") as tmp:
        staging = Path(tmp) / "smoke"
        staging.mkdir()
        _write_smoke(config, staging)
        if root.exists():
            raise FileExistsError(root)
        staging.rename(root)
    return root / "manifest.csv", root / "common.csv"


def _write_smoke(config: Config, root: Path) -> None:
    font = _font()
    config_bytes = json.dumps(config, sort_keys=True, allow_nan=False).encode()
    splits = _splits()
    labels = set()
    rng = Random(DEFAULT_SEED)
    rows = []
    images = root / "images"
    images.mkdir()
    for i, source in enumerate(sorted(splits), start=1):
        while True:
            label = "".join(rng.choices(ALPHABET, k=LABEL_LENGTH))
            if label not in labels:
                labels.add(label)
                break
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
                "image_path": (ROOT / "images" / path.name).as_posix(),
                "label": label, "split": splits[source],
            })

    manifest, common = root / "manifest.csv", root / "common.csv"
    _csv(manifest, "manifest", rows)
    _csv(common, "common", _common(rows))
    files = [manifest, common, *sorted(images.glob("*.png"))]
    hashes = {p.relative_to(root).as_posix(): _sha(p.read_bytes()) for p in files}
    version = _sha(json.dumps(hashes, sort_keys=True).encode())
    metadata = {
        "contract_version": CONTRACT_VERSION, "profile": "smoke",
        "dataset_version": "smoke-" + version, "seed": DEFAULT_SEED,
        "python": platform.python_version(), "pillow": PIL.__version__,
        "freetype": features.version("freetype2"),
        "font": "Pillow embedded Aileron Regular 30 px",
        "font_sha256": _sha(font.font_bytes), "config_sha256": _sha(config_bytes),
        "generator_sha256": {
            p.name: _sha(p.read_bytes()) for p in sorted(Path(__file__).parent.glob("*.py"))
        },
        "command": "python -m src.generator.dataset_builder",
        "sha256": hashes,
    }
    with (root / "metadata.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(metadata, stream, sort_keys=True, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    settings = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    start = perf_counter()
    paths = build_dataset(settings, "smoke", ROOT)
    print(f"Smoke build: {perf_counter() - start:.6f} s", *paths)
