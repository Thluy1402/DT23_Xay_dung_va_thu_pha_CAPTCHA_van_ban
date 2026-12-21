"""Module: src/cnn/model.py
Assigned owner: Trâm
Responsibility: Định nghĩa CNN
Input: build_model(config: Config) -> Module
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from torch.nn import Module
from src.common.contracts import Config


def build_model(config: Config) -> Module:
    """Với cấu hình v1 trả mô hình nhận N×1×64×160 và xuất logits N×5×32.

    Dự kiến khi lỗi — ValueError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
