"""Module: src/ocr/recognizer.py
Assigned owner: Trung
Responsibility: Thực nghiệm OCR nội bộ
Input: recognize(image, config)
Output: chuỗi
Development status: IN_PROGRESS
AI assistance: Codex generated INIT01 under Lũy's direction.
"""

from pathlib import Path
from typing import Any

from PIL import Image, UnidentifiedImageError
import pytesseract


def recognize(image: Any, config: dict[str, Any] | None = None) -> str:
    """Nhận dạng chuỗi CAPTCHA từ đường dẫn ảnh hoặc đối tượng PIL.Image."""
    cfg = config or {}

    if isinstance(image, (str, Path)):
        image_path = Path(image)
        if not image_path.exists():
            raise FileNotFoundError(f"Không tìm thấy ảnh: {image_path}")
        try:
            with Image.open(image_path) as img:
                pil_image = img.convert("L").copy()
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError(f"Ảnh hỏng hoặc sai định dạng: {image_path}") from exc
    elif isinstance(image, Image.Image):
        pil_image = image.convert("L")
    else:
        raise TypeError("Đầu vào image phải là đường dẫn (str/Path) hoặc PIL.Image.Image")

    tesseract_cmd = cfg.get("tesseract_cmd")
    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = str(tesseract_cmd)

    lang = str(cfg.get("lang", "eng"))
    psm = int(cfg.get("psm", 7))
    oem = int(cfg.get("oem", 3))
    whitelist = cfg.get("char_whitelist", "")

    custom_parts = [f"--oem {oem}", f"--psm {psm}"]
    if whitelist:
        custom_parts.append(f"-c tessedit_char_whitelist={whitelist}")
    custom_config = " ".join(custom_parts)

    raw_text = pytesseract.image_to_string(pil_image, lang=lang, config=custom_config)
    return raw_text.strip().upper()