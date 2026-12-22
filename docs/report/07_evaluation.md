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

Trên 15 ảnh Common, người tham gia trả lời đúng 132/135 lượt (97,78%). Mức High có hai câu trả lời sai và một lượt bỏ trống. CNN theo báo cáo của Trâm đạt 15/15 (100%). Chênh lệch 2,22 điểm phần trăm chỉ mô tả mẫu này. Mỗi ảnh đóng góp chín lượt ở nhóm người và một kết quả CNN.

Thời gian trả lời trung bình là 7,42 giây mỗi ảnh. So với Low, mức High có trung bình cao hơn khoảng 1,01 giây và trung vị cao hơn khoảng 0,61 giây. Mức Medium có trung bình thấp hơn Low khoảng 49 ms. Với năm ảnh mỗi mức, các lượt lặp lại theo phiên và hai môi trường kết nối, chưa thể kết luận nhiễu là nguyên nhân của chênh lệch.

Thời gian người bao gồm độ trễ hiển thị, thao tác và truyền biểu mẫu qua mạng hoặc trên máy cục bộ. Thời gian máy tính từ tiền xử lý đến dự đoán, loại khởi tạo và huấn luyện. Không suy diễn trực tiếp tỷ số hai thời gian thành ưu thế bảo mật. Các lượt cùng người có tương quan, thứ tự ảnh có thể gây học hoặc mỏi mắt. Mẫu nhỏ, tự nguyện và ảnh tự sinh giới hạn khả năng suy rộng ra hệ thống thực.

## Ba phương pháp trong dự án

Human là người nhìn ảnh và nhập chuỗi ký tự. OCR là tên nhóm dùng cho bộ nhận dạng Tesseract do Trung tích hợp. CNN là mạng nơ-ron tích chập do Trâm huấn luyện trên bộ ảnh của dự án. OCR chỉ bài toán nhận dạng ký tự, còn CNN chỉ một kiến trúc mô hình có thể giải bài toán đó. Trong các bảng, hai nhãn này phân biệt hai cách triển khai cụ thể.
