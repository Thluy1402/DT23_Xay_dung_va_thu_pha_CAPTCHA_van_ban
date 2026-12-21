"""Module: src/ocr/recognizer.py
Assigned owner: Trung
Responsibility: Thực nghiệm OCR nội bộ
Input: recognize(image: Image, config: Config) -> str
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from PIL.Image import Image
from src.common.contracts import Config


def recognize(image: Image, config: Config) -> str:
    """Nhận ảnh lab đã giải mã và engine sẵn sàng, trả chuỗi thô kể cả rỗng.

    Dự kiến khi lỗi — RuntimeError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
