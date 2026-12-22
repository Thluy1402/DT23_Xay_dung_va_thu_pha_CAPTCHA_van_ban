"""Module: main.py
Assigned owner: Lũy
Responsibility: Hiển thị trạng thái L04A
Input: python main.py
Output: văn bản
Development status: L04A
AI assistance: Codex generated INIT01 and updated L04A status under Lũy's direction.
"""

import sys


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("ĐT23 – Xây dựng và thử phá CAPTCHA văn bản | L04A")
    print("Lũy | Generator | SMOKE_AND_FULL_SUPPORTED")
    print("Lũy | Dataset validation | IMPLEMENTED")
    print("Lũy | Common | IMPLEMENTED")
    print("Lũy | Integration | NOT_IMPLEMENTED")
    print("Trung | OCR | NOT_IMPLEMENTED")
    print("Trâm | CNN | NOT_IMPLEMENTED")
    print("Quân | UI, Survey, Metrics | NOT_IMPLEMENTED")
    print("Smoke: python -m src.generator.dataset_builder")
    print("Full: python -m src.generator.dataset_builder --profile full")
    print("Verify: python -m src.generator.dataset_builder --profile full --verify")


if __name__ == "__main__":
    main()
