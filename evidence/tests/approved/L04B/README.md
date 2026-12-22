# L04B · Kiểm chứng kết quả và so sánh sơ bộ

V7-01 xảy ra khi reader chỉ xác minh CSV mà chưa kiểm tra đầy đủ bộ OCR. Đường đọc mới yêu cầu trạng thái COMPLETE cho v7, đối chiếu run, dataset, danh sách mẫu test, tên và SHA-256 của các tệp. Khi có lỗi kỹ thuật, log phải khớp các mẫu lỗi. Ngoại lệ v3 chỉ dành cho run đã khóa cùng SHA-256 của CSV và metadata.

Vòng review tiếp theo phát hiện API trực tiếp có thể nhận hai bản metadata mâu thuẫn. Bản sửa dùng CSV và metadata trên đĩa làm căn cứ duy nhất. API từ chối bản sao không khớp ở cả hai chiều. Checksum tự khai của v7 chỉ kiểm tính nhất quán trong bộ.

## Kiểm thử trên Windows, Python 3.11

- [Trước sửa metadata](red.txt) có 31 đạt và 11 lỗi. [Sau sửa](green.txt) cả 42 ca đạt. Hai lượt gồm 41 ca trong tests/test_ocr_bundle.py và một probe độc lập cục bộ. Ca raw_incomplete trong suite tái hiện cùng lỗi.
- [Toàn bộ suite](full.txt) với DT23_FULL_TEST=1 có 241 đạt, 0 lỗi và 2 bỏ qua. Môi trường không tạo được symlink. TC16 chờ đối chiếu độc lập số người. Probe riêng không cộng vào suite.
- [Hai kiểm tra biểu đồ](charts.txt) đối chiếu đơn vị, thứ tự nhóm và giá trị cột với CSV. Log được chuẩn hóa UTF-8 và xuống dòng LF.

## Kết quả sơ bộ

|Phạm vi|Human|OCR|CNN|
|---|---|---|---|
|[Common](common.csv) · [Biểu đồ](common.png)|159/165|1/15|15/15|
|[Full test](full_test.csv) · [Biểu đồ](full_test.png)|Không áp dụng|286/1500|1494/1500|

Common có 15 ảnh, mỗi máy dự đoán một lần mỗi ảnh. Human gồm 11 phiên, 5 sai và 1 trống. Accuracy tính trên lượt hợp lệ kể cả trống. Tỷ lệ lỗi kỹ thuật tính trên lượt dự kiến, bằng 0% ở cả 15 nhóm. Thời gian Human gồm tương tác và có thể gồm độ trễ mạng. OCR gồm gọi Tesseract. CNN loại thời gian nạp trọng số. Không diễn giải ba khoảng này như cùng chi phí suy luận.

[Audit](audit.json) ghi identity, môi trường, chênh lệch High trừ Low trên 500 nguồn máy và SHA-256. Trong sha256, common.csv là danh sách mẫu gốc, results.csv là kết quả CNN. Trong outputs, mỗi cặp ghi kích thước byte và SHA-256 của tệp công khai trong Git, CSV dùng LF. Khi checkout Windows cần chuẩn hóa lại LF để đối chiếu CSV. Chỉ công bố số liệu tổng hợp.
