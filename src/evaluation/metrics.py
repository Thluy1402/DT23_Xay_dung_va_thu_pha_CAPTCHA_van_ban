"""Module: src/evaluation/metrics.py
Assigned owner: Quân
Responsibility: Tính chỉ số
Input: summarize(records: list[Row], method: str, level: str, expected: int, excluded: int) -> Row
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from src.common.contracts import Row


def summarize(records: list[Row], method: str, level: str, expected: int, excluded: int) -> Row:
    """Nhận một nhóm đã đối soát và số đếm không âm, trả một dòng tổng hợp kể cả nhóm rỗng.

    Dự kiến khi lỗi — ValueError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
