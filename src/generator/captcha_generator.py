"""Module: src/generator/captcha_generator.py
Assigned owner: Lũy
Responsibility: Sinh ảnh gốc
Input: generate(label: str, config: Config, seed: int) -> Image
Output: Ảnh RGB 160×64 chưa thêm nhiễu.
Development status: L02 smoke
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces and implemented L02.
"""

from PIL import ImageDraw, ImageFont
from PIL.Image import Image, new

from src.common.contracts import ALPHABET, IMAGE_SIZE, LABEL_LENGTH, LEVELS, Config


def _check(config: Config, seed: int) -> None:
    if type(seed) is not int or seed < 0 or not isinstance(config, dict):
        raise ValueError("Expected a nonnegative integer seed and config mapping")
    expected = {
        "width": IMAGE_SIZE[0], "height": IMAGE_SIZE[1], "format": "PNG",
        "length": LABEL_LENGTH, "alphabet": ALPHABET, "levels": list(LEVELS),
        "noise": {
            "Low": {"lines": 1, "dots": 20},
            "Medium": {"lines": 3, "dots": 80},
            "High": {"lines": 5, "dots": 160},
        },
    }
    if any(config.get(key) != value for key, value in expected.items()):
        raise ValueError("Invalid CAPTCHA configuration for contract 1.0.0")
    if any(type(config[key]) is not int for key in ("width", "height", "length")):
        raise ValueError("Image dimensions and label length must be integers")
    for params in config["noise"].values():
        if any(type(n) is not int for n in params.values()):
            raise ValueError("Noise counts must be integers")


def _font() -> ImageFont.FreeTypeFont:
    font = ImageFont.load_default(size=30)
    if not isinstance(font, ImageFont.FreeTypeFont) or font.getname() != ("Aileron", "Regular"):
        raise RuntimeError("Expected embedded Aileron Regular in Pillow 13.0.0")
    return font


def generate(label: str, config: Config, seed: int) -> Image:
    """Render centered text. The fixed baseline uses no random base distortion."""
    _check(config, seed)
    if not isinstance(label, str) or len(label) != LABEL_LENGTH or set(label) - set(ALPHABET):
        raise ValueError("Expected five characters from the contract alphabet")
    image = new("RGB", IMAGE_SIZE, "white")
    draw = ImageDraw.Draw(image)
    font = _font()
    left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
    if right - left > image.width or bottom - top > image.height:
        raise ValueError("Label does not fit the frame")
    origin = ((image.width - left - right) // 2, (image.height - top - bottom) // 2)
    draw.text(origin, label, font=font, fill="black")
    return image
