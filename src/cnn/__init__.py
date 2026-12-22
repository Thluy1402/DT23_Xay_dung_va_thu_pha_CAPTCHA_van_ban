"""Module: src/cnn/__init__.py
Assigned owner: Trâm
Responsibility: Khai báo gói cnn
Input: import
Output: public CNN API exports (lazy-loaded to avoid runpy RuntimeWarning on -m execution)
Development status: A04_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction; Trâm and Antigravity finalized CNN package exports.
"""

from __future__ import annotations

from importlib import import_module
from typing import Any

_EXPORTS: dict[str, tuple[str, str]] = {
    "CaptchaCNN": (".model", "CaptchaCNN"),
    "CaptchaDataset": (".dataset", "CaptchaDataset"),
    "build_model": (".model", "build_model"),
    "decode_indices": (".dataset", "decode_indices"),
    "encode_label": (".dataset", "encode_label"),
    "evaluate": (".evaluator", "evaluate"),
    "image_to_tensor": (".dataset", "image_to_tensor"),
    "load_split": (".dataset", "load_split"),
    "validate_cnn_config": (".model", "validate_cnn_config"),
    "validate_common_ids": (".dataset", "validate_common_ids"),
    "validate_manifest": (".dataset", "validate_manifest"),
    "verify_split_integrity": (".dataset", "verify_split_integrity"),
}

__all__ = sorted(_EXPORTS)


def __getattr__(name: str) -> Any:
    target = _EXPORTS.get(name)
    if target is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module_name, attr_name = target
    module = import_module(module_name, __name__)
    return getattr(module, attr_name)
