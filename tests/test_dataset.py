"""Module: tests/test_dataset.py
Assigned owner: Lũy
Responsibility: L03 dataset validation and publication regression
Input: local temporary workspaces
Output: pytest results
Development status: L03
AI assistance: Codex implemented L03 under Lũy's direction.
"""

import csv
import hashlib
import json
from datetime import datetime
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path
from random import Random

import pytest
from PIL import Image

from src.generator import dataset_builder as builder

FULL = Path("data/captchas")
SMOKE = FULL / "smoke"
CONFIG = Path(__file__).resolve().parents[1] / "config/captcha.json"


@pytest.fixture
def config(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return json.loads(CONFIG.read_text(encoding="utf-8"))


def records(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.reader(stream))


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        csv.writer(stream, lineterminator="\n").writerows(rows)


def test_full_plan(config):
    splits = builder._splits("full")
    ids = [f"S{i:05d}" for i in range(1, 5001)]
    Random(42).shuffle(ids)
    assert splits == dict(zip(ids, ["train"]*4000 + ["validation"]*500 + ["test"]*500))
    assert len(set(builder._labels(5000))) == 5000
    for profile in ("fallback", "other"):
        with pytest.raises(ValueError):
            builder.build_dataset(config, profile, FULL)
    with pytest.raises(ValueError):
        builder.build_dataset(config, "full", Path("../captchas"))
    assert not FULL.exists()


@pytest.mark.parametrize("name", ["manifest.csv", "common.csv", "images", "metadata.json", ".full.lock"])
def test_full_refuses_existing(config, name):
    FULL.mkdir(parents=True)
    marker = FULL / name
    marker.write_text("original")
    with pytest.raises(FileExistsError):
        builder.build_dataset(config, "full", FULL)
    assert marker.read_text() == "original"


def test_lock_excludes_second_writer(config):
    FULL.mkdir(parents=True)
    with builder._lock("full"):
        with pytest.raises(FileExistsError):
            builder.build_dataset(config, "full", FULL)
        with pytest.raises(ValueError, match="lock"):
            builder.verify_dataset(config, "full")
    assert not (FULL / ".full.lock").exists()


@pytest.mark.parametrize("fail_at", ["manifest.csv", "common.csv", "metadata.json"])
def test_publish_failure_preserves_other_profiles(config, monkeypatch, fail_at):
    for name in ("smoke", "fallback"):
        (FULL / name).mkdir(parents=True)
        (FULL / name / "keep").write_bytes(b"original")
    (FULL / ".gitkeep").touch()
    staged = Path("staged")
    staged.mkdir()
    (staged / "images").mkdir()
    for name in ("manifest.csv", "common.csv", "metadata.json"):
        (staged / name).touch()
    rename = Path.rename

    def interrupt(path, target):
        if path.parent == staged and path.name == fail_at:
            raise OSError("publish interrupted")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", interrupt)
    with pytest.raises(OSError, match="publish interrupted"):
        builder._publish_full(staged, FULL)
    assert {p.name for p in FULL.iterdir()} == {"smoke", "fallback", ".gitkeep"}
    for name in ("smoke", "fallback"):
        assert (FULL / name / "keep").read_bytes() == b"original"


@pytest.mark.parametrize("name", ["manifest.csv", "common.csv", "metadata.json"])
def test_failed_csv_or_metadata(config, monkeypatch, name):
    original = Path.open

    def interrupt(path, mode="r", *args, **kwargs):
        if path.name == name and mode == "x":
            raise OSError("write interrupted")
        return original(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", interrupt)
    with pytest.raises(OSError, match="write interrupted"):
        builder.build_dataset(config, "smoke", SMOKE)
    assert not list(FULL.iterdir())


def test_corruptions(config):
    manifest, common = builder.build_dataset(config, "smoke", SMOKE)
    rows = records(manifest)
    original = manifest.read_bytes()
    cases = [(0, 0, "id", "header"), (1, 0, rows[2][0], "sample"),
             (1, 4, "ABC", "label"), (1, 4, "AAAA0", "label"),
             (1, 3, "../outside.png", "path"), (1, 5, "invalid", "split"),
             (1, 5, "train" if rows[1][5] != "train" else "test", "split"),
             (1, 4, rows[4][4], "label"), (1, 1, "S99999", "source")]
    for i, j, value, error in cases:
        damaged = [row.copy() for row in rows]
        damaged[i][j] = value
        write(manifest, damaged)
        with pytest.raises(ValueError, match=error):
            builder.verify_dataset(config, "smoke")
    write(manifest, [row[:-1] for row in rows])
    with pytest.raises(ValueError, match="header"):
        builder.verify_dataset(config, "smoke")
    manifest.write_bytes(original)
    original = common.read_bytes()
    for bad in ("unknown", next(r[0] for r in rows if r[-1] == "train")):
        entries = records(common)
        entries[1] = [bad]
        write(common, entries)
        with pytest.raises(ValueError, match="common"):
            builder.verify_dataset(config, "smoke")
    common.write_bytes(original)
    image = Path(rows[1][3])
    png = image.read_bytes()
    image.rename(image.with_suffix(".bak"))
    with pytest.raises(ValueError, match="images"):
        builder.verify_dataset(config, "smoke")
    image.with_suffix(".bak").rename(image)
    extra = image.with_name("extra.png")
    extra.write_bytes(png)
    with pytest.raises(ValueError, match="images"):
        builder.verify_dataset(config, "smoke")
    extra.rename(Path("extra.png"))
    image.write_bytes(b"bad png")
    with pytest.raises(ValueError, match="PNG"):
        builder.verify_dataset(config, "smoke")
    Image.new("L", (160, 64)).save(image)
    with pytest.raises(ValueError, match="PNG"):
        builder.verify_dataset(config, "smoke")
    other = next(r for r in rows[2:] if r[-1] != rows[1][-1])
    image.write_bytes(Path(other[3]).read_bytes())
    with pytest.raises(ValueError, match="pixel"):
        builder.verify_dataset(config, "smoke")
    image.write_bytes(png)
    path = SMOKE / "metadata.json"
    original = json.loads(path.read_bytes())
    for field in ("profile", "dataset_version", "sha256", "font_sha256", "generator_sha256"):
        path.write_text(json.dumps(dict(original, **{field: "wrong"})))
        with pytest.raises(ValueError, match="metadata"):
            builder.verify_dataset(config, "smoke")


@pytest.mark.skipif(os.environ.get("DT23_FULL_TEST") != "1", reason="Set DT23_FULL_TEST=1")
def test_full_roundtrip(config):
    """Slow integration. Run explicitly with DT23_FULL_TEST=1."""
    builder.build_dataset(config, "smoke", SMOKE)
    before = {p: p.read_bytes() for p in SMOKE.rglob("*") if p.is_file()}
    manifest, common = builder.build_dataset(config, "full", FULL)
    rows = records(manifest)[1:]
    smoke = records(SMOKE / "manifest.csv")[1:]
    assert {r[4] for r in smoke}.isdisjoint(r[4] for r in rows)

    def pixel(row):
        with Image.open(row[3]) as image:
            return hashlib.sha256(image.tobytes()).digest()

    assert {pixel(r) for r in smoke}.isdisjoint(pixel(r) for r in rows)
    assert len(rows) == len({r[0] for r in rows}) == 15000
    assert len({r[4] for r in rows}) == len({r[1] for r in rows}) == 5000
    assert Counter(r[5] for r in rows) == {"train": 12000, "validation": 1500, "test": 1500}
    rng = Random(42)
    expected = []
    for level in ("Low", "Medium", "High"):
        pool = sorted(r[0] for r in rows if r[2] == level and r[5] == "test")
        assert len(pool) == 500
        expected.extend(rng.sample(pool, 5))
    assert [r[0] for r in records(common)[1:]] == expected
    assert builder.verify_dataset(config, "full")["generation_policy_version"] == "PA1-v1"
    with pytest.raises(FileExistsError):
        builder.build_dataset(config, "full", FULL)
    assert before == {p: p.read_bytes() for p in SMOKE.rglob("*") if p.is_file()}


def test_lock_between_processes(config):
    """The parent owns the lock and a separate Python process tries to acquire it."""
    FULL.mkdir(parents=True)
    child = """
from src.generator import dataset_builder as builder
try:
    with builder._lock('full'):
        raise AssertionError('second owner')
except FileExistsError:
    print('blocked')
"""
    env = dict(os.environ, PYTHONPATH=str(CONFIG.parents[1]))
    with builder._lock("full"):
        result = subprocess.run([sys.executable, "-c", child], env=env,
                                check=True, capture_output=True, text=True, timeout=30)
        assert result.stdout.strip() == "blocked"
        assert (FULL / ".full.lock").is_file()
    assert not (FULL / ".full.lock").exists()


def test_interrupted_publisher(config):
    """Terminate only the test child, leaving a lock and a partial tree in tmp_path."""
    FULL.mkdir(parents=True)
    child = """
import os
from src.generator import dataset_builder as builder
with builder._lock('full'):
    (builder.FULL / 'images').mkdir()
    os._exit(23)
"""
    env = dict(os.environ, PYTHONPATH=str(CONFIG.parents[1]))
    result = subprocess.run([sys.executable, "-c", child], env=env, timeout=30)
    assert result.returncode == 23
    with pytest.raises(ValueError, match="lock"):
        builder.verify_dataset(config, "full")
    with pytest.raises(FileExistsError):
        builder.build_dataset(config, "full", FULL)
    assert (FULL / ".full.lock").is_file() and (FULL / "images").is_dir()


def test_rehashed_wrong_split(config):
    """Even consistent local file hashes must not override the split rule."""
    manifest, _ = builder.build_dataset(config, "smoke", SMOKE)
    rows = records(manifest)
    rows[1][-1] = "train" if rows[1][-1] != "train" else "test"
    write(manifest, rows)
    meta_path = SMOKE / "metadata.json"
    hashes = json.loads(meta_path.read_bytes())["sha256"]
    hashes["manifest.csv"] = builder._sha(manifest.read_bytes())
    meta_path.write_text(json.dumps(builder._metadata(config, "smoke", hashes)), encoding="utf-8")
    with pytest.raises(ValueError, match="split"):
        builder.verify_dataset(config, "smoke")


def test_pa1_without_smoke(config):
    rng = Random(42)
    sequence = {}
    while len(sequence) < 5050:
        sequence["".join(rng.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=5))] = None
    assert not SMOKE.exists()
    assert list(builder._labels(50)) == list(sequence)[:50]
    for _ in range(2):
        assert list(builder._profile_labels("full")) == list(sequence)[50:]


def test_rehashed_swap(config):
    manifest, _ = builder.build_dataset(config, "smoke", SMOKE)
    rows = records(manifest)
    a, b = Path(rows[1][3]), Path(rows[4][3])
    first, second = a.read_bytes(), b.read_bytes()
    a.write_bytes(second)
    b.write_bytes(first)
    meta = SMOKE / "metadata.json"
    hashes = json.loads(meta.read_bytes())["sha256"]
    for path in (a, b):
        hashes[path.relative_to(SMOKE).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    meta.write_text(json.dumps(builder._metadata(config, "smoke", hashes)))
    with pytest.raises(ValueError, match="pixel"):
        builder.verify_dataset(config, "smoke")


def test_double_failure(config, monkeypatch):
    FULL.mkdir(parents=True)
    staged = Path("staged")
    staged.mkdir()
    for name in builder.PARTS:
        (staged / name).touch()
    rename = Path.rename

    def fail(path, target):
        if path in (staged / "common.csv", FULL / "manifest.csv"):
            raise OSError("interrupted")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", fail)
    with pytest.raises(OSError, match="interrupted"):
        with builder._lock("full"):
            builder._publish_full(staged, FULL)
    lock = json.loads((FULL / ".full.lock").read_bytes())
    assert lock["pid"] == os.getpid() and lock["profile"] == "full"
    assert datetime.fromisoformat(lock["started_at"]).tzinfo
    assert (FULL / ".full.recovery").exists()
    with pytest.raises(ValueError, match="lock|recovery"):
        builder.verify_dataset(config, "full")
    with pytest.raises(FileExistsError):
        builder.build_dataset(config, "full", FULL)
