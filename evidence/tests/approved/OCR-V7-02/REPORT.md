# OCR V7-02 · Công bố kết quả trên Windows

Bản sửa bổ sung kiểm tra CloseHandle, bảo toàn ngoại lệ gốc và ghi nhận lỗi khi phục hồi. Metadata được giữ ở chế độ xóa khi đóng cho tới khi các tệp trước đã đóng thành công. Nếu một lần đóng không xác nhận được, hàm báo lỗi và không thử đóng lại giá trị handle có thể đã được cấp lại.

## Kiểm thử

Windows NTFS, Python 3.11.0. Các log OCR trích nguyên dòng kết quả và tổng kết pytest, bỏ thông tin máy và traceback. Các lệnh chạy từ thư mục gốc từng bản kiểm thử.

- `python -m pytest -p no:cacheprovider --tb=short tests/test_ocr.py -k v702 -v`. Cùng 9 ca mới trên [mã gốc 17a1f71](regression-before.txt) có 7 lỗi, 2 đạt. [Sau sửa](regression-after.txt) cả 9 đạt.
- `python -m pytest -p no:cacheprovider --tb=short tests/test_ocr.py -v`. [Trước commit](ocr-pytest.txt) đạt 27/27, gồm hai ca tranh chấp đa tiến trình.
- `python -m pytest -p no:cacheprovider --tb=short tests -q -rs`. [Bản ghép thử](integration-pytest.txt) từ develop 9a6e398 với CNN 132bcef, Survey/Evaluation e87079e và OCR đã sửa đạt 197, bỏ qua 3. Các ca bỏ qua là symlink Windows, full roundtrip và TC16.

Kiểm thử sử dụng handle thật. Các lỗi đóng, đặt cờ xóa và ngắt giữa chừng được mô phỏng có kiểm soát. Khi hệ điều hành từ chối phục hồi, một số tệp có thể còn lại. Cần kiểm tra lỗi và tính toàn vẹn cả bộ trước khi sử dụng. Không bảo đảm phục hồi khi mất điện.

[SHA-256 của hiện vật OCR v3](checksums.json) được đối chiếu trước và sau. Không chạy lại thực nghiệm.

Lũy hỗ trợ sửa lỗi và bổ sung kiểm thử cho module OCR của Trung với sự hỗ trợ của Codex. Giữ nguyên ghi nhận tác giả các phần mã gốc.
