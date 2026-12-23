"""Module: tests/test_generator.py
Assigned owner: Lũy
Responsibility: Kiểm thử generator
Input: fixture nội bộ
Output: kết quả pytest
Development status: L02 smoke, L04A TC05
AI assistance: Codex generated INIT01 under Lũy's direction. Codex implemented L02 and L04A tests.
"""

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from random import Random

import pytest

from PIL import Image, ImageChops, ImageDraw, ImageFont

from src.generator.captcha_generator import generate
from src.generator.noise import apply_noise
from src.generator.dataset_builder import build_dataset

ROOT = Path("data/captchas/smoke")
CONFIG = Path(__file__).resolve().parents[1] / "config/captcha.json"


@pytest.fixture
def config():
    return json.loads(CONFIG.read_text(encoding="utf-8"))


@pytest.mark.parametrize("level,lines,dots", [
    pytest.param("Low", 1, 20, id="TC01"),
    pytest.param("Medium", 3, 80, id="TC02"),
    pytest.param("High", 5, 160, id="TC03"),
])
def test_noise(config, level, lines, dots, monkeypatch):
    base = generate("AW234", config, 42)
    original = base.tobytes()
    assert base.size == (160, 64) and len(set(original)) > 1
    assert generate("AW234", config, 42).tobytes() == original
    assert generate("WWWWW", config, 42).tobytes() != original
    calls = Counter()

    def observe(name):
        draw = getattr(ImageDraw.ImageDraw, name)

        def counted(self, xy, *args, **kwargs):
            for x, y in (xy if name == "line" else [xy]):
                assert 0 <= x < 160 and 0 <= y < 64
            calls[name] += 1
            return draw(self, xy, *args, **kwargs)
        return counted

    for name in ("line", "point"):
        monkeypatch.setattr(ImageDraw.ImageDraw, name, observe(name))
    result = apply_noise(base, level, config, 42)
    assert calls == {"line": lines, "point": dots}
    assert result.size == base.size and base.tobytes() == original
    assert result.tobytes() != original
    assert result.tobytes() == apply_noise(base, level, config, 42).tobytes()
    assert result.tobytes() != apply_noise(base, level, config, 43).tobytes()


@pytest.mark.parametrize("label", ["ABCD", "ABCDEF", "ABCD0", "abcde", None])
def test_tc04_label(config, label):
    with pytest.raises(ValueError):
        generate(label, config, 42)


def test_tc04_inputs(config):
    base = generate("23456", config, 42)
    with pytest.raises(ValueError):
        generate("23456", dict(config, length=0), 42)
    with pytest.raises(ValueError):
        generate("23456", config, True)
    with pytest.raises(ValueError):
        apply_noise(base, "low", config, 42)
    with pytest.raises(ValueError):
        apply_noise(base.crop((0, 0, 40, 40)), "Low", config, 42)
    config["noise"]["Medium"] = config["noise"]["Low"]
    with pytest.raises(ValueError):
        apply_noise(base, "Low", config, 42)


def test_smoke_guard(config, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for profile, path in [("full", ROOT), ("fallback", ROOT),
                          ("smoke", Path("../smoke")), ("smoke", Path("wrong"))]:
        with pytest.raises(ValueError):
            build_dataset(config, profile, path)
    with pytest.raises(ValueError):
        build_dataset(dict(config, seed=0), "smoke", ROOT)
    assert not ROOT.exists()
    ROOT.mkdir(parents=True)
    marker = ROOT / "manifest.csv"
    marker.write_bytes(b"keep")
    with pytest.raises(FileExistsError):
        build_dataset(config, "smoke", ROOT)
    assert marker.read_bytes() == b"keep"


def read_csv(path, header):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == header.split(",")
        return list(reader)


def test_tc05_smoke(config, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    manifest, common = build_dataset(config, "smoke", ROOT)
    assert (manifest, common) == (ROOT / "manifest.csv", ROOT / "common.csv")
    rows = read_csv(manifest, "sample_id,source_id,level,image_path,label,split")
    ids = [r["sample_id"] for r in read_csv(common, "sample_id")]
    assert len(rows) == len({r["sample_id"] for r in rows}) == 150
    assert len(list((ROOT / "images").glob("*.png"))) == 150
    assert len({r["label"] for r in rows}) == 50
    assert Counter(r["split"] for r in rows) == {"train": 120, "validation": 15, "test": 15}
    sources = [f"S{i:05}" for i in range(1, 51)]
    Random(42).shuffle(sources)
    pixels = set()
    for i, source in enumerate(sources):
        group = [r for r in rows if r["source_id"] == source]
        assert {r["level"] for r in group} == {"Low", "Medium", "High"}
        assert len({r["label"] for r in group}) == 1
        for row in group:
            assert row["split"] == ("train" if i < 40 else "validation" if i < 45 else "test")
            assert len(row["label"]) == 5 and set(row["label"]) <= set(config["alphabet"])
            assert row["sample_id"] == source + "_" + row["level"]
            path = ROOT / "images" / (row["sample_id"] + ".png")
            assert row["image_path"] == path.as_posix()
            with Image.open(path) as image:
                assert image.format == "PNG" and image.size == (160, 64)
                pixels.add(hashlib.sha256(image.tobytes()).digest())
    assert len(pixels) == 150
    rng = Random(42)
    expected = []
    for level in ("Low", "Medium", "High"):
        expected.extend(rng.sample(sorted(s + "_" + level for s in sources[45:]), 5))
    assert ids == expected
    meta = json.loads((ROOT / "metadata.json").read_text(encoding="utf-8"))
    assert meta["profile"] == "smoke" and meta["contract_version"] == "1.0.0"
    digest = hashlib.sha256(json.dumps(meta["sha256"], sort_keys=True).encode()).hexdigest()
    assert meta["dataset_version"] == "smoke-" + digest
    assert digest == "07ef1688697a5e4fa9529d27fc73491e8ac1eaef38a6f0cd1e6e1f4cd0cd76d2"
    assert len(meta["sha256"]) == 152
    for name, digest in meta["sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest


@pytest.mark.parametrize("field", ["width", "height", "length"])
def test_tc04_reject_float_dimensions(config, field):
    config[field] = float(config[field])
    with pytest.raises(ValueError):
        generate("WWWWW", config, 42)


def test_tc04_boundaries(config):
    for label in ("WWWWW", "JJJJJ", "23456", "A2Z99"):
        image = generate(label, config, 0)
        canvas = Image.new("RGB", (320, 128), "white")
        font = ImageFont.load_default(size=30)
        draw = ImageDraw.Draw(canvas)
        a, b, c, d = draw.textbbox((0, 0), label, font=font)
        draw.text(((320-a-c)//2, (128-b-d)//2), label, font=font, fill="black")
        x, y, right, bottom = ImageChops.invert(canvas).getbbox()
        assert 80 <= x < right <= 240 and 32 <= y < bottom <= 96
        assert canvas.crop((80, 32, 240, 96)).tobytes() == image.tobytes()
    with pytest.raises(ValueError):
        generate("23456", config, -1)


def test_smoke_interrupted_write(config, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    save = Image.Image.save
    calls = 0

    def fail_second(image, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise OSError("simulated write failure")
        return save(image, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Image.Image, "save", fail_second)
        with pytest.raises(OSError, match="simulated write failure"):
            build_dataset(config, "smoke", ROOT)
    assert not ROOT.exists()
    assert not list(ROOT.parent.iterdir())
    manifest, common = build_dataset(config, "smoke", ROOT)
    assert manifest.is_file() and common.is_file()


def test_smoke_reproducible(config, tmp_path, monkeypatch):
    snapshots = []
    for name in ("first", "second"):
        folder = tmp_path / name
        folder.mkdir()
        monkeypatch.chdir(folder)
        build_dataset(config, "smoke", folder / ROOT)
        snapshots.append({p.relative_to(ROOT): p.read_bytes()
                          for p in ROOT.rglob("*") if p.is_file()})
    assert len(snapshots[0]) == 153
    assert snapshots[0] == snapshots[1]


def test_tc05(config, tmp_path, monkeypatch):
    """Verify actual smoke rows and synthetic machine keys without running recognizers."""
    from src.common.contracts import validate_table
    from src.common.utils import resolve_image, dataset_identity

    monkeypatch.chdir(tmp_path)
    Path("config").mkdir()
    Path("config/captcha.json").write_bytes(CONFIG.read_bytes())
    manifest, common = build_dataset(config, "smoke", ROOT)
    assert dataset_identity("smoke")["profile"] == "smoke"
    with manifest.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    with common.open(encoding="utf-8", newline="") as stream:
        selection = list(csv.DictReader(stream))
    validate_table(selection, "common", rows)
    for row in rows:
        assert resolve_image(row["image_path"]).is_file()
    sample = next(r for r in rows if r["split"] == "test")
    fixture = dict(run_id="fixture", method="OCR", sample_id=sample["sample_id"],
                   level=sample["level"], prediction="", status="blank", correct="0", duration_ms="0")
    validate_table([fixture, dict(fixture, method="CNN"), dict(fixture, run_id="other")],
                   "machine", rows)
    with pytest.raises(ValueError, match="duplicate"):
        validate_table([fixture, fixture.copy()], "machine", rows)
