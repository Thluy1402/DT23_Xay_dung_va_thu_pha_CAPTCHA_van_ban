# Dàn ý slide

1. Trang bìa
2. Thành viên
3. Bài toán
4. Câu hỏi nghiên cứu
5. Cơ sở lý thuyết
6. Mô hình mối đe dọa
7. Kiến trúc
8. Sinh CAPTCHA
9. OCR
10. CNN
11. Khảo sát
12. Kết quả so sánh
13. Hạn chế
14. Kết luận
15. Phân công

### Nội dung Quân đề xuất

- Luồng khảo sát và quyền riêng tư.
- Full và Common: mẫu số, accuracy, thời gian ms.
- Biểu đồ từ kết quả thật, giới hạn và kết luận sau đo.

## Phần trình bày của Quân · 2 phút 30 giây

### 11 · Một phiên khảo sát diễn ra thế nào? · 40 giây

Đồng ý → 15 ảnh xáo thứ tự → Xác nhận lưu. Rút lui trước khi xác nhận sẽ hủy các lượt đang giữ. Mỗi mức có năm ảnh. Không lưu câu nhập.

**Lời trình bày** — Mỗi người gặp cùng bộ ảnh nhưng thứ tự thay đổi. Đồng hồ chạy từ lúc ứng dụng gửi ảnh đến khi nhận câu trả lời. Bỏ trống là một lựa chọn hợp lệ và được chấm sai.

### 12 · Hai phạm vi so sánh · 50 giây

|Tập|Phương pháp|Đơn vị so sánh|
|---|---|---|
|Full Test|OCR và CNN|Toàn bộ test theo mức|
|Common|Human, OCR và CNN|Cùng 15 ảnh|

**Lời trình bày** — Khi mười người hoàn tất, mỗi mức có 50 lượt người và năm kết quả cho từng máy. Chúng em giữ nguyên từng kết quả máy. Biểu đồ hiển thị tỷ lệ đúng và thời gian, kèm số lượt thiếu trong bảng.

### 13 · Giới hạn dữ liệu · 30 giây

Trên 15 ảnh Common, chín phiên Human có 132/135 lượt đúng, trung bình 7,42 giây mỗi ảnh. CNN theo báo cáo A04 đúng 15/15. Q03 mới đạt 135/150 lượt mục tiêu. Một người trả lời nhiều lần nên các lượt có liên hệ với nhau.

**Hình minh họa** — Mở Thống kê ở chế độ Chính thức và giữ nhãn chế độ trong khung hình. Nguồn ở chương 06.

### 14 · Kết luận · 30 giây

**Lời trình bày** — Quy trình đã tách được dữ liệu chạy thử và dữ liệu chính thức. Để chọn mức nhiễu, nhóm cần kiểm tra xem chênh lệch tỷ lệ đúng giữa người và máy có đi kèm thời gian đọc lâu hơn hay không. Chưa đủ dữ liệu để đề xuất một mức cụ thể.

Khi nhận slide các thành viên, ghép theo thứ tự 1–15, rà phiên bản nguồn cho từng biểu đồ và tập lại theo kịch bản demo.
