"""Module: src/generator/noise.py
Assigned owner: Lũy
Responsibility: Áp dụng mức nhiễu
Input: apply_noise(image: Image, level: str, config: Config, seed: int) -> Image
Output: Bản sao có nhiễu theo mức.
Development status: L02 smoke
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces and implemented L02.
"""

from random import Random

from PIL import ImageDraw
from PIL.Image import Image

from src.common.contracts import IMAGE_SIZE, LEVELS, Config
from .captcha_generator import _check


def apply_noise(image: Image, level: str, config: Config, seed: int) -> Image:
    """Draw independent in-frame lines and points on a copy."""
    _check(config, seed)
    if not isinstance(image, Image) or image.size != IMAGE_SIZE or image.mode != "RGB":
        raise ValueError("Expected a 160x64 RGB base")
    if level not in LEVELS:
        raise ValueError("Unknown noise level")
    counts = config["noise"][level]
    result = image.copy()
    draw = ImageDraw.Draw(result)
    rng = Random(seed)
    for _ in range(counts["lines"]):
        start = (0, rng.randrange(image.height))
        end = (image.width - 1, rng.randrange(image.height))
        draw.line([start, end], fill="black", width=1)
    for _ in range(counts["dots"]):
        draw.point((rng.randrange(image.width), rng.randrange(image.height)), fill="black")
    if result.size != IMAGE_SIZE:
        raise ValueError("Noise changed image dimensions")
    return result
