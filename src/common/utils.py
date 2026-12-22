"""Module: src/common/utils.py
Assigned owner: Lũy
Responsibility: Kiểm tra đường dẫn nội bộ
Input: resolve_image(relative_path: str) -> Path
Output: Theo chữ ký bên dưới, L04A.
Development status: IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces and implemented L04A.
"""

import json
from pathlib import Path

from PIL import Image

from .contracts import CONTRACT_VERSION, IMAGE_SIZE, Row, validate

_ROOTS = {"full": Path("data/captchas"), "smoke": Path("data/captchas/smoke")}
_CSV = {
    "full": (
        "a0c41c3365af7d1325e94f4402b986c44d9503b12f5ccb24bdbc35273d393998",
        "1909db0a8f2883676a5084c0fd02c029065f85f14bf37a60681666eac35563ae",
    ),
    "smoke": (
        "c0b33ba298a5b2910a947f37b49e7c3a05b8e82bff3168bee8399161bd925b98",
        "79201b733b592290e36c2c26db78db4359b6995233d89363cfe58096a94b12ae",
    ),
}


def resolve_image(relative_path: str) -> Path:
    """Resolve a canonical lab PNG from the project working directory."""
    if not isinstance(relative_path, str) or not relative_path.endswith(".png"):
        raise ValueError("image_path: expected PNG path")
    sample = relative_path.rsplit("/", 1)[-1][:-4]
    validate({"sample_id": sample}, "common")
    for profile, root in _ROOTS.items():
        expected = root / "images" / (sample + ".png")
        if relative_path != expected.as_posix():
            continue
        if profile == "smoke" and int(sample[1:6]) > 50:
            raise ValueError("image_path: outside smoke range")
        path = Path.cwd().resolve() / expected
        if path.resolve() != path or path.is_symlink():
            raise ValueError("image_path: redirected")
        if not path.exists():
            raise FileNotFoundError(relative_path)
        if not path.is_file():
            raise ValueError("image_path: not a file")
        try:
            with Image.open(path) as image:
                if image.format != "PNG" or image.mode != "RGB" or image.size != IMAGE_SIZE:
                    raise ValueError("image_path: expected RGB PNG 160x64")
                image.verify()
            with Image.open(path) as image:
                image.load()
        except (SyntaxError, OSError) as exc:
            raise ValueError("image_path: invalid PNG") from exc
        return path
    raise ValueError("image_path: invalid profile or path")


def _reference(profile: str) -> Row:
    """Build the immutable identity from approved L02 and L03 references."""
    from src.generator.dataset_builder import REFERENCE

    if not isinstance(profile, str) or profile not in _ROOTS:
        raise ValueError("profile: not approved")
    manifest, common = _CSV[profile]
    return dict(contract_version=CONTRACT_VERSION, profile=profile,
                dataset_version=REFERENCE[profile], manifest_sha256=manifest,
                common_sha256=common)


def require_same_dataset(left: Row, right: Row) -> None:
    """Reject missing, unapproved or mismatched identities before a join."""
    if not isinstance(left, dict) or not isinstance(right, dict):
        raise ValueError("dataset: expected identity mappings")
    expected = _reference(left.get("profile", ""))
    for field, value in expected.items():
        if left.get(field) != value or right.get(field) != value:
            raise ValueError(f"dataset: {field} mismatch")


def dataset_identity(profile: str) -> Row:
    """Verify one release once per batch using L03, retaining provenance checks."""
    from src.generator.dataset_builder import verify_dataset

    expected = _reference(profile)
    config = json.loads(Path("config/captcha.json").read_bytes())
    meta = verify_dataset(config, profile)
    if profile == "full" and meta.get("generation_policy_version") != "PA1-v1":
        raise ValueError("generation_policy_version: expected PA1-v1")
    actual = {field: meta[field] for field in ("contract_version", "profile", "dataset_version")}
    actual.update(manifest_sha256=meta["sha256"]["manifest.csv"],
                  common_sha256=meta["sha256"]["common.csv"])
    require_same_dataset(expected, actual)
    return actual
