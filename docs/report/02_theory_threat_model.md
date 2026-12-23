# Lý thuyết và mối đe dọa

Phụ trách — Trung · IN_PROGRESS

## 1. Môi trường & giới hạn OCR (T01)
- **Engine:** Tesseract-OCR `v5.5.3.20260724` (đường dẫn: `C:\Program Files\Tesseract-OCR\tesseract.EXE`)
- **Ngôn ngữ:** `eng` (có sẵn `eng`, `osd`)
- **Wrapper:** Python `3.11.9`, `pytesseract==0.3.13`, `pillow==13.0.0`
- **Cấu hình (`config/ocr.json`):** `--oem 3 --psm 7 -c tessedit_char_whitelist=ABCDEFGHJKLMNPQRSTUVWXYZ23456789`
- **Khác biệt giữa engine và wrapper:** Tesseract là engine OCR độc lập xử lý ảnh và nhận dạng ký tự; `pytesseract` chỉ là wrapper gọi tiến trình con của Tesseract từ Python, truyền tham số cấu hình và đọc chuỗi đầu ra.
- **Giới hạn OCR:** Nhạy cảm với nhiễu đường thẳng/chấm (đặc biệt mức Medium/High), độ tương phản thấp và ký tự dính nét; không tự hiểu ngữ cảnh CAPTCHA 5 ký tự cố định.

## 2. Mô hình mối đe dọa (Threat Model)
- **Tài sản (Assets):** Tính toàn vẹn của hệ thống thử nghiệm CAPTCHA nội bộ, dữ liệu ảnh tự sinh (`data/captchas/`), nhãn gốc (`manifest.csv`) và tính ẩn danh của khảo sát người dùng.
- **Tác nhân (Actors):** Bộ nhận dạng tự động (OCR/CNN) trong lab cục bộ và người tham gia khảo sát tự nguyện.
- **Giả định & phạm vi:** Chỉ chạy cục bộ trên CAPTCHA tự sinh (3 mức Low/Medium/High, 5 ký tự thuộc 32 ký tự `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`). Cấm thu ảnh công cộng, kết nối website thật hoặc né chống bot.
- **Biện pháp phòng thủ:** Tăng nhiễu đường thẳng và chấm ngẫu nhiên theo 3 mức (Low: 1 đường/20 điểm, Medium: 3/80, High: 5/160), không lộ nhãn cho bộ nhận dạng.

## 3. Công thức & ví dụ tính tay

### Công thức
Chuẩn hóa dự đoán: `strip()` rồi `upper()` (không sửa ký tự gần giống).
- `Accuracy (%) = 100 × (tổng correct) / n` (trong đó `n` là số lượt hợp lệ gồm cả `answered` và `blank`).
- `Error rate (%) = 100 × (số lượt technical_error) / (số lượt dự kiến trong phạm vi)`.

### Ví dụ tính tay
Giả sử một mức có 5 ảnh test:
- 2 ảnh đoán đúng toàn chuỗi (`status=answered, correct=1`)
- 1 ảnh đoán sai (`status=answered, correct=0`)
- 1 ảnh trả rỗng (`status=blank, correct=0`)
- 1 ảnh lỗi kỹ thuật (`status=technical_error`)

Kết quả:
- Số lượt hợp lệ `n = 2 + 1 + 1 = 4`
- `Accuracy = 100 × 2 / 4 = 50.0%`
- `Error rate = 100 × 1 / 5 = 20.0%`