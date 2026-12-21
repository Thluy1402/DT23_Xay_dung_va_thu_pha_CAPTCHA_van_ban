"""Module: src/generator/captcha_generator.py
Assigned owner: Lũy
Responsibility: Sinh ảnh gốc
Input: generate(label: str, config: Config, seed: int) -> Image
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from PIL.Image import Image
from src.common.contracts import Config


def generate(label: str, config: Config, seed: int) -> Image:
    """Từ nhãn hợp lệ và cấu hình tạo nền 160×64 trong bộ nhớ.

    Dự kiến khi lỗi — ValueError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
