"""Module: src/cnn/dataset.py
Assigned owner: Trâm
Responsibility: Nạp tập độc lập
Input: load_split(manifest: Path, split: str) -> Dataset[tuple[Tensor, Tensor, str]]
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from pathlib import Path
from torch import Tensor
from torch.utils.data import Dataset


def load_split(manifest: Path, split: str) -> Dataset[tuple[Tensor, Tensor, str]]:
    """Từ một split sạch trả tập các bộ ảnh, nhãn và sample_id.

    Dự kiến khi lỗi — ValueError, OSError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
