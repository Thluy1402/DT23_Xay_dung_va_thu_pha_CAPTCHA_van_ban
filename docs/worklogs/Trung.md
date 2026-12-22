# Worklog – Trung (Module OCR)

- **Dự án:** `DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban`
- **Nhánh:** `feature/trung-ocr`
- **Phạm vi phụ trách:** `config/ocr.json`, `src/ocr/recognizer.py`, `src/ocr/evaluator.py`, `tests/test_ocr.py`, `evidence/ocr/`, `docs/report/04_ocr.md`, `docs/worklogs/Trung.md`, `docs/TEST_PLAN.md`.

## Lịch sử công việc

### 1. Giai đoạn L03 – Thực nghiệm ban đầu (`a6e9a3f`)
- Tự sinh bộ dữ liệu `profile: full` cục bộ và đối chiếu khớp 100% SHA-256 với `evidence/generator/approved/L03/checksums.json`.
- Chạy đánh giá đủ 1.500 ảnh test (0 lỗi kỹ thuật): Low **38.60%** (193/500), Medium **15.00%** (75/500), High **3.60%** (18/500), tổng **19.07%** (286/1500).
- Lưu giữ làm minh chứng lịch sử (`results_a6e9a3f.csv`, `metadata_a6e9a3f.json`).

### 2. Khắc phục review commit `a6e9a3f` (`ocr_20261222_v2`)
- Đồng bộ an toàn nhánh `feature/trung-ocr` với `origin/develop` (không xung đột).
- Tích hợp 5 hàm Common Module: `dataset_identity`, `require_same_dataset`, `resolve_image`, `read_machine`, `validate_table`.
- Bỏ hardcode đường dẫn Tesseract trong `config/ocr.json`, hỗ trợ dò qua `TESSERACT_CMD`, config cục bộ hoặc `PATH`.
- Đo thời gian bằng `time.perf_counter()` sau giải mã PNG vào bộ nhớ, trước chuyển ảnh xám và tiền xử lý.
- Tự động xuất `results.metadata.json` đi kèm CSV và log lỗi kỹ thuật.
- Sửa nhận xét báo cáo `04_ocr.md` (bỏ "độ nghiêng ký tự", chỉ ghi đường nhiễu và chấm nhiễu).
- Chạy kiểm thử đạt **7/7 PASSED** (`1.72s`), lưu `evidence/tests/ocr_pytest_v2.txt` và `results.csv` / `results.metadata.json` làm minh chứng lịch sử (`results_csv_sha256`: `641ed13cbdfe0e0275b2d8c30f4279f676bb819bc245ac5d87e090751f840c1a`).

### 3. Khắc phục blocker `TEAM-REVIEW-02` (`ocr_20261222_v3`)
- **Ràng buộc dữ liệu chặt chẽ:** Kiểm tra SHA-256 thực tế của cả `manifest.csv` và `common.csv` đối chiếu với `dataset_identity("full")` và `L03/checksums.json`, đủ 1.500 ID test và 15 mẫu Common Set trước khi chạy. Chặn hoàn toàn lỗi smoke manifest sửa `split=test` giả danh `full`.
- **Giữ đúng interface:**
  - `recognize(image, config) -> str` (tách riêng helper `recognize_with_timing` dùng nội bộ cho evaluator).
  - `evaluate(manifest, config, run_id, output) -> Path`.
- **An toàn đầu ra & rollback:** Kiểm tra trước cả 3 đường dẫn `CSV`, `metadata.json`, `errors.log` để không ghi đè kết quả cũ; ghi tạm và rollback toàn bộ nếu validation hoặc công bố lỗi.
- **Bổ sung regression test:** Thêm `test_regression_reject_smoke_manifest_masquerading_as_full` vào `tests/test_ocr.py`.
- **Kết quả kiểm thử:** **8/8 PASSED** trong `1.17s` (`evidence/tests/ocr_pytest_v3.txt`).
- **Kết quả Full Evaluation mới:**
  - `run_id`: `ocr_20261222_v3`
  - `results_csv_sha256`: `43c927d71ef284e6634759e9f248140ace68353aaa262b5a25b718a49a522667`
  - Low: 193/500 (38.60%), Medium: 75/500 (15.00%), High: 18/500 (3.60%), tổng: 286/1500 (19.07%), 0 lỗi kỹ thuật.
  - File minh chứng gửi riêng cho Lũy & Quân: `evidence/ocr/results_v3.csv`, `evidence/ocr/results_v3.metadata.json`, `evidence/tests/ocr_pytest_v3.txt`.

## Trạng thái bàn giao
- Đã hoàn tất sửa code, test, tài liệu và đẩy lên `origin/feature/trung-ocr`, sẵn sàng tạo/cập nhật PR vào `develop` để Lũy review và nghiệm thu.