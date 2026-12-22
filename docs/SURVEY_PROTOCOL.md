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

## Luồng giao diện đề xuất Q01

Đọc thông tin → từ chối (không ghi) hoặc đồng ý → xác minh bộ ảnh → xáo 15 ID → hiển thị ảnh → gửi (kể cả trống) → lưu một lượt → lặp → xác nhận kết thúc. Trước xác nhận có nút rút lui. Smoke tách khỏi dữ liệu chính thức. Chưa mời người cho tới khi kiểm thử giao diện và quyền riêng tư đạt.

## Q01–Q03 · Hướng dẫn vận hành

```mermaid
flowchart TD
    A[Thông tin và chọn bộ ảnh] -->|Từ chối| B[Kết thúc, không ghi]
    A -->|Đồng ý| C[Xác minh bộ ảnh và xáo thứ tự]
    C --> D[Hiển thị ảnh và bắt đầu đo]
    D -->|Gửi| E[Chấm trong bộ nhớ]
    E -->|Còn ảnh| D
    E -->|Đủ 15| F[Xem thông báo hoàn tất]
    F -->|Xác nhận| G[Ghi một phiên vào CSV]
    D -->|Rút lui| H[Hủy dữ liệu, tăng bộ đếm]
    F -->|Rút lui| H
```

Bản triển khai giữ lượt chưa chốt trong phiên Streamlit. Khi tải lại trình duyệt, phiên mới không nối tiếp phiên cũ. Không tạo bản sao phiên mở. Rút lui chỉ tăng số tổng trong withdrawals.csv của profile tương ứng. Khi ghi thất bại, giữ phiên để thử lại. Kiểm tra lại khóa trên đĩa trong lúc giữ khóa tệp.

Điều phối viên dùng một máy cục bộ, chọn Chính thức sau khi có bộ full đã duyệt và mời từng người một lần. Xác nhận tự nguyện trước khi bắt đầu. Không ghi danh sách tên. Theo dõi số người riêng biệt bằng kiểm đếm trực tiếp, đối chiếu với số phiên đủ, 150 lượt trở lên và ít nhất 50 lượt mỗi mức. Dừng thu nếu lỗi ảnh hoặc sai phiên bản, ghi sự cố riêng không kèm câu nhập hay định danh. Không sử dụng phiên thử để bù phần thiếu.

Mở Thống kê trong cùng profile để rà tổng số. Mỗi results.csv cần results.metadata.json bên cạnh. Chỉ xuất hai bảng và PNG sau khi nhận đủ ba nguồn. Đối chiếu với Trung trước khi công bố. Khi cần kiểm toán phiên mất hết lượt, truyền danh sách mã phiên đã chốt độc lập vào compare. Dashboard tự suy phiên từ CSV nên không phát hiện được phiên mất toàn bộ dòng.

### Kiểm tra trước buổi khảo sát

Mở **Thống kê → Chính thức** trước khi mời người tham gia để ứng dụng xác minh bộ full trên máy chủ. Lần đầu có thể mất vài phút. Kết quả xác minh được giữ trong bộ nhớ tiến trình theo nội dung CSV, metadata, cấu hình, mã bộ sinh và thuộc tính tệp ảnh. Ứng dụng kiểm tra thêm SHA-256 của từng ảnh hiển thị. Khởi động lại Streamlit để buộc kiểm tra toàn bộ khi nghi ngờ tệp ảnh bị can thiệp.

Đề nghị bên chạy OCR và CNN bàn giao cùng lúc CSV và tệp results.metadata.json lấy từ kết quả dataset_identity("full") của chính bộ đã đo. Năm khóa bắt buộc là contract_version, profile, dataset_version, manifest_sha256 và common_sha256. Không suy đoán phiên bản từ tên file. Ghi lại run_id và checksum CSV mỗi lần nhận. Nếu thiếu metadata, dashboard báo nguồn bị bỏ qua và chặn xuất báo cáo ghép.

Từ phiên bản CNN 1eacfaa, ứng dụng cũng nhận metadata có năm khóa định danh nằm trong dataset_identity. Khi đọc dạng này, ứng dụng kiểm tra thêm run_id và results_csv_sha256. Chỉ dùng CSV và metadata đi cùng một lần chạy.
