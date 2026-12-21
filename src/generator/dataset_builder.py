"""Module: src/generator/dataset_builder.py
Assigned owner: Lũy
Responsibility: Lập danh mục ảnh
Input: build_dataset(config: Config, profile: str, root: Path) -> tuple[Path, Path]
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from pathlib import Path
from src.common.contracts import Config


def build_dataset(config: Config, profile: str, root: Path) -> tuple[Path, Path]:
    """Dùng thư mục chưa có sản phẩm và profile đã duyệt, ghi PNG rồi trả manifest và common cùng phiên bản.

    Dự kiến khi lỗi — ValueError, FileExistsError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
