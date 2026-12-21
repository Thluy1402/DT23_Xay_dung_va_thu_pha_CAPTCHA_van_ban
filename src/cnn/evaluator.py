"""Module: src/cnn/evaluator.py
Assigned owner: Trâm
Responsibility: Đo CNN
Input: evaluate(manifest: Path, config: Config, checkpoint: Path, run_id: str, output: Path) -> Path
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from pathlib import Path
from src.common.contracts import Config


def evaluate(manifest: Path, config: Config, checkpoint: Path, run_id: str, output: Path) -> Path:
    """Nạp trọng số tương thích và test khóa, trả CSV CNN theo run.

    Dự kiến khi lỗi — RuntimeError, technical_error. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
