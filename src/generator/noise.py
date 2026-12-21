"""Module: src/generator/noise.py
Assigned owner: Lũy
Responsibility: Áp dụng mức nhiễu
Input: apply_noise(image: Image, level: str, config: Config, seed: int) -> Image
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from PIL.Image import Image
from src.common.contracts import Config


def apply_noise(image: Image, level: str, config: Config, seed: int) -> Image:
    """Từ nền và mức hợp lệ tạo bản nhiễu mới, giữ nguyên nền.

    Dự kiến khi lỗi — ValueError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
