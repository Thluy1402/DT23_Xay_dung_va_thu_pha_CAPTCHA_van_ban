from __future__ import annotations

import os
import shutil
import time
from pathlib import Path
from typing import Any

import pytesseract
from PIL import Image, UnidentifiedImageError


def _resolve_tesseract_cmd(config: dict[str, Any] | None = None) -> str:
    """Tìm đường dẫn tesseract theo thứ tự: env TESSERACT_CMD -> config -> PATH."""
    env_cmd = os.environ.get("TESSERACT_CMD", "").strip()
    if env_cmd:
        return env_cmd
    if config:
        cfg_cmd = str(config.get("tesseract_cmd", "")).strip()
        if cfg_cmd:
            return cfg_cmd
    found = shutil.which("tesseract")
    if found:
        return found
    raise FileNotFoundError(
        "Không tìm thấy Tesseract trong PATH hoặc cấu hình TESSERACT_CMD/tesseract_cmd."
    )


def recognize_with_timing(
    image: str | Path | Image.Image,
    config: dict[str, Any] | None = None,
) -> tuple[str, float]:
    """Nhận dạng CAPTCHA và trả về (prediction, duration_ms).

    Đo bằng time.perf_counter() sau khi đã giải mã PNG vào bộ nhớ,
    nhưng TRƯỚC bước chuyển ảnh xám và tiền xử lý (bao gồm thời gian gọi Tesseract).
    """
    cfg = config or {}
    cmd = _resolve_tesseract_cmd(cfg)
    pytesseract.pytesseract.tesseract_cmd = cmd

    if isinstance(image, Image.Image):
        img = image
    else:
        path = Path(image)
        if not path.is_file():
            raise FileNotFoundError(f"Không tìm thấy ảnh: {path}")
        try:
            with Image.open(path) as raw:
                raw.load()
                img = raw.copy()
        except (UnidentifiedImageError, OSError, SyntaxError) as exc:
            raise ValueError(f"Ảnh hỏng hoặc sai định dạng: {path}") from exc

    lang = str(cfg.get("lang", "eng"))
    oem = int(cfg.get("oem", 3))
    psm = int(cfg.get("psm", 7))
    whitelist = str(cfg.get("char_whitelist", "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"))
    tess_config = f"--oem {oem} --psm {psm} -c tessedit_char_whitelist={whitelist}"

    t0 = time.perf_counter()
    gray = img.convert("L")
    raw_text = pytesseract.image_to_string(gray, lang=lang, config=tess_config)
    duration_ms = (time.perf_counter() - t0) * 1000.0

    return raw_text.strip().upper(), duration_ms


def recognize(
    image: str | Path | Image.Image,
    config: dict[str, Any] | None = None,
) -> str:
    """Interface chuẩn theo TEAM-REVIEW-02: recognize(image, config) -> str."""
    prediction, _ = recognize_with_timing(image, config)
    return prediction