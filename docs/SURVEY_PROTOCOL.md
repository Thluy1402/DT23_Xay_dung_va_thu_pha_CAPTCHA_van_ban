# Khảo sát dự kiến · Quân điều phối

## Trước khi mời

Áp dụng [hợp đồng v1](DATA_CONTRACT.md). Cả nhóm hỗ trợ mời và kiểm thử. Giải thích mục tiêu so sánh người và máy trong lab, 15 ảnh, dữ liệu sẽ giữ, cách đo thời gian, quyền từ chối, rút lui và thời hạn lưu. Chỉ bắt đầu sau đồng thuận tự nguyện. Từ chối thì kết thúc, không tạo phiên hay lưu thông tin.

## Phiên và quyền riêng tư

1. Tạo participant_id ngẫu nhiên, không lập bảng liên kết danh tính. Một phiên hoàn tất mỗi người. Không lưu tên, số điện thoại, email, IP, câu trả lời tự do trong CSV, log hay ảnh chụp. Chỉ lưu các trường Human đã duyệt.
2. Tối thiểu 10 người, cùng 15 ảnh test trong common.csv đã khóa bằng seed 42 trước khi đo, 5 mỗi mức. Xáo thứ tự riêng từng người. Tính ms từ hiển thị đến gửi. Chặn gửi lại cả khi tải lại trang. Bỏ trống tính sai, lỗi kỹ thuật ghi riêng và không coi là câu trả lời. Lượt thiếu phải được đối soát.
3. Cho phép dừng và rút lui trước khi xác nhận kết thúc bằng nút rút lui. Xóa dữ liệu phiên khỏi bộ nhớ, lưu trữ và bản sao nếu có. Chỉ giữ tổng số rút lui. Thông báo trước rằng sau khi kết thúc và tách danh tính không thể tra cứu theo tên. Mời bổ sung để đủ 10 người hoàn tất và ≥150 lượt hợp lệ.
4. Quân và Lũy được truy cập dữ liệu thô cục bộ trong thư mục hạn chế quyền. Không đưa lên GitHub. Chỉ sao lưu phiên đã chốt vào kho mã hóa cùng quyền, ghi vị trí và hạn xóa. Lưu tới khi chấm điểm xong hoặc hạn đã thông báo trước, xóa cả bản gốc và bản sao khi hết hạn. Chỉ công bố tổng hợp, rà soát nhóm nhỏ có thể nhận diện.

## Báo cáo

Full Test Evaluation dành riêng OCR và CNN trên toàn test. Common Human-Machine Evaluation lọc cùng 15 ID cho cả hai máy, mỗi phương pháp 15 kết quả, không lặp theo người. Thời gian máy gồm tiền xử lý đến dự đoán, không gồm khởi tạo và huấn luyện. Lượt cùng người không độc lập, không coi mẫu nhỏ đại diện toàn bộ người dùng.

Theo từng nhóm, n gồm answered và blank. Accuracy = 100 × số khớp toàn chuỗi / n. Thời gian trung bình = tổng ms / n. Trung vị lấy giá trị giữa hoặc trung bình hai giá trị giữa sau sắp xếp. Mẫu số 0 ghi CHƯA ĐO. Kèm số dự kiến, thiếu, trống, loại và lý do, lỗi kỹ thuật và tỷ lệ theo hợp đồng, số rút lui tổng hợp.

### Mẫu bảng chung

|Mức|Phương pháp|n|Đúng (%)|Trung bình (ms)|Trung vị (ms)|Lỗi kỹ thuật (%)|
|---|---|---|---|---|---|---|
|Low|Human|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|Low|OCR|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|Low|CNN|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|Medium|Human|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|Medium|OCR|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|Medium|CNN|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|High|Human|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|High|OCR|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|High|CNN|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
