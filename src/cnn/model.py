"""Module: src/cnn/model.py
Assigned owner: Trâm
Responsibility: Định nghĩa CNN
Input: build_model(config: Config) -> Module
Output: Mô hình CaptchaCNN nhận tensor N×1×64×160 và xuất logits N×5×32.
Development status: A02_IMPLEMENTED
AI assistance: Codex generated INIT01/L01 interfaces; Trâm and Antigravity implemented A01/A02 architecture.
"""

from __future__ import annotations

import math
from typing import Any

import torch
from torch import Tensor, nn
from torch.nn import Module

from src.common.contracts import (
    ALPHABET,
    CONTRACT_VERSION,
    DEFAULT_BATCH_SIZE,
    DEFAULT_NUM_WORKERS,
    DEFAULT_SEED,
    IMAGE_SIZE,
    LABEL_LENGTH,
    LEVELS,
    Config,
)

DEFAULT_CONV_CHANNELS = (32, 64, 128, 64)
DEFAULT_DROPOUT = 0.2


def _require_int(value: Any, name: str, minimum: int) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}, got {value!r}")
    return value


def _require_float(
    value: Any,
    name: str,
    minimum: float,
    *,
    inclusive_min: bool = True,
    maximum: float | None = None,
) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number, got {value!r}")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be finite, got {value!r}")
    if inclusive_min and num < minimum:
        raise ValueError(f"{name} must be >= {minimum}, got {value!r}")
    if not inclusive_min and num <= minimum:
        raise ValueError(f"{name} must be > {minimum}, got {value!r}")
    if maximum is not None and num >= maximum:
        raise ValueError(f"{name} must be < {maximum}, got {value!r}")
    return num


def validate_cnn_config(config: Config) -> dict[str, Any]:
    """Validate CNN configuration against contract 1.0.0 and return normalized settings."""
    if not isinstance(config, dict):
        raise ValueError("config must be a mapping")
    if config.get("status") == "NOT_IMPLEMENTED":
        raise ValueError("config status cannot be NOT_IMPLEMENTED")
    if "contract_version" in config and config["contract_version"] != CONTRACT_VERSION:
        raise ValueError(f"Unsupported contract_version: {config['contract_version']!r}")
    if "levels" in config and list(config["levels"]) != list(LEVELS):
        raise ValueError(f"levels must equal {list(LEVELS)}, got {config['levels']!r}")

    width = _require_int(config.get("width", IMAGE_SIZE[0]), "width", 1)
    height = _require_int(config.get("height", IMAGE_SIZE[1]), "height", 1)
    channels = _require_int(config.get("channels", 1), "channels", 1)
    if (width, height, channels) != (IMAGE_SIZE[0], IMAGE_SIZE[1], 1):
        raise ValueError(
            f"Expected input dimensions (width={IMAGE_SIZE[0]}, height={IMAGE_SIZE[1]}, channels=1), "
            f"got ({width}, {height}, {channels})"
        )

    label_length = _require_int(config.get("label_length", LABEL_LENGTH), "label_length", 1)
    num_classes = _require_int(config.get("num_classes", len(ALPHABET)), "num_classes", 1)
    alphabet = config.get("alphabet", ALPHABET)
    if label_length != LABEL_LENGTH or num_classes != len(ALPHABET) or alphabet != ALPHABET:
        raise ValueError("Output shape parameters do not match contract alphabet (5 positions x 32 classes)")

    device = config.get("device", "cpu")
    if device not in ("cpu", "cuda"):
        raise ValueError(f"Unsupported device {device!r}; expected 'cpu' or 'cuda'")

    raw_conv = config.get("conv_channels", list(DEFAULT_CONV_CHANNELS))
    if not isinstance(raw_conv, (list, tuple)) or len(raw_conv) != 4:
        raise ValueError("conv_channels must be a 4-element list of positive integers")
    conv_channels = [_require_int(ch, "conv_channels item", 1) for ch in raw_conv]

    dropout = _require_float(config.get("dropout", DEFAULT_DROPOUT), "dropout", 0.0, inclusive_min=True, maximum=1.0)
    invert_foreground = config.get("invert_foreground", True)
    if type(invert_foreground) is not bool:
        raise ValueError("invert_foreground must be a boolean")

    head_type = config.get("head_type", "positional_linear_5")
    if head_type != "positional_linear_5":
        raise ValueError(f"Unsupported head_type {head_type!r}; expected 'positional_linear_5'")

    seed = _require_int(config.get("seed", DEFAULT_SEED), "seed", 0)
    batch_size = _require_int(config.get("batch_size", DEFAULT_BATCH_SIZE), "batch_size", 1)
    num_workers = _require_int(config.get("num_workers", DEFAULT_NUM_WORKERS), "num_workers", 0)
    epochs = _require_int(config.get("epochs", 20), "epochs", 1)
    learning_rate = _require_float(config.get("learning_rate", 0.001), "learning_rate", 0.0, inclusive_min=False)
    weight_decay = _require_float(config.get("weight_decay", 0.0001), "weight_decay", 0.0, inclusive_min=True)

    return {
        "contract_version": CONTRACT_VERSION,
        "levels": list(LEVELS),
        "device": device,
        "width": width,
        "height": height,
        "channels": channels,
        "label_length": label_length,
        "num_classes": num_classes,
        "alphabet": alphabet,
        "conv_channels": conv_channels,
        "dropout": dropout,
        "invert_foreground": invert_foreground,
        "head_type": head_type,
        "seed": seed,
        "batch_size": batch_size,
        "num_workers": num_workers,
        "epochs": epochs,
        "learning_rate": learning_rate,
        "weight_decay": weight_decay,
    }


def extract_model_spec(normalized: dict[str, Any]) -> dict[str, Any]:
    """Extract architecture-defining fields used to verify checkpoint compatibility."""
    return {
        "contract_version": normalized["contract_version"],
        "width": normalized["width"],
        "height": normalized["height"],
        "channels": normalized["channels"],
        "label_length": normalized["label_length"],
        "num_classes": normalized["num_classes"],
        "alphabet": normalized["alphabet"],
        "conv_channels": list(normalized["conv_channels"]),
        "dropout": normalized["dropout"],
        "invert_foreground": normalized["invert_foreground"],
        "head_type": normalized["head_type"],
    }


class CaptchaCNN(nn.Module):
    """Lightweight CPU-friendly spatial CNN with 5 independent positional classification heads."""

    def __init__(
        self,
        *,
        in_channels: int = 1,
        conv_channels: tuple[int, ...] | list[int] = DEFAULT_CONV_CHANNELS,
        dropout: float = DEFAULT_DROPOUT,
        invert_foreground: bool = True,
        label_length: int = LABEL_LENGTH,
        num_classes: int = len(ALPHABET),
    ) -> None:
        super().__init__()
        self.in_channels = in_channels
        self.invert_foreground = invert_foreground
        self.label_length = label_length
        self.num_classes = num_classes

        layers: list[nn.Module] = []
        prev_ch = in_channels
        for out_ch in conv_channels:
            groups = math.gcd(8, out_ch)
            layers.extend([
                nn.Conv2d(prev_ch, out_ch, kernel_size=3, padding=1, bias=False),
                nn.GroupNorm(groups, out_ch),
                nn.ReLU(inplace=True),
                nn.MaxPool2d(kernel_size=2, stride=2),
            ])
            prev_ch = out_ch

        self.features = nn.Sequential(*layers)
        # 4 MaxPool2d(2,2) stages reduce (64, 160) -> (4, 10)
        flat_dim = prev_ch * 4 * 10
        self.dropout = nn.Dropout(p=dropout)
        self.heads = nn.ModuleList([nn.Linear(flat_dim, num_classes) for _ in range(label_length)])

    def forward(self, x: Tensor) -> Tensor:
        if not isinstance(x, Tensor):
            raise ValueError("Input must be a torch.Tensor")
        if x.ndim != 4 or x.shape[0] < 1 or tuple(x.shape[1:]) != (self.in_channels, IMAGE_SIZE[1], IMAGE_SIZE[0]):
            raise ValueError(
                f"Expected input tensor of shape (N>=1, {self.in_channels}, {IMAGE_SIZE[1]}, {IMAGE_SIZE[0]}), "
                f"got {tuple(x.shape)}"
            )
        inp = (1.0 - x) if self.invert_foreground else x
        feats = self.dropout(self.features(inp).flatten(start_dim=1))
        return torch.stack([head(feats) for head in self.heads], dim=1)


def build_model(config: Config) -> Module:
    """Với cấu hình v1 trả mô hình nhận N×1×64×160 và xuất logits N×5×32.

    Raises ValueError if config violates contract 1.0.0.
    """
    norm = validate_cnn_config(config)
    return CaptchaCNN(
        in_channels=norm["channels"],
        conv_channels=norm["conv_channels"],
        dropout=norm["dropout"],
        invert_foreground=norm["invert_foreground"],
        label_length=norm["label_length"],
        num_classes=norm["num_classes"],
    )
