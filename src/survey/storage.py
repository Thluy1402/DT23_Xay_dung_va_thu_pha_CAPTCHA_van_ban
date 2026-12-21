"""Module: src/survey/storage.py
Assigned owner: Quân
Responsibility: Lưu ẩn danh
Input: save(record: Row, output: Path) -> str, withdraw(session_id: str, output: Path) -> None
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from pathlib import Path
from src.common.contracts import Row


def save(record: Row, output: Path) -> str:
    """Kiểm dòng Human và khóa trên đĩa, ghi đúng một lần rồi trả trial_id.

    Dự kiến khi lỗi — ValueError, OSError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")


def withdraw(session_id: str, output: Path) -> None:
    """Với phiên đang mở, xóa mọi dòng và bản sao của phiên trước khi xác nhận.

    Dự kiến khi lỗi — OSError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
