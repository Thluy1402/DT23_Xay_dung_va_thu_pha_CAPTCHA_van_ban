"""Module: tests/test_cnn.py
Assigned owner: Trâm
Responsibility: Kiểm thử cnn
Input: fixture nội bộ (isolated smoke datasets in tmp_path)
Output: kết quả pytest cho TC09, TC10, TC11 và luồng train/evaluate
Development status: A04_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction; Trâm and Antigravity implemented TC09-TC11 tests.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest
import torch
from PIL import Image
from torch.utils.data import DataLoader

import src.cnn.train as cnn_train_module
import src.cnn.evaluator as cnn_eval_module
from src.cnn import (
    CaptchaCNN,
    build_model,
    decode_indices,
    encode_label,
    evaluate,
    load_split,
    validate_common_ids,
    verify_split_integrity,
)
from src.cnn.train import train
from src.common.contracts import ALPHABET, HEADERS, read_machine
from src.common.utils import dataset_identity
from src.generator.dataset_builder import build_dataset

REPO_ROOT = Path(__file__).resolve().parents[1]
CAPTCHA_CONFIG_PATH = REPO_ROOT / "config" / "captcha.json"
CNN_CONFIG_PATH = REPO_ROOT / "config" / "cnn.json"
SMOKE_REL = Path("data/captchas/smoke")


@pytest.fixture(scope="module")
def captcha_config() -> dict[str, object]:
    return json.loads(CAPTCHA_CONFIG_PATH.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def _smoke_template(tmp_path_factory: pytest.TempPathFactory, captcha_config: dict[str, object]) -> Path:
    base_dir = tmp_path_factory.mktemp("cnn_smoke_base")
    prev_cwd = Path.cwd()
    for attempt in range(3):
        attempt_dir = base_dir / f"attempt_{attempt}"
        attempt_dir.mkdir(parents=True, exist_ok=True)
        try:
            os.chdir(attempt_dir)
            build_dataset(captcha_config, "smoke", SMOKE_REL)
            return attempt_dir
        except PermissionError:
            if attempt == 2:
                raise
            time.sleep(0.25)
        finally:
            os.chdir(prev_cwd)
    return base_dir


@pytest.fixture
def cnn_config() -> dict[str, object]:
    return json.loads(CNN_CONFIG_PATH.read_text(encoding="utf-8"))


@pytest.fixture
def smoke_lab(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, _smoke_template: Path) -> tuple[Path, Path]:
    shutil.copytree(_smoke_template / "data", tmp_path / "data")
    monkeypatch.chdir(tmp_path)
    return tmp_path / SMOKE_REL / "manifest.csv", tmp_path / SMOKE_REL / "common.csv"


def _rewrite_csv(path: Path, fieldnames: list[str] | tuple[str, ...], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        return list(reader.fieldnames or []), list(reader)


# ---------------------------------------------------------------------------
# TC09 · Kích thước CNN (Unit)
# ---------------------------------------------------------------------------


def test_tc09(smoke_lab: tuple[Path, Path]) -> None:
    """TC09: load_split trả tensor (1,64,160) float32 [0,1], nhãn (5,) int64 0..31, lô N×1×64×160 kể cả lô cuối."""
    manifest, _ = smoke_lab

    train_ds = load_split(manifest, "train")
    val_ds = load_split(manifest, "validation")
    test_ds = load_split(manifest, "test")

    assert len(train_ds) == 120
    assert len(val_ds) == 15
    assert len(test_ds) == 15

    img0, tgt0, sid0 = train_ds[0]
    assert img0.dtype == torch.float32
    assert img0.shape == (1, 64, 160)
    assert 0.0 <= float(img0.min()) and float(img0.max()) <= 1.0
    assert tgt0.dtype == torch.int64
    assert tgt0.shape == (5,)
    assert int(tgt0.min()) >= 0 and int(tgt0.max()) < len(ALPHABET)
    assert isinstance(sid0, str) and sid0.startswith("S")

    # Standard batch_size=16, num_workers=0 yields batches of 16 and final batch of 8 (keeps N axis)
    loader = DataLoader(train_ds, batch_size=16, shuffle=False, num_workers=0, drop_last=False)
    batches = list(loader)
    assert [b[0].shape[0] for b in batches] == [16, 16, 16, 16, 16, 16, 16, 8]
    for imgs, tgts, sids in batches:
        assert imgs.shape == (len(sids), 1, 64, 160)
        assert tgts.shape == (len(sids), 5)

    # Last batch with N=1 keeps leading N axis (e.g., batch_size=14 on 15 val samples -> [14, 1])
    val_loader = DataLoader(val_ds, batch_size=14, shuffle=False, num_workers=0, drop_last=False)
    val_batches = list(val_loader)
    assert [b[0].shape for b in val_batches] == [(14, 1, 64, 160), (1, 1, 64, 160)]
    assert [b[1].shape for b in val_batches] == [(14, 5), (1, 5)]


def test_tc09_alphabet_encoding_and_validation() -> None:
    """Kiểm mã hóa/giải mã đầy đủ 32 ký tự 0–31, nhãn toàn số và từ chối ký tự ngoài alphabet."""
    assert len(ALPHABET) == 32
    for i in range(0, 32, 5):
        chunk = (ALPHABET + ALPHABET[:5])[i : i + 5]
        encoded = encode_label(chunk)
        assert encoded.dtype == torch.int64 and encoded.shape == (5,)
        assert decode_indices(encoded) == chunk

    numeric_encoded = encode_label("23456")
    assert decode_indices(numeric_encoded) == "23456"

    for bad_label in ("ABCD", "ABCDEF", "ABCD0", "ABCD1", "ABCDI", "ABCDO", "abcde"):
        with pytest.raises(ValueError):
            encode_label(bad_label)

    for bad_indices in ([0, 1, 2, 3], [0, 1, 2, 3, 32], [0, 1, 2, 3, -1]):
        with pytest.raises(ValueError):
            decode_indices(bad_indices)


# ---------------------------------------------------------------------------
# TC10 · Đầu ra CNN (Unit + Evaluator Contract)
# ---------------------------------------------------------------------------


def test_tc10(cnn_config: dict[str, object]) -> None:
    """TC10: build_model trả CaptchaCNN xuất logits N×5×32 ở cả N=16 và N=1 (train & eval), từ chối cấu hình/shape sai."""
    model = build_model(cnn_config)
    assert isinstance(model, CaptchaCNN)

    for batch_n in (16, 4, 1):
        x = torch.rand((batch_n, 1, 64, 160), dtype=torch.float32)
        model.eval()
        out_eval = model(x)
        assert out_eval.shape == (batch_n, 5, 32)
        assert out_eval.dtype == torch.float32
        assert torch.isfinite(out_eval).all()

        # Verify N=1 works safely in train() mode as well (no BatchNorm N=1 crash)
        model.train()
        out_train = model(x)
        assert out_train.shape == (batch_n, 5, 32)
        assert torch.isfinite(out_train).all()

    # Invalid configs must raise ValueError
    invalid_configs = [
        {**cnn_config, "status": "NOT_IMPLEMENTED"},
        {**cnn_config, "width": 128},
        {**cnn_config, "height": 64.0},
        {**cnn_config, "channels": 3},
        {**cnn_config, "label_length": 4},
        {**cnn_config, "num_classes": 31},
        {**cnn_config, "alphabet": ALPHABET[:-1]},
        {**cnn_config, "device": "tpu"},
        {**cnn_config, "seed": -1},
        {**cnn_config, "batch_size": 0},
    ]
    for bad_cfg in invalid_configs:
        with pytest.raises(ValueError):
            build_model(bad_cfg)

    # Invalid input tensor shapes must raise ValueError
    for bad_tensor in (
        torch.rand((1, 64, 160)),
        torch.rand((2, 3, 64, 160)),
        torch.rand((2, 1, 32, 160)),
        torch.rand((0, 1, 64, 160)),
    ):
        with pytest.raises(ValueError):
            model(bad_tensor)


def test_tc10_evaluator_and_incompatible_checkpoints(
    smoke_lab: tuple[Path, Path],
    cnn_config: dict[str, object],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Kiểm checkpoint không tương thích, lỗi tệp trước đo, technical_error khi suy luận, blank và xuất CSV."""
    manifest, common = smoke_lab
    smoke_cfg = {**cnn_config, "epochs": 2, "batch_size": 8}
    ckpt = tmp_path / "models" / "smoke.pt"
    log_file = tmp_path / "evidence" / "train_log.json"

    train(manifest, smoke_cfg, ckpt, log_path=log_file)
    assert ckpt.is_file() and log_file.is_file()

    # Incompatible checkpoints -> RuntimeError
    missing_ckpt = tmp_path / "models" / "missing.pt"
    with pytest.raises(RuntimeError):
        evaluate(manifest, smoke_cfg, missing_ckpt, "run_missing", tmp_path / "r1.csv")

    bad_ver_ckpt = tmp_path / "models" / "bad_ver.pt"
    payload = torch.load(ckpt, map_location="cpu", weights_only=True)
    torch.save({**payload, "contract_version": "0.9.0"}, bad_ver_ckpt)
    with pytest.raises(RuntimeError):
        evaluate(manifest, smoke_cfg, bad_ver_ckpt, "run_badver", tmp_path / "r2.csv")

    mismatched_cfg = {**smoke_cfg, "conv_channels": [16, 32, 64, 64]}
    with pytest.raises(RuntimeError):
        evaluate(manifest, mismatched_cfg, ckpt, "run_mismatch", tmp_path / "r3.csv")

    # Invalid run_id -> ValueError
    with pytest.raises(ValueError):
        evaluate(manifest, smoke_cfg, ckpt, "bad run id!", tmp_path / "r4.csv")

    # Valid evaluation on locked smoke test split
    out_csv = tmp_path / "evidence" / "results.csv"
    evaluate(manifest, smoke_cfg, ckpt, "smoke_run_01", out_csv)
    assert out_csv.is_file()

    # Existing output file must be rejected (do not overwrite)
    with pytest.raises(FileExistsError):
        evaluate(manifest, smoke_cfg, ckpt, "smoke_run_02", out_csv)

    fieldnames, eval_rows = _read_csv(out_csv)
    assert fieldnames == list(HEADERS["machine"])
    assert len(eval_rows) == 15

    _, manifest_rows = _read_csv(manifest)
    test_manifest_map = {r["sample_id"]: r for r in manifest_rows if r["split"] == "test"}
    assert {r["sample_id"] for r in eval_rows} == set(test_manifest_map)

    for row in eval_rows:
        assert row["run_id"] == "smoke_run_01"
        assert row["method"] == "CNN"
        assert row["level"] == test_manifest_map[row["sample_id"]]["level"]
        assert row["status"] == "answered"
        assert row["correct"] in ("0", "1")
        assert float(row["duration_ms"]) >= 0.0

    # Common IDs filter cleanly from the same evaluation run
    common_ids = set(validate_common_ids(manifest, common))
    common_eval_rows = [r for r in eval_rows if r["sample_id"] in common_ids]
    assert len(common_eval_rows) == 15

    # Simulate per-sample blank prediction and per-sample inference technical_error
    original_predict = cnn_eval_module._predict_single
    call_idx = 0

    def mocked_predict(decoded_image, model, device):
        nonlocal call_idx
        call_idx += 1
        if call_idx == 1:
            return "   "  # blank after strip/upper
        if call_idx == 2:
            raise RuntimeError("simulated inference failure")
        return original_predict(decoded_image, model, device)

    monkeypatch.setattr(cnn_eval_module, "_predict_single", mocked_predict)
    err_csv = tmp_path / "evidence" / "results_err.csv"
    err_log = tmp_path / "evidence" / "errors.json"
    evaluate(manifest, smoke_cfg, ckpt, "smoke_err_01", err_csv, error_log=err_log)
    _, err_rows = _read_csv(err_csv)
    assert err_rows[0]["status"] == "blank"
    assert err_rows[0]["prediction"] == ""
    assert err_rows[0]["correct"] == "0"
    assert float(err_rows[0]["duration_ms"]) >= 0.0

    assert err_rows[1]["status"] == "technical_error"
    assert err_rows[1]["prediction"] == ""
    assert err_rows[1]["correct"] == ""
    assert err_rows[1]["duration_ms"] == ""
    logged_errors = json.loads(err_log.read_text(encoding="utf-8"))
    assert len(logged_errors) == 1 and logged_errors[0]["sample_id"] == err_rows[1]["sample_id"]


def test_tc10_missing_or_corrupt_test_image_stops_before_eval(
    smoke_lab: tuple[Path, Path],
    cnn_config: dict[str, object],
    tmp_path: Path,
) -> None:
    """Thiếu ảnh hoặc PNG hỏng ở bước kiểm đầu vào phải dừng bằng FileNotFoundError/OSError."""
    manifest, _ = smoke_lab
    smoke_cfg = {**cnn_config, "epochs": 1, "batch_size": 8}
    ckpt = tmp_path / "models" / "smoke.pt"
    train(manifest, smoke_cfg, ckpt)

    _, rows = _read_csv(manifest)
    test_row = next(r for r in rows if r["split"] == "test")
    img_path = tmp_path / test_row["image_path"]

    # Corrupt PNG bytes
    original_bytes = img_path.read_bytes()
    img_path.write_bytes(b"not-a-valid-png")
    with pytest.raises(OSError):
        evaluate(manifest, smoke_cfg, ckpt, "corrupt_run", tmp_path / "out_corrupt.csv")

    # Missing PNG file
    img_path.unlink()
    with pytest.raises(FileNotFoundError):
        evaluate(manifest, smoke_cfg, ckpt, "missing_run", tmp_path / "out_missing.csv")
    img_path.write_bytes(original_bytes)


# ---------------------------------------------------------------------------
# TC11 · Tách tập và độc lập học/kiểm (Integration)
# ---------------------------------------------------------------------------


def test_tc11(smoke_lab: tuple[Path, Path]) -> None:
    """TC11: Kiểm tra không giao nguồn hoặc dấu vết ảnh giữa split, đúng tỷ lệ 80/10/10, phát hiện mẫu sai split."""
    manifest, common = smoke_lab

    summary = verify_split_integrity(manifest)
    assert summary["total_samples"] == 150
    assert summary["total_sources"] == 50
    assert summary["sources_per_split"] == {"train": 40, "validation": 5, "test": 5}
    common_ids = validate_common_ids(manifest, common)
    assert len(common_ids) == 15

    header, orig_rows = _read_csv(manifest)

    # 1. Intentionally move one sample of a train source into test (source leakage across splits)
    leaked_source_rows = [dict(r) for r in orig_rows]
    target_idx = next(i for i, r in enumerate(leaked_source_rows) if r["split"] == "train")
    leaked_source_rows[target_idx]["split"] = "test"
    _rewrite_csv(manifest, header, leaked_source_rows)
    with pytest.raises(ValueError, match="Source leakage"):
        load_split(manifest, "train")
    with pytest.raises(ValueError, match="Source leakage"):
        verify_split_integrity(manifest)

    # 2. Move whole source (3 levels) from train to test -> breaks 80/10/10 ratio (39/5/6)
    ratio_broken_rows = [dict(r) for r in orig_rows]
    moved_src = next(r["source_id"] for r in ratio_broken_rows if r["split"] == "train")
    for r in ratio_broken_rows:
        if r["source_id"] == moved_src:
            r["split"] = "test"
    _rewrite_csv(manifest, header, ratio_broken_rows)
    with pytest.raises(ValueError, match="ratio"):
        verify_split_integrity(manifest)

    # Restore clean manifest before image-level tests
    _rewrite_csv(manifest, header, orig_rows)

    # 3. Copy pixel content of a train PNG into a test PNG (image fingerprint overlap across splits)
    train_sample = next(r for r in orig_rows if r["split"] == "train")
    test_sample = next(r for r in orig_rows if r["split"] == "test")
    train_img_path = tmp_path_from_manifest(manifest, train_sample["image_path"])
    test_img_path = tmp_path_from_manifest(manifest, test_sample["image_path"])
    saved_test_bytes = test_img_path.read_bytes()
    with Image.open(train_img_path) as src_img:
        # Re-save with PNG optimize flag so raw bytes may differ while decoded pixels are identical
        src_img.save(test_img_path, format="PNG", optimize=True)
    with pytest.raises(ValueError, match="Duplicate"):
        verify_split_integrity(manifest)
    test_img_path.write_bytes(saved_test_bytes)


def tmp_path_from_manifest(manifest: Path, rel_image_path: str) -> Path:
    return manifest.parents[3] / Path(rel_image_path)


def test_tc11_adversarial_manifest_and_common_cases(smoke_lab: tuple[Path, Path], tmp_path: Path) -> None:
    """TC11 nhánh B: từ chối khóa rỗng, khóa ngoại lạ, sai mức, sai nhãn nguồn và ảnh ngoài gốc data/captchas/."""
    manifest, common = smoke_lab
    header, orig_rows = _read_csv(manifest)

    # Empty required field
    bad_empty = [dict(r) for r in orig_rows]
    bad_empty[0]["label"] = ""
    _rewrite_csv(manifest, header, bad_empty)
    with pytest.raises(ValueError):
        load_split(manifest, "train")

    # Mismatched sample_id vs level
    bad_level = [dict(r) for r in orig_rows]
    bad_level[0]["level"] = "High"
    _rewrite_csv(manifest, header, bad_level)
    with pytest.raises(ValueError):
        load_split(manifest, "train")

    # Inconsistent label for same source_id
    bad_label = [dict(r) for r in orig_rows]
    bad_label[1]["label"] = "ZZZZZ" if bad_label[1]["label"] != "ZZZZZ" else "YYYYY"
    _rewrite_csv(manifest, header, bad_label)
    with pytest.raises(ValueError):
        load_split(manifest, "train")

    # Image outside data/captchas/
    outside_png = tmp_path / "evidence" / f"{orig_rows[0]['sample_id']}.png"
    outside_png.parent.mkdir(parents=True, exist_ok=True)
    outside_png.write_bytes((tmp_path / orig_rows[0]["image_path"]).read_bytes())
    bad_path = [dict(r) for r in orig_rows]
    bad_path[0]["image_path"] = f"evidence/{orig_rows[0]['sample_id']}.png"
    _rewrite_csv(manifest, header, bad_path)
    with pytest.raises(ValueError):
        load_split(manifest, "train")

    # Traversal .. in image_path
    bad_trav = [dict(r) for r in orig_rows]
    bad_trav[0]["image_path"] = f"data/captchas/smoke/../smoke/images/{orig_rows[0]['sample_id']}.png"
    _rewrite_csv(manifest, header, bad_trav)
    with pytest.raises(ValueError):
        load_split(manifest, "train")

    # Restore clean manifest and test common.csv foreign key / non-test rejection
    _rewrite_csv(manifest, header, orig_rows)
    common_header, common_rows = _read_csv(common)
    train_id = next(r["sample_id"] for r in orig_rows if r["split"] == "train")
    bad_common = [dict(r) for r in common_rows]
    bad_common[0]["sample_id"] = train_id
    _rewrite_csv(common, common_header, bad_common)
    with pytest.raises(ValueError):
        validate_common_ids(manifest, common)

    bad_common[0]["sample_id"] = "S99999_Low"
    _rewrite_csv(common, common_header, bad_common)
    with pytest.raises(ValueError):
        validate_common_ids(manifest, common)


def test_tc11_train_never_accesses_test_and_is_reproducible(
    smoke_lab: tuple[Path, Path],
    cnn_config: dict[str, object],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Đảm bảo train() chỉ gọi load_split cho train/validation (không nạp test vào học/chọn) và tái lập seed."""
    manifest, _ = smoke_lab
    requested_splits: list[str] = []
    orig_load_split = cnn_train_module.load_split

    def spy_load_split(m_path: Path, split: str, **kwargs):
        requested_splits.append(split)
        assert split != "test"
        return orig_load_split(m_path, split, **kwargs)

    monkeypatch.setattr(cnn_train_module, "load_split", spy_load_split)

    # In the training phase (separate from full dataset_identity integrity checks), test PNGs
    # are never decoded or fed to DataLoader/model optimization or validation selection.
    _, manifest_rows = _read_csv(manifest)
    test_names = {Path(r["image_path"]).name for r in manifest_rows if r["split"] == "test"}
    orig_image_open = Image.open

    def spy_image_open(fp, *args, **kwargs):
        if Path(fp).name in test_names:
            raise AssertionError(f"train() must not decode test image {fp}")
        return orig_image_open(fp, *args, **kwargs)

    monkeypatch.setattr(Image, "open", spy_image_open)

    cfg = {**cnn_config, "epochs": 2, "batch_size": 8}
    ckpt_a = tmp_path / "run_a.pt"
    ckpt_b = tmp_path / "run_b.pt"
    train(manifest, cfg, ckpt_a)
    train(manifest, cfg, ckpt_b)

    assert requested_splits == ["train", "validation", "train", "validation"]
    pay_a = torch.load(ckpt_a, map_location="cpu", weights_only=True)
    pay_b = torch.load(ckpt_b, map_location="cpu", weights_only=True)
    assert pay_a["selected_epoch"] == pay_b["selected_epoch"]
    assert pay_a["best_val_loss"] == pay_b["best_val_loss"]
    for key in pay_a["state_dict"]:
        assert torch.equal(pay_a["state_dict"][key], pay_b["state_dict"][key])


def test_tc10_dataset_identity_cross_check_and_read_machine(
    smoke_lab: tuple[Path, Path],
    cnn_config: dict[str, object],
    tmp_path: Path,
) -> None:
    """Xác minh tích hợp L04A: dataset_identity lưu trong checkpoint, reject khác profile và qua read_machine."""
    manifest, _ = smoke_lab
    (tmp_path / "config").mkdir(exist_ok=True)
    shutil.copy2(CAPTCHA_CONFIG_PATH, tmp_path / "config" / "captcha.json")
    smoke_id = dataset_identity("smoke")
    cfg = {**cnn_config, "epochs": 1, "batch_size": 8}
    ckpt = tmp_path / "models" / "smoke_id.pt"
    train(manifest, cfg, ckpt, dataset_meta=smoke_id)

    payload = torch.load(ckpt, map_location="cpu", weights_only=True)
    assert payload["dataset_identity"] == smoke_id

    out_csv = tmp_path / "evidence" / "smoke_verified.csv"
    evaluate(manifest, cfg, ckpt, "smoke_id_run", out_csv, dataset_meta=smoke_id)

    _, manifest_rows = _read_csv(manifest)
    with out_csv.open("r", encoding="utf-8", newline="") as stream:
        checked_rows = read_machine(stream, "CNN", manifest_rows)
    assert len(checked_rows) == 15

    full_id = {
        "contract_version": "1.0.0",
        "profile": "full",
        "dataset_version": "full-bf488be714c2bb22696d85802644af1c1688f2d41bff5dca41fd498efbc5f24a",
        "manifest_sha256": "a0c41c3365af7d1325e94f4402b986c44d9503b12f5ccb24bdbc35273d393998",
        "common_sha256": "1909db0a8f2883676a5084c0fd02c029065f85f14bf37a60681666eac35563ae",
    }
    with pytest.raises(ValueError, match="mismatch"):
        evaluate(manifest, cfg, ckpt, "smoke_bad_id", tmp_path / "bad.csv", dataset_meta=full_id)


# ---------------------------------------------------------------------------
# PR #5 Hardening Regression Tests · Identity, Checksums & Run Metadata
# ---------------------------------------------------------------------------


def test_regression_rejects_missing_or_corrupt_checkpoint_identity(
    smoke_lab: tuple[Path, Path],
    cnn_config: dict[str, object],
    tmp_path: Path,
) -> None:
    """Từ chối checkpoint thiếu hoặc sai kiểu dataset_identity khi đánh giá có xác minh identity."""
    manifest, _ = smoke_lab
    (tmp_path / "config").mkdir(exist_ok=True)
    shutil.copy2(CAPTCHA_CONFIG_PATH, tmp_path / "config" / "captcha.json")
    smoke_id = dataset_identity("smoke")
    cfg = {**cnn_config, "epochs": 1, "batch_size": 8}

    ckpt_no_id = tmp_path / "models" / "smoke_no_id.pt"
    train(manifest, cfg, ckpt_no_id)

    with pytest.raises(RuntimeError, match="missing required dataset_identity"):
        evaluate(
            manifest,
            cfg,
            ckpt_no_id,
            "reg_missing_id",
            tmp_path / "evidence" / "missing_id.csv",
            dataset_meta=smoke_id,
        )

    payload = torch.load(ckpt_no_id, map_location="cpu", weights_only=True)
    payload["dataset_identity"] = "not-a-dict"
    ckpt_bad_type = tmp_path / "models" / "smoke_bad_type.pt"
    torch.save(payload, ckpt_bad_type)

    with pytest.raises(RuntimeError, match="missing required dataset_identity"):
        evaluate(
            manifest,
            cfg,
            ckpt_bad_type,
            "reg_bad_type_with_meta",
            tmp_path / "evidence" / "bad_type_1.csv",
            dataset_meta=smoke_id,
        )
    with pytest.raises(RuntimeError, match="invalid dataset_identity"):
        evaluate(
            manifest,
            cfg,
            ckpt_bad_type,
            "reg_bad_type_no_meta",
            tmp_path / "evidence" / "bad_type_2.csv",
        )


def test_regression_rejects_mismatched_checksum_and_incompatible_dataset(
    smoke_lab: tuple[Path, Path],
    cnn_config: dict[str, object],
    tmp_path: Path,
) -> None:
    """Từ chối manifest_sha256 sai/thiếu trong checkpoint, phiên bản identity sai, và dataset_meta giả mạo."""
    manifest, common = smoke_lab
    (tmp_path / "config").mkdir(exist_ok=True)
    shutil.copy2(CAPTCHA_CONFIG_PATH, tmp_path / "config" / "captcha.json")
    smoke_id = dataset_identity("smoke")
    cfg = {**cnn_config, "epochs": 1, "batch_size": 8}

    ckpt = tmp_path / "models" / "smoke_checked.pt"
    train(manifest, cfg, ckpt, dataset_meta=smoke_id)
    base_payload = torch.load(ckpt, map_location="cpu", weights_only=True)

    # 1. Missing or mismatched manifest_sha256 inside checkpoint
    payload_no_hash = dict(base_payload)
    payload_no_hash.pop("manifest_sha256", None)
    ckpt_no_hash = tmp_path / "models" / "no_hash.pt"
    torch.save(payload_no_hash, ckpt_no_hash)
    with pytest.raises(RuntimeError, match="manifest_sha256"):
        evaluate(manifest, cfg, ckpt_no_hash, "reg_no_hash", tmp_path / "out_no_hash.csv", dataset_meta=smoke_id)

    payload_wrong_hash = dict(base_payload)
    payload_wrong_hash["manifest_sha256"] = "0" * 64
    ckpt_wrong_hash = tmp_path / "models" / "wrong_hash.pt"
    torch.save(payload_wrong_hash, ckpt_wrong_hash)
    with pytest.raises(RuntimeError, match="manifest_sha256"):
        evaluate(manifest, cfg, ckpt_wrong_hash, "reg_wrong_hash", tmp_path / "out_wrong_hash.csv")

    # 2. Wrong dataset_version inside checkpoint dataset_identity (even when manifest_sha256 matches)
    payload_bad_ver = dict(base_payload)
    payload_bad_ver["dataset_identity"] = {**smoke_id, "dataset_version": "smoke-wrongversion"}
    ckpt_bad_ver = tmp_path / "models" / "bad_ver.pt"
    torch.save(payload_bad_ver, ckpt_bad_ver)
    with pytest.raises(ValueError, match="dataset_version mismatch"):
        evaluate(manifest, cfg, ckpt_bad_ver, "reg_bad_ver", tmp_path / "out_bad_ver.csv", dataset_meta=smoke_id)

    # 3. Caller-supplied dataset_meta does not match actual manifest / common.csv
    full_id = {
        "contract_version": "1.0.0",
        "profile": "full",
        "dataset_version": "full-bf488be714c2bb22696d85802644af1c1688f2d41bff5dca41fd498efbc5f24a",
        "manifest_sha256": "a0c41c3365af7d1325e94f4402b986c44d9503b12f5ccb24bdbc35273d393998",
        "common_sha256": "1909db0a8f2883676a5084c0fd02c029065f85f14bf37a60681666eac35563ae",
    }
    with pytest.raises(ValueError, match="manifest_sha256 mismatch"):
        train(manifest, cfg, tmp_path / "models" / "forged_full_train.pt", dataset_meta=full_id)
    with pytest.raises(ValueError, match="manifest_sha256 mismatch"):
        evaluate(manifest, cfg, ckpt, "reg_forged_full", tmp_path / "out_forged_full.csv", dataset_meta=full_id)

    # Forge manifest checksum into dataset_meta -> rejected by immutable _reference check
    forged_meta = {**smoke_id, "manifest_sha256": "f" * 64}
    with pytest.raises(ValueError, match="manifest_sha256 mismatch"):
        train(manifest, cfg, tmp_path / "models" / "forged_meta.pt", dataset_meta=forged_meta)

    # Tamper sibling common.csv while passing valid smoke_id -> rejected in train() and evaluate()
    orig_common = common.read_bytes()
    common.write_bytes(orig_common + b"\n")
    try:
        with pytest.raises(ValueError, match="common_sha256 mismatch"):
            train(manifest, cfg, tmp_path / "models" / "tampered_common_train.pt", dataset_meta=smoke_id)
        with pytest.raises(ValueError, match="common_sha256 mismatch"):
            evaluate(manifest, cfg, ckpt, "reg_tampered_common", tmp_path / "out_tampered_common.csv", dataset_meta=smoke_id)
    finally:
        common.write_bytes(orig_common)


def test_regression_forbids_skip_identity_on_official_full_cli_and_api(
    smoke_lab: tuple[Path, Path],
    cnn_config: dict[str, object],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Không cho phép --skip-identity trên CLI và ép xác minh full ở cả lời gọi trực tiếp train()/evaluate()."""
    manifest, common = smoke_lab
    cfg = {**cnn_config, "epochs": 1, "batch_size": 8}

    # 1. CLI must reject --skip-identity in both train and evaluator modules
    env = {**os.environ, "PYTHONPATH": str(REPO_ROOT)}
    for module_name in ("src.cnn.train", "src.cnn.evaluator"):
        proc = subprocess.run(
            [sys.executable, "-m", module_name, "--skip-identity"],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode != 0
        assert "unrecognized arguments: --skip-identity" in proc.stderr

    # 2. Direct API calls on canonical full manifest cannot bypass dataset_identity("full")
    full_manifest = tmp_path / "data" / "captchas" / "manifest.csv"
    full_common = tmp_path / "data" / "captchas" / "common.csv"
    shutil.copy2(manifest, full_manifest)
    shutil.copy2(common, full_common)
    ckpt_no_id = tmp_path / "models" / "smoke_no_id.pt"
    train(manifest, cfg, ckpt_no_id)

    seen_profiles: list[str] = []

    def spy_fail_full(profile: str) -> dict[str, str]:
        seen_profiles.append(profile)
        raise ValueError("dataset: rejected non-official files at canonical full path")

    monkeypatch.setattr(cnn_train_module, "dataset_identity", spy_fail_full)
    with pytest.raises(ValueError, match="rejected non-official"):
        train(full_manifest, cfg, tmp_path / "models" / "official_bypass.pt")
    with pytest.raises(ValueError, match="rejected non-official"):
        evaluate(full_manifest, cfg, ckpt_no_id, "official_bypass", tmp_path / "evidence" / "cnn" / "results.csv")
    assert seen_profiles == ["full", "full"]

    # Even targeting official results.csv using smoke manifest is forced through full verification and rejected
    with pytest.raises(ValueError, match="rejected non-official"):
        evaluate(manifest, cfg, ckpt_no_id, "official_target", tmp_path / "evidence" / "cnn" / "results.csv")


def test_tc10_writes_evaluation_run_metadata_and_checksums(
    smoke_lab: tuple[Path, Path],
    cnn_config: dict[str, object],
    tmp_path: Path,
) -> None:
    """Lưu metadata đầy đủ cho từng run đánh giá (run_id, dataset identity, checkpoint/CSV SHA-256, config, môi trường)."""
    manifest, common = smoke_lab
    (tmp_path / "config").mkdir(exist_ok=True)
    shutil.copy2(CAPTCHA_CONFIG_PATH, tmp_path / "config" / "captcha.json")
    smoke_id = dataset_identity("smoke")
    cfg = {**cnn_config, "epochs": 1, "batch_size": 8}

    ckpt = tmp_path / "models" / "smoke_meta.pt"
    train(manifest, cfg, ckpt, dataset_meta=smoke_id)

    out_csv = tmp_path / "evidence" / "runs" / "smoke_meta_run" / "results.csv"
    evaluate(manifest, cfg, ckpt, "smoke_meta_run", out_csv, dataset_meta=smoke_id)

    meta_path = out_csv.with_suffix(".metadata.json")
    assert meta_path.is_file()
    meta = json.loads(meta_path.read_text(encoding="utf-8"))

    assert meta["run_id"] == "smoke_meta_run"
    assert meta["method"] == "CNN"
    assert meta["dataset_identity"] == smoke_id
    assert meta["checkpoint_sha256"] == hashlib.sha256(ckpt.read_bytes()).hexdigest()
    assert meta["checkpoint"]["sha256"] == meta["checkpoint_sha256"]
    assert meta["results_csv_sha256"] == hashlib.sha256(out_csv.read_bytes()).hexdigest()
    assert meta["manifest"]["sha256"] == hashlib.sha256(manifest.read_bytes()).hexdigest()
    assert meta["manifest"]["common_sha256"] == hashlib.sha256(common.read_bytes()).hexdigest()
    assert meta["config"]["seed"] == cfg["seed"]
    assert "model_spec" in meta["config"]
    assert meta["environment"]["torch_version"] == torch.__version__
    assert meta["environment"]["python_version"]
    assert meta["environment"]["device"] == "cpu"
    assert meta["summary"]["total_rows"] == 15

    # Existing metadata file must refuse overwrite even for a new CSV output path
    with pytest.raises(FileExistsError):
        evaluate(
            manifest,
            cfg,
            ckpt,
            "smoke_meta_run_2",
            tmp_path / "evidence" / "runs" / "smoke_meta_run" / "results_2.csv",
            dataset_meta=smoke_id,
            metadata_path=meta_path,
        )


def test_regression_binds_loader_image_root_to_verified_dataset(
    smoke_lab: tuple[Path, Path],
    cnn_config: dict[str, object],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """F5-1: Từ chối trường hợp manifest/common khớp checksum ở một gốc nhưng loader đọc ảnh từ gốc khác."""
    manifest, common = smoke_lab
    (tmp_path / "config").mkdir(exist_ok=True)
    shutil.copy2(CAPTCHA_CONFIG_PATH, tmp_path / "config" / "captcha.json")
    smoke_id = dataset_identity("smoke")
    cfg = {**cnn_config, "epochs": 1, "batch_size": 8}

    verified_ckpt = tmp_path / "models" / "verified_smoke.pt"
    train(manifest, cfg, verified_ckpt, dataset_meta=smoke_id)

    # 1. Manifest outside data/captchas/ (copied official smoke manifest/common) must NOT fall back to cwd images
    loose_dir = tmp_path / "loose_copy"
    loose_dir.mkdir(parents=True, exist_ok=True)
    loose_manifest = loose_dir / "manifest.csv"
    loose_common = loose_dir / "common.csv"
    shutil.copy2(manifest, loose_manifest)
    shutil.copy2(common, loose_common)

    with pytest.raises(ValueError, match="data/captchas"):
        load_split(loose_manifest, "train")
    with pytest.raises(ValueError, match="Verified dataset root mismatch"):
        train(loose_manifest, cfg, tmp_path / "models" / "loose_fail.pt", dataset_meta=smoke_id)
    with pytest.raises(ValueError, match="Verified dataset root mismatch"):
        evaluate(loose_manifest, cfg, verified_ckpt, "loose_eval", tmp_path / "loose_eval.csv", dataset_meta=smoke_id)

    # 2. Second dataset root with identical official manifest & common SHA-256 but different images directory
    alt_smoke_root = tmp_path / "alt_workspace" / "data" / "captchas" / "smoke"
    (alt_smoke_root / "images").mkdir(parents=True, exist_ok=True)
    shutil.copy2(manifest, alt_smoke_root / "manifest.csv")
    shutil.copy2(common, alt_smoke_root / "common.csv")
    for png in (manifest.parent / "images").glob("*.png"):
        # Copy identical valid PNG dimensions into second root (unverified vs cwd verified root)
        shutil.copy2(png, alt_smoke_root / "images" / png.name)
    # Tamper pixel content in second root's test PNG while keeping valid PNG format
    first_alt_png = next((alt_smoke_root / "images").glob("*.png"))
    with Image.open(first_alt_png) as img:
        tampered = img.copy()
        tampered.putpixel((0, 0), (123, 45, 67))
        tampered.save(first_alt_png, format="PNG")

    alt_manifest = alt_smoke_root / "manifest.csv"
    with pytest.raises(ValueError, match="Verified dataset root mismatch"):
        train(alt_manifest, cfg, tmp_path / "models" / "alt_train.pt", dataset_meta=smoke_id)
    with pytest.raises(ValueError, match="Verified dataset root mismatch"):
        evaluate(alt_manifest, cfg, verified_ckpt, "alt_eval_meta", tmp_path / "alt_meta.csv", dataset_meta=smoke_id)
    # Even when dataset_meta=None, checkpoint dataset_identity rejects second unverified root
    with pytest.raises(ValueError, match="does not match checkpoint dataset_identity root"):
        evaluate(alt_manifest, cfg, verified_ckpt, "alt_eval_nometa", tmp_path / "alt_nometa.csv")

    # 3. Direct loader calls reject explicit expected_root mismatch & cross-directory image_path
    with pytest.raises(ValueError, match="Manifest dataset root mismatch"):
        load_split(manifest, "train", expected_root=alt_smoke_root)

    header, rows = _read_csv(alt_manifest)
    bad_prefix_rows = [dict(r) for r in rows]
    bad_prefix_rows[0]["image_path"] = f"data/captchas/images/{bad_prefix_rows[0]['sample_id']}.png"
    _rewrite_csv(alt_manifest, header, bad_prefix_rows)
    with pytest.raises(ValueError, match="does not match dataset root"):
        load_split(alt_manifest, "train")

    # 4. Dual-root full profile check: verified cwd/data/captchas vs alternate mirror/data/captchas with official checksums
    cwd_full_root = tmp_path / "data" / "captchas"
    (cwd_full_root / "images").mkdir(parents=True, exist_ok=True)
    full_rows = [{**r, "image_path": f"data/captchas/images/{r['sample_id']}.png"} for r in rows]
    _rewrite_csv(cwd_full_root / "manifest.csv", header, full_rows)
    shutil.copy2(common, cwd_full_root / "common.csv")

    alt_full_root = tmp_path / "mirror" / "data" / "captchas"
    (alt_full_root / "images").mkdir(parents=True, exist_ok=True)
    shutil.copy2(cwd_full_root / "manifest.csv", alt_full_root / "manifest.csv")
    shutil.copy2(cwd_full_root / "common.csv", alt_full_root / "common.csv")
    for png in (manifest.parent / "images").glob("*.png"):
        shutil.copy2(png, cwd_full_root / "images" / png.name)
        shutil.copy2(png, alt_full_root / "images" / png.name)

    fake_full_id = {
        "contract_version": "1.0.0",
        "profile": "full",
        "dataset_version": "full-bf488be714c2bb22696d85802644af1c1688f2d41bff5dca41fd498efbc5f24a",
        "manifest_sha256": hashlib.sha256((cwd_full_root / "manifest.csv").read_bytes()).hexdigest(),
        "common_sha256": hashlib.sha256((cwd_full_root / "common.csv").read_bytes()).hexdigest(),
    }
    monkeypatch.setattr(cnn_train_module, "_reference", lambda profile: fake_full_id if profile == "full" else smoke_id)
    monkeypatch.setattr(cnn_train_module, "dataset_identity", lambda profile: fake_full_id)
    with pytest.raises(ValueError, match="Verified dataset root mismatch for 'full'"):
        train(alt_full_root / "manifest.csv", cfg, tmp_path / "models" / "mirror_full.pt")
    with pytest.raises(ValueError, match="Verified dataset root mismatch for 'full'"):
        evaluate(alt_full_root / "manifest.csv", cfg, verified_ckpt, "mirror_full_eval", tmp_path / "mirror_full.csv")


def test_regression_output_collisions_and_rollback_on_write_error(
    smoke_lab: tuple[Path, Path],
    cnn_config: dict[str, object],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """F5-2: Từ chối đường dẫn đầu ra trùng nhau/ghi vào nguồn và dọn sạch sản phẩm dở khi lỗi ghi."""
    manifest, common = smoke_lab
    (tmp_path / "config").mkdir(exist_ok=True)
    shutil.copy2(CAPTCHA_CONFIG_PATH, tmp_path / "config" / "captcha.json")
    smoke_id = dataset_identity("smoke")
    cfg = {**cnn_config, "epochs": 1, "batch_size": 8}

    # 1. train() rejects colliding checkpoint == log_path and protected paths before writing
    same_path = tmp_path / "models" / "collide.pt"
    with pytest.raises(ValueError, match="collide"):
        train(manifest, cfg, same_path, log_path=same_path, dataset_meta=smoke_id)
    assert not same_path.exists()

    with pytest.raises(ValueError, match="must not write inside dataset root"):
        train(manifest, cfg, manifest.parent / "ckpt.pt", dataset_meta=smoke_id)

    # 2. train() rolls back newly written checkpoint if writing log_path fails
    orig_write_json = cnn_train_module._atomic_write_json
    ckpt_rollback = tmp_path / "models" / "rollback_ckpt.pt"
    log_fail = tmp_path / "models" / "rollback_log.json"

    def fail_log_write(data, path, *, sort_keys=True):
        if Path(path) == log_fail:
            raise OSError("simulated disk error writing train log")
        return orig_write_json(data, path, sort_keys=sort_keys)

    monkeypatch.setattr(cnn_train_module, "_atomic_write_json", fail_log_write)
    with pytest.raises(OSError, match="simulated disk error"):
        train(manifest, cfg, ckpt_rollback, log_path=log_fail, dataset_meta=smoke_id)
    assert not ckpt_rollback.exists()
    assert not log_fail.exists()
    monkeypatch.setattr(cnn_train_module, "_atomic_write_json", orig_write_json)

    # Produce valid checkpoint for evaluate() tests
    ckpt = tmp_path / "models" / "valid_smoke.pt"
    train(manifest, cfg, ckpt, dataset_meta=smoke_id)

    # 3. evaluate() rejects pairwise colliding output/metadata/error_log and protected paths before writing
    out_csv = tmp_path / "evidence" / "col.csv"
    with pytest.raises(ValueError, match="collide"):
        evaluate(manifest, cfg, ckpt, "col_1", out_csv, metadata_path=out_csv, dataset_meta=smoke_id)
    with pytest.raises(ValueError, match="collide"):
        evaluate(manifest, cfg, ckpt, "col_2", out_csv, error_log=out_csv, dataset_meta=smoke_id)
    meta_same_err = tmp_path / "evidence" / "shared.json"
    with pytest.raises(ValueError, match="collide"):
        evaluate(manifest, cfg, ckpt, "col_3", out_csv, error_log=meta_same_err, metadata_path=meta_same_err, dataset_meta=smoke_id)
    with pytest.raises(ValueError, match="collides with fallback error_log"):
        evaluate(manifest, cfg, ckpt, "col_4", out_csv, metadata_path=out_csv.with_suffix(".errors.json"), dataset_meta=smoke_id)
    with pytest.raises(ValueError, match="collides with protected input"):
        evaluate(manifest, cfg, ckpt, "col_5", tmp_path / "evidence" / "ok.csv", error_log=ckpt, dataset_meta=smoke_id)
    assert not out_csv.exists()
    assert not meta_same_err.exists()

    # 4. Pre-existing fallback .errors.json + runtime inference error stops BEFORE writing CSV or metadata
    out_pre_err = tmp_path / "evidence" / "pre_err.csv"
    fallback_err = out_pre_err.with_suffix(".errors.json")
    fallback_err.parent.mkdir(parents=True, exist_ok=True)
    fallback_err.write_text("[]\n", encoding="utf-8")
    orig_predict = cnn_eval_module._predict_single

    def fail_first_predict(decoded_image, model, device):
        raise RuntimeError("forced sample failure")

    monkeypatch.setattr(cnn_eval_module, "_predict_single", fail_first_predict)
    with pytest.raises(FileExistsError):
        evaluate(manifest, cfg, ckpt, "pre_err_run", out_pre_err, dataset_meta=smoke_id)
    assert not out_pre_err.exists()
    assert not out_pre_err.with_suffix(".metadata.json").exists()
    assert fallback_err.read_text(encoding="utf-8") == "[]\n"
    monkeypatch.setattr(cnn_eval_module, "_predict_single", orig_predict)

    # 5. evaluate() rolls back CSV and error_log when writing metadata fails
    orig_eval_write_bytes = cnn_eval_module._atomic_write_bytes
    out_partial = tmp_path / "evidence" / "partial_run.csv"
    err_partial = tmp_path / "evidence" / "partial_err.json"
    meta_partial = out_partial.with_suffix(".metadata.json")

    def fail_meta_write(data: bytes, target: Path, *, prefix: str) -> None:
        if Path(target) == meta_partial:
            raise OSError("simulated disk full writing metadata")
        return orig_eval_write_bytes(data, target, prefix=prefix)

    monkeypatch.setattr(cnn_eval_module, "_atomic_write_bytes", fail_meta_write)
    with pytest.raises(OSError, match="simulated disk full"):
        evaluate(manifest, cfg, ckpt, "rollback_eval", out_partial, error_log=err_partial, dataset_meta=smoke_id)
    assert not out_partial.exists()
    assert not err_partial.exists()
    assert not meta_partial.exists()
