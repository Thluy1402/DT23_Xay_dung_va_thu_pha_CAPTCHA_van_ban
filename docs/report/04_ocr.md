# Cài đặt và thực nghiệm OCR

Phụ trách — Trung · COMPLETED

## 1. Môi trường và phiên bản
- **Hệ điều hành:** Windows 10/11 (x64)
- **Python:** 3.11.9 (môi trường ảo `.venv`)
- **OCR Engine:** Tesseract-OCR `v5.5.3.20260724` (`C:\Program Files\Tesseract-OCR\tesseract.EXE`)
- **Ngôn ngữ cài sẵn:** `eng`, `osd`
- **Thư viện Python:** `pytesseract==0.3.13`, `pillow==13.0.0`, `pytest==9.2.0`

## 2. Cấu hình OCR (`config/ocr.json`)
- `engine`: `tesseract`
- `lang`: `eng`
- `oem`: `3` (mặc định của Tesseract)
- `psm`: `7` (chế độ đọc 1 dòng văn bản — phù hợp CAPTCHA 5 ký tự)
- `char_whitelist`: `ABCDEFGHJKLMNPQRSTUVWXYZ23456789` (32 ký tự theo `DATA_CONTRACT.md`)

## 3. Quy trình thực nghiệm và chấm điểm
- **Đầu vào:** Đọc các dòng có `split=test` trong `data/captchas/manifest.csv`. Không truyền nhãn `label` cho hàm `recognize`.
- **Tiền xử lý & đo thời gian:** Ảnh được nạp vào bộ nhớ và chuyển sang ảnh xám (`L`) trước khi bắt đầu bấm đồng hồ đơn điệu (`time.perf_counter()`). `duration_ms` tính bằng millisecond (ms) từ lúc ảnh đã nạp đến khi có chuỗi dự đoán (không cộng thời gian khởi tạo).
- **Chuẩn hóa dự đoán:** Chỉ `strip()` và `upper()`, không sửa ký tự gần giống.
- **Trạng thái ghi nhận:**
  - `answered`: chuỗi có nội dung; `correct=1` nếu khớp toàn chuỗi 5 ký tự, ngược lại `0`.
  - `blank`: chuỗi rỗng sau chuẩn hóa; `correct=0`, vẫn thuộc mẫu số tính accuracy.
  - `technical_error`: lỗi thiếu ảnh hoặc ảnh hỏng; để trống `prediction`, `correct`, `duration_ms`.
- **Lệnh chạy thực nghiệm:** `.\.venv\Scripts\python.exe -X utf8 -m src.ocr.evaluator`
- **Đầu ra:** `evidence/ocr/results.csv` và `evidence/ocr/metadata.json`

## 4. Kết quả thực nghiệm trên tập L03 Full (1.500 ảnh test)
- **Dataset version:** `full-bf488be714c2bb22696d85802644af1c1688f2d41bff5dca41fd498efbc5f24a`
- **Run ID:** `ocr_20261222_215500` | **Method:** `OCR`
- **Cấu hình:** Tesseract `v5.5.3.20260724` (`--oem 3 --psm 7`), whitelist 32 ký tự theo `DATA_CONTRACT v1.0.0`.
- **SHA-256 `results.csv`:** `fbb62c45f6551e7d39c40c4bd964b60be26afa9ae099c04688448e5cc7da1af1`
- **Kiểm thử tự động:** `pytest -v tests/test_ocr.py` đạt **3/3 PASSED** (`TC06`, `TC07`, `TC08` — log lưu tại `evidence/tests/ocr_pytest.txt`).

| Mức độ | Tổng | Hợp lệ | Đúng | Sai | Rỗng (`blank`) | Lỗi kỹ thuật | Accuracy (%) | Mean (ms) | Median (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Low | 500 | 500 | 193 | 293 | 14 | 0 | **38.60%** | 98.68 | 93.79 |
| Medium | 500 | 500 | 75 | 374 | 51 | 0 | **15.00%** | 95.62 | 93.61 |
| High | 500 | 500 | 18 | 201 | 281 | 0 | **3.60%** | 93.50 | 91.72 |

**Nhận xét:**
- Khi độ khó tăng từ **Low → Medium → High**, độ chính xác của Tesseract OCR giảm mạnh từ **38.60%** xuống **15.00%** và chỉ còn **3.60%**.
- Số lượng dự đoán rỗng (`blank`) tăng đột biến từ **14** (2.8%) ở mức Low lên **51** (10.2%) ở mức Medium và **281** (56.2%) ở mức High — vẫn được giữ trong mẫu số `n = 500` theo `DATA_CONTRACT v1.0.0`.
- Không ghi nhận lỗi kỹ thuật (`technical_error = 0`); thời gian xử lý ổn định khoảng **91.7–98.7 ms/ảnh**.

## 5. Phân tích lỗi và giới hạn
- **Suy giảm mạnh do nhiễu và biến dạng:** Tesseract là OCR truyền thống được huấn luyện cho văn bản sạch, không chịu được mật độ đường nhiễu, chấm nhiễu và độ nghiêng ký tự ở mức Medium/High, dẫn đến tỷ lệ đoán sai và bỏ trống tăng cao.
- **Hiện tượng trả rỗng (`blank`) chiếm đa số ở mức High:** Hơn một nửa số ảnh mức High (`281/500`, tương đương `56.2%`) bị Tesseract trả chuỗi rỗng do không tách được dòng văn bản hợp lệ.
- **Không tận dụng được ràng buộc độ dài:** Tesseract hoạt động độc lập theo ký tự/dòng và không biết trước rằng CAPTCHA luôn có cố định 5 ký tự, nên dễ xuất ra chuỗi thừa/thiếu ký tự khi gặp nét đứt hoặc dính nét.
- **Chi phí thời gian gọi tiến trình con:** Do `pytesseract` gọi thực thi `tesseract.EXE` qua tiến trình con cho từng ảnh nên thời gian trung bình (~94–99 ms/ảnh) cao hơn so với mô hình CNN chạy trực tiếp trong bộ nhớ.