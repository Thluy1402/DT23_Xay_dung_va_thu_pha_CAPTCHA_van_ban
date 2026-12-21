"""Module: src/common/contracts.py
Assigned owner: Lũy
Responsibility: Kiểm tra bản ghi
Input: validate(record: Row, schema: str) -> Row
Output: Theo chữ ký bên dưới, hiện chỉ khai báo.
Development status: NOT_IMPLEMENTED
AI assistance: Codex generated INIT01 under Lũy's direction. Codex drafted L01 interfaces.
"""

from typing import TypeAlias

Config: TypeAlias = dict[str, object]
Row: TypeAlias = dict[str, str]

CONTRACT_VERSION = "1.0.0"
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
LABEL_LENGTH = 5
DEFAULT_SEED = 42
DEFAULT_BATCH_SIZE = 16
DEFAULT_NUM_WORKERS = 0
IMAGE_SIZE = (160, 64)
LEVELS = ("Low", "Medium", "High")
SPLITS = ("train", "validation", "test")
STATUSES = ("answered", "blank", "technical_error")
HEADERS = {
    "manifest": (
        "sample_id",
        "source_id",
        "level",
        "image_path",
        "label",
        "split",
    ),
    "common": (
        "sample_id",
    ),
    "machine": (
        "run_id",
        "sample_id",
        "level",
        "method",
        "prediction",
        "status",
        "correct",
        "duration_ms",
    ),
    "human": (
        "session_id",
        "trial_id",
        "participant_id",
        "sample_id",
        "level",
        "method",
        "status",
        "correct",
        "duration_ms",
    ),
}


def validate(record: Row, schema: str) -> Row:
    """Kiểm một dòng theo tên schema, trả dòng hợp lệ. Bộ đọc kiểm khóa liên dòng.

    Dự kiến khi lỗi — ValueError. Hiện chưa triển khai.
    """
    raise NotImplementedError("NOT_IMPLEMENTED")
