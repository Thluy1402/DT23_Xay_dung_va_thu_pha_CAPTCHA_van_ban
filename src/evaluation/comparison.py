"""Module: src/evaluation/comparison.py
Assigned owner: Quân
Responsibility: So sánh ba phương pháp
Input: compare(manifest: Path, common: Path, human: Path, ocr: Path, cnn: Path, sessions: dict[str, str], root: Path) -> tuple[Path, Path]
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from pathlib import Path


def compare(manifest: Path, common: Path, human: Path, ocr: Path, cnn: Path, sessions: dict[str, str], root: Path) -> tuple[Path, Path]:
    """Ghép các bản cùng phiên bản với danh sách phiên, trả full_test.csv và common.csv tổng hợp theo thứ tự.

    Dự kiến khi lỗi — ValueError, OSError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
