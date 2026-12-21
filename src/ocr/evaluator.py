"""Module: src/ocr/evaluator.py
Assigned owner: Trung
Responsibility: Đo OCR
Input: evaluate(manifest: Path, config: Config, run_id: str, output: Path) -> Path
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from pathlib import Path
from src.common.contracts import Config


def evaluate(manifest: Path, config: Config, run_id: str, output: Path) -> Path:
    """Đọc test đã khóa, nạp ảnh trước đo, trả CSV OCR theo run.

    Dự kiến khi lỗi — FileNotFoundError, OSError, technical_error. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
