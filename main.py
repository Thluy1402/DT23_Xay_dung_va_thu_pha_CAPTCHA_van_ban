"""Module: main.py
Assigned owner: Lũy
Responsibility: L04B-01, so sánh sơ bộ trên các hiện vật đã khóa
Input: python main.py
Output: văn bản
Development status: L04B-01
AI assistance: Codex generated INIT01 and updated L04A status under Lũy's direction.
"""

import argparse
import sys
from pathlib import Path


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="ĐT23 · So sánh sơ bộ không chạy lại thực nghiệm")
    parser.add_argument("--handoff", type=Path, help="Thư mục bàn giao riêng DT23_HANDOFF")
    parser.add_argument("--output", type=Path, help="Thư mục mới cho báo cáo sơ bộ")
    args = parser.parse_args()
    if args.handoff or args.output:
        if not (args.handoff and args.output):
            parser.error("Cần cả --handoff và --output")
        from src.evaluation.locked import preliminary
        for path in preliminary(args.handoff, args.output):
            print("PRELIMINARY", path)
        return
    print("ĐT23 – Xây dựng và thử phá CAPTCHA văn bản | L04B-01")
    print("Lũy | Generator | SMOKE_AND_FULL_SUPPORTED")
    print("Lũy | Dataset validation | IMPLEMENTED")
    print("Lũy | Common | IMPLEMENTED")
    print("Lũy | Integration | PRELIMINARY")
    print("Trung | OCR | IMPLEMENTED")
    print("Trâm | CNN | IMPLEMENTED")
    print("Quân | UI, Survey, Metrics | IMPLEMENTED")
    print("So sánh: python main.py --handoff ../DT23_HANDOFF --output evidence/comparison/preliminary")
    print("Smoke: python -m src.generator.dataset_builder")
    print("Full: python -m src.generator.dataset_builder --profile full")
    print("Verify: python -m src.generator.dataset_builder --profile full --verify")


if __name__ == "__main__":
    main()
