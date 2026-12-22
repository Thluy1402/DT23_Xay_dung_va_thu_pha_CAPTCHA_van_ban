# Nhật ký công việc · Trung

- **Vai trò:** OCR Developer
- **Nhánh Git:** `feature/trung-ocr`
- **Trạng thái:** COMPLETED (`T01` – `T04`)

## Tiến độ đã thực hiện
- **T01 (Môi trường & lý thuyết):**
  - Cài Git, tạo nhánh `feature/trung-ocr` từ `develop`.
  - Tạo `.venv` Python 3.11.9, cài `torch==2.12.1+cpu` và `requirements.txt` (`pip check` đạt).
  - Xác minh Tesseract-OCR `v5.5.3.20260724` (có `eng`, `osd`) và chạy `scripts/check_environment.py`.
  - Cập nhật `config/ocr.json` và bản thảo `docs/report/02_theory_threat_model.md`.
- **T02 (Hàm recognize & unit test):**
  - Hoàn thiện `src/ocr/recognizer.py` (hàm `recognize`) xử lý thiếu ảnh (`FileNotFoundError`) và ảnh hỏng (`ValueError`).
  - Viết và chạy `tests/test_ocr.py`: `test_tc07 PASSED`, `test_tc08 PASSED`.
- **T03 (Sinh dữ liệu L03 & đo thật 1.500 ảnh test):**
  - Tự sinh bộ dữ liệu chính thức `L03 Full PA1-v1` bằng `src.generator.dataset_builder --profile full` và xác thực `--verify`.
  - Đối chiếu khớp 100% với `evidence/generator/approved/L03/checksums.json`:
    - `dataset_version`: `full-bf488be714c2bb22696d85802644af1c1688f2d41bff5dca41fd498efbc5f24a`
    - `manifest_sha256`: `a0c41c3365af7d1325e94f4402b986c44d9503b12f5ccb24bdbc35273d393998`
    - `common_sha256`: `1909db0a8f2883676a5084c0fd02c029065f85f14bf37a60681666eac35563ae`
  - Chạy `src.ocr.evaluator` đo đủ 1.500 ảnh test (500 ảnh/mức), xuất `evidence/ocr/results.csv` (`run_id: ocr_20261222_215500`, `results_sha256: fbb62c45f6551e7d39c40c4bd964b60be26afa9ae099c04688448e5cc7da1af1`, `technical_error = 0`) và `evidence/ocr/metadata.json`.
  - Kết quả đo theo mức:
    - **Low:** `193/500` đúng (**38.60%**), `blank: 14`, `mean: 98.68 ms`, `median: 93.79 ms`.
    - **Medium:** `75/500` đúng (**15.00%**), `blank: 51`, `mean: 95.62 ms`, `median: 93.61 ms`.
    - **High:** `18/500` đúng (**3.60%**), `blank: 281`, `mean: 93.50 ms`, `median: 91.72 ms`.
- **T04 (Kiểm thử tích hợp & hoàn thiện báo cáo):**
  - Mở khóa và hoàn thiện `test_tc06` trong `tests/test_ocr.py`.
  - Chạy `pytest -v tests/test_ocr.py`: đạt **3/3 PASSED** (`TC06`, `TC07`, `TC08` trong `0.64s`), lưu log tại `evidence/tests/ocr_pytest.txt`.
  - Hoàn thiện báo cáo `docs/report/04_ocr.md` (đầy đủ số liệu, nhận xét và phân tích giới hạn OCR).
  - Bàn giao riêng `evidence/ocr/results.csv` và `evidence/ocr/metadata.json` cho Lũy & Quân (không đưa toàn bộ dự đoán hay đáp án `common.csv` lên GitHub công khai).