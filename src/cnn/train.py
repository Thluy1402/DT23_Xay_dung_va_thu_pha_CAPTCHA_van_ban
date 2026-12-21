"""Module: src/cnn/train.py
Assigned owner: Trâm
Responsibility: Huấn luyện cục bộ
Input: train(manifest: Path, config: Config, checkpoint: Path) -> Path
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from pathlib import Path
from src.common.contracts import Config


def train(manifest: Path, config: Config, checkpoint: Path) -> Path:
    """Sau kiểm giao nguồn, học trên train và chọn theo validation, trả đường dẫn trọng số cố định.

    Dự kiến khi lỗi — ValueError, RuntimeError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
