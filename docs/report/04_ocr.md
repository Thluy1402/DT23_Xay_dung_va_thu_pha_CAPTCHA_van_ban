# 04. Đánh giá phương pháp OCR (Tesseract)

## 1. Mục tiêu và phạm vi
Thực hiện đánh giá khả năng nhận dạng CAPTCHA văn bản bằng phương pháp OCR truyền thống (**Tesseract OCR**) trên toàn bộ tập `split=test` chính thức của bộ dữ liệu `DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban` (`profile: full`, 1.500 ảnh chia đều 3 mức `Low`, `Medium`, `High`).

- **Nhánh phát triển:** `feature/trung-ocr`
- **Phiên bản mã nguồn:** Sau khi khắc phục toàn bộ yêu cầu tại review `a6e9a3f` và blocker `TEAM-REVIEW-02`.
- **Interface chuẩn:**
  - `recognize(image, config) -> str`
  - `evaluate(manifest, config, run_id, output) -> Path`

## 2. Cấu hình và môi trường thực nghiệm
- **Môi trường:** Windows 10 x64 (`Windows-10-10.0.26200-SP0`), Python `3.11.9` (`.venv`), `pytesseract==0.3.13`, `pytest==9.2.0`.
- **Engine:** Tesseract OCR `v5.5.3.20260724` (tự động dò qua biến môi trường `TESSERACT_CMD`, cấu hình cục bộ hoặc `PATH`; không hardcode đường dẫn tuyệt đối trong `config/ocr.json`).
- **Tham số OCR (`config/ocr.json`):** `lang=eng`, `oem=3`, `psm=7`, `char_whitelist=ABCDEFGHJKLMNPQRSTUVWXYZ23456789`.
- **Cách đo thời gian (`duration_ms`):** Sử dụng `time.perf_counter()` bắt đầu **sau khi đã giải mã PNG vào bộ nhớ**, **trước bước chuyển ảnh xám và tiền xử lý** (bao gồm thời gian gọi tiến trình con Tesseract).

## 3. Ràng buộc dữ liệu và toàn vẹn (DATA_CONTRACT v1.0.0)
- Sử dụng đầy đủ 5 hàm từ Common Module: `dataset_identity`, `require_same_dataset`, `resolve_image`, `read_machine`, `validate_table`.
- **Chặn dữ liệu giả mạo (`TEAM-REVIEW-02`):** Evaluator kiểm tra trực tiếp SHA-256 của cả `manifest.csv` và `common.csv` thực tế đối chiếu với `dataset_identity("full")` và `evidence/generator/approved/L03/checksums.json`, đồng thời xác minh đủ **1.500 ID test** và **15 mẫu Common Set** trước khi chạy.
- **Ghi an toàn và rollback:** Kiểm tra trước toàn bộ 3 đường dẫn đầu ra (`results_v3.csv`, `results_v3.metadata.json`, `results_v3.errors.log`) để không ghi đè kết quả cũ; ghi qua file tạm và rollback toàn bộ nếu validation hoặc công bố thất bại.
- **Định danh bộ dữ liệu (`full`):**
  - `dataset_version`: `full-bf488be714c2bb22696d85802644af1c1688f2d41bff5dca41fd498efbc5f24a`
  - `manifest.csv` SHA-256: `a0c41c3365af7d1325e94f4402b986c44d9503b12f5ccb24bdbc35273d393998`
  - `common.csv` SHA-256: `1909db0a8f2883676a5084c0fd02c029065f85f14bf37a60681666eac35563ae`

## 4. Kết quả thực nghiệm chính thức (`ocr_20261222_v3`)
- **`run_id`:** `ocr_20261222_v3`
- **`results_csv_sha256`:** `43c927d71ef284e6634759e9f248140ace68353aaa262b5a25b718a49a522667`
- **File minh chứng (gửi riêng ngoài GitHub công khai):** `evidence/ocr/results_v3.csv`, `evidence/ocr/results_v3.metadata.json`, `evidence/tests/ocr_pytest_v3.txt`.

| Mức độ | Tổng số mẫu | Đúng | Blank | Lỗi kỹ thuật | Độ chính xác (%) | Thời gian TB (ms) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Low** | 500 | 193 | 14 | 0 | **38.60%** | 132.19 |
| **Medium** | 500 | 75 | 51 | 0 | **15.00%** | 132.63 |
| **High** | 500 | 18 | 281 | 0 | **3.60%** | 130.57 |
| **Tổng** | **1.500** | **286** | **346** | **0** | **19.07%** | — |

*(Kết quả nhận dạng khớp tuyệt đối với các lượt chạy lịch sử `a6e9a3f` và `ocr_20261222_v2`.)*

## 5. Nhận xét
- Tesseract OCR hoạt động ở mức khá thấp ngay cả trên mức **Low** (38.60%) và sụt giảm mạnh ở **Medium** (15.00%) và **High** (3.60%).
- Nguyên nhân chính là OCR truyền thống không chịu được mật độ đường nhiễu và chấm nhiễu ở mức Medium/High, dẫn tới tỷ lệ trả về rỗng (`blank`) tăng vọt từ 14 mẫu (Low) lên 281 mẫu (High).
- Thời gian xử lý trung bình ổn định khoảng ~130–133 ms/ảnh ở cả 3 mức độ, phần lớn là chi phí gọi tiến trình con Tesseract qua `pytesseract`.

## 6. Kết quả kiểm thử tự động (`tests/test_ocr.py`)
- Kết quả: **8/8 PASSED** (`1.17s`), lưu log tại `evidence/tests/ocr_pytest_v3.txt`.
- Đã tách unit test nhanh bằng fixture khỏi test dữ liệu thật `TC06`, bao gồm:
  - `test_fixture_recognize_outputs` (chuẩn hóa chuỗi đúng, blank, sai độ dài)
  - `test_regression_reject_smoke_manifest_masquerading_as_full` (regression test chặn lỗi smoke manifest sửa `split=test`, thiếu `common.csv` giả danh `full`)
  - `test_tc07` (thiếu file ảnh -> `FileNotFoundError`)
  - `test_tc08` (ảnh hỏng -> `ValueError`)
  - `test_fixture_engine_error` (thiếu engine Tesseract -> `FileNotFoundError`)
  - `test_tc06` (kiểm chứng đầy đủ 1.500 mẫu `split=test`, nhãn `manifest.csv`, `common.csv`, `run_id`, `results_csv_sha256` và quy tắc `blank`/`technical_error`).