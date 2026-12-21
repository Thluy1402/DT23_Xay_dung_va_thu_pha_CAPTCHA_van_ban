# Kế hoạch tích hợp

1. Lũy quản lý schema và API tại L01. Bàn giao smoke ngày 06 tại L02 để Trung, Trâm và Quân kiểm giao tiếp trước ngày 09. Không trộn smoke với số liệu.
2. L03 khóa manifest và 15 ID chung. Mọi bên kiểm đúng phiên bản và từng khóa theo hợp đồng. sample_id được lặp giữa các run, phương pháp và người, không từ chối ID lặp hợp lệ. Trả PR kèm lý do nếu sai khóa ngoại, đơn vị hoặc khóa duy nhất của bảng.
3. L04 kiểm API bằng smoke. Trung giao T03, Trâm A04, Quân Q03. Quân tính riêng Full Test Evaluation và Common Human-Machine Evaluation, Trung đối chiếu tại Q04/T04.
4. L05 kiểm biên bản, hai bảng, TC01–16 và lỗi chặn. Lũy điều phối nhập main sau review, kiểm thử và nghiệm thu. Chủ module xác nhận trước khi tích hợp.

[Hợp đồng và header duy nhất](../DATA_CONTRACT.md) · [Trạng thái](TASK_TRACKER.md)

## Phát triển song song

Sau khi duyệt [API L01](../ARCHITECTURE.md), Lũy chuẩn bị L02, Trung kiểm engine T01, Trâm thiết kế tensor A01 và Quân thiết kế đồng thuận Q01 độc lập. Ngày 06 giao smoke cùng SHA-256 và phiên bản. Đến ngày 08 Trung kiểm đọc ảnh, Trâm kiểm split và Quân kiểm 15 ID. Mỗi bên trả lệnh, phiên bản, số dòng và lỗi. Lũy xử lý sai lệch trước L03. Không đợi bộ full để làm T02, A02, Q02.

Sau L03, chạy song song T03, A03–A04 và Q03. Chỉ ghép Q04 khi đã đối soát đầu vào cùng bản và tách dữ liệu thử. PR L01 cần cả bốn người xác nhận header, khóa, Full/Common và ms.
