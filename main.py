"""Module: main.py
Assigned owner: Lũy
Responsibility: Hiển thị trạng thái L02
Input: python main.py
Output: văn bản
Development status: L02
AI assistance: Codex generated INIT01 and updated L02 status under Lũy's direction.
"""

import sys


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("ĐT23 – Xây dựng và thử phá CAPTCHA văn bản | L02")
    print("Lũy | Generator | SMOKE_READY")
    print("Lũy | Common, Integration | NOT_IMPLEMENTED")
    print("Trung | OCR | NOT_IMPLEMENTED")
    print("Trâm | CNN | NOT_IMPLEMENTED")
    print("Quân | UI, Survey, Metrics | NOT_IMPLEMENTED")
    print("Smoke dataset: python -m src.generator.dataset_builder")


if __name__ == "__main__":
    main()
