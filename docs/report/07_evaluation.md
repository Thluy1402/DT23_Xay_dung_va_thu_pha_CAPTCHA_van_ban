# 07 · Đánh giá khả năng đọc CAPTCHA

**Trần Thế Quân · DT23**

Câu hỏi nghiên cứu là mức nhiễu nào làm giảm tỷ lệ nhận dạng của máy trong khi người tham gia vẫn đọc được ảnh với thời gian chấp nhận được. Nhóm cần đọc đồng thời tỷ lệ đúng, thời gian và số lượt bị thiếu.

## Cách so sánh

- Full Test đo OCR và CNN trên toàn bộ ảnh test. Sáu nhóm cho biết kết quả của từng máy theo ba mức nhiễu.
- Common dùng cùng 15 ID đã khóa, năm ảnh mỗi mức, tạo chín nhóm Human, OCR và CNN. Mỗi máy đóng góp năm kết quả mỗi mức dù có bao nhiêu người tham gia. Với mười phiên đủ, Human có 50 lượt mỗi mức.
- Mỗi tệp máy chỉ dùng một run. Đối chiếu profile, phiên bản và checksum trước khi nối. Tệp sai cấu trúc bị chặn để rà soát. Không tự gán dòng lỗi cho một vị trí thiếu.

Với n = answered + blank, độ chính xác là 100 × số lượt đúng toàn chuỗi / n. Chuỗi được cắt khoảng trắng hai đầu và chuyển sang chữ hoa. Bỏ trống tính sai. Trung bình bằng tổng ms hợp lệ chia n. Trung vị là thời gian giữa dãy đã sắp xếp hoặc trung bình hai phần tử giữa. Mẫu số bằng 0 hiển thị CHƯA ĐO.

Mỗi vị trí có một kết quả cuối. Lượt hợp lệ thay thế lỗi kỹ thuật trước đó. Tỷ lệ lỗi kỹ thuật bằng 100 × số vị trí còn lỗi / số dự kiến. Tổng hợp phải thỏa dự kiến = hợp lệ + thiếu + lỗi kỹ thuật + loại. Khi loại dữ liệu, ghi lý do riêng trước khi công bố.

## Diễn giải và kết luận

Theo [bảng CNN trong chương 06](06_testing_results.md), kết quả trên 15 ảnh Common không phản ánh sáu lỗi xuất hiện trên toàn bộ tập test. Tỷ lệ đúng CNN giảm từ 100% ở Low xuống 99% ở High trên Full Test. Chênh lệch một điểm phần trăm này chỉ mô tả lần chạy của Trâm. Chưa có kết quả OCR trên cùng bộ ảnh.

Trên 15 ảnh Common, hai phiên Human có tổng cộng 30/30 lượt đúng. CNN theo báo cáo của Trâm đạt 15/15. Tỷ lệ đúng cùng đạt 100% trên mẫu này, nhưng hai phiên chưa đủ để kết luận hai phương pháp có độ chính xác tương đương. Mỗi kết quả máy chỉ tính một lần.

Mỗi lượt Human mất trung bình 6,78 giây. Từ Low lên High, trung bình tăng 2.224,8 ms trong khi trung vị chỉ tăng 656,5 ms. Chênh lệch này cho thấy một số lượt kéo dài ảnh hưởng đến trung bình. Mỗi mức mới có 10 lượt trên năm ảnh nên chưa thể quy toàn bộ khác biệt cho nhiễu.

Thời gian người bao gồm độ trễ hiển thị, thao tác và truyền biểu mẫu cục bộ. Thời gian máy tính từ tiền xử lý đến dự đoán, loại khởi tạo và huấn luyện. Không suy diễn trực tiếp tỷ số hai thời gian thành ưu thế bảo mật. Các lượt cùng người có tương quan, thứ tự ảnh có thể gây học hoặc mỏi mắt. Mẫu nhỏ, tự nguyện và ảnh tự sinh giới hạn khả năng suy rộng ra hệ thống thực.

## Ba phương pháp trong dự án

Human là người nhìn ảnh và nhập chuỗi ký tự. OCR là tên nhóm dùng cho bộ nhận dạng Tesseract do Trung tích hợp. CNN là mạng nơ-ron tích chập do Trâm huấn luyện trên bộ ảnh của dự án. OCR chỉ bài toán nhận dạng ký tự, còn CNN chỉ một kiến trúc mô hình có thể giải bài toán đó. Trong các bảng, hai nhãn này phân biệt hai cách triển khai cụ thể.
