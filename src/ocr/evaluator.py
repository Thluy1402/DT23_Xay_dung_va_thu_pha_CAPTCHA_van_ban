"""Module: src/ocr/evaluator.py
Assigned owner: Trung
Responsibility: Đo OCR
Input: evaluate(manifest, config)
Output: CSV OCR
Development status: IN_PROGRESS
AI assistance: Codex generated INIT01 under Lũy's direction.
"""

from __future__ import annotations

import csv
import json
import time
from pathlib import Path
from typing import Any

from PIL import Image, UnidentifiedImageError

from src.ocr.recognizer import recognize

OUTPUT_HEADER = [
    "run_id",
    "sample_id",
    "level",
    "method",
    "prediction",
    "status",
    "correct",
    "duration_ms",
]


def _load_manifest_rows(manifest: str | Path | list[dict[str, Any]]) -> list[dict[str, Any]]:
    if isinstance(manifest, list):
        return manifest
    manifest_path = Path(manifest)
    if not manifest_path.exists():
        raise FileNotFoundError(f"Không tìm thấy manifest: {manifest_path}")
    with manifest_path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def evaluate(
    manifest: str | Path | list[dict[str, Any]],
    config: dict[str, Any] | None = None,
    output_path: str | Path = "evidence/ocr/results.csv",
    run_id: str | None = None,
    split_filter: str = "test",
) -> Path:
    """Đo OCR trên các dòng thuộc split_filter trong manifest và xuất CSV theo DATA_CONTRACT.md."""
    cfg = config or {}
    rows = _load_manifest_rows(manifest)
    effective_run_id = run_id or str(cfg.get("run_id") or f"ocr_{time.strftime('%Y%m%d_%H%M%S')}")

    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    results: list[dict[str, str]] = []

    for row in rows:
        row_split = str(row.get("split", "")).strip().lower()
        if split_filter and row_split and row_split != split_filter.lower():
            continue

        sample_id = str(row.get("sample_id", "")).strip()
        level = str(row.get("level", "")).strip()
        image_path_str = str(row.get("image_path", "")).strip()
        label = str(row.get("label", "")).strip().upper()

        if not sample_id or not image_path_str:
            continue

        image_path = Path(image_path_str)
        try:
            # Nạp ảnh vào bộ nhớ trước khi bắt đầu tính duration_ms
            if not image_path.exists():
                raise FileNotFoundError(f"Không tìm thấy ảnh: {image_path}")
            with Image.open(image_path) as img:
                pil_image = img.convert("L").copy()

            t0 = time.perf_counter()
            raw_pred = recognize(pil_image, cfg)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0

            prediction = str(raw_pred).strip().upper()
            if prediction == "":
                status = "blank"
                correct = "0"
            else:
                status = "answered"
                correct = "1" if prediction == label else "0"

            results.append(
                {
                    "run_id": effective_run_id,
                    "sample_id": sample_id,
                    "level": level,
                    "method": "OCR",
                    "prediction": prediction,
                    "status": status,
                    "correct": correct,
                    "duration_ms": f"{elapsed_ms:.3f}",
                }
            )
        except (FileNotFoundError, UnidentifiedImageError, OSError, ValueError, RuntimeError):
            results.append(
                {
                    "run_id": effective_run_id,
                    "sample_id": sample_id,
                    "level": level,
                    "method": "OCR",
                    "prediction": "",
                    "status": "technical_error",
                    "correct": "",
                    "duration_ms": "",
                }
            )

    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_HEADER)
        writer.writeheader()
        writer.writerows(results)

    return out_path


def main() -> None:
    cfg_path = Path("config/ocr.json")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    manifest_path = Path("data/captchas/manifest.csv")
    if not manifest_path.exists():
        print(f"Chưa tìm thấy {manifest_path} (chờ L03 bàn giao manifest test).")
        return
    out = evaluate(manifest_path, cfg)
    print(f"Đã xuất kết quả OCR tại: {out}")


if __name__ == "__main__":
    main()