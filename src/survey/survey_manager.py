"""Module: src/survey/survey_manager.py
Assigned owner: Quân
Responsibility: Quản lý lượt giải
Input: submit(trial: Row, answer: str, manifest: Path, common: Path) -> Row
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from pathlib import Path
from src.common.contracts import Row


def submit(trial: Row, answer: str, manifest: Path, common: Path) -> Row:
    """Với phiên đồng thuận và lượt thuộc common, chấm trong bộ nhớ và trả dòng Human cho máy chủ.

    Dự kiến khi lỗi — ValueError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
