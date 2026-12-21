# Dữ liệu lab và tái hiện

Theo [hợp đồng](../docs/DATA_CONTRACT.md), chỉ dùng ảnh tự sinh cục bộ. Không lấy dữ liệu từ website. Không lưu thông tin nhận dạng. [Quyền riêng tư](../docs/SURVEY_PROTOCOL.md) áp dụng cả cho bản sao.

1. Lũy chốt mã phiên bản, commit generator, lệnh thực tế, Python, Pillow, tệp phông và cấu hình kèm seed, thứ tự nguồn, thuật toán chia và chọn mẫu. Chưa có lệnh sinh thực tế ở INIT03.
2. Lưu manifest.csv và common.csv sau rà soát, kèm SHA-256 của chúng và danh sách đường dẫn ảnh cùng SHA-256 từng ảnh theo thứ tự cố định. Ghi các thông tin này vào biên bản phiên bản. Mọi thay đổi tạo phiên bản mới.
3. Dựng lại trong thư mục sạch bằng đúng phiên bản, tài nguyên và lệnh đã ghi. Đối chiếu mã băm, số lượng từng split/mức và giao nguồn. Dừng nếu lệch. Giữ trọng số và kết quả khảo sát gốc trong kho cục bộ hạn chế quyền theo thời hạn đã thông báo. Không tái tạo khảo sát bằng dữ liệu giả.

Git chỉ nhận mã, cấu hình, script, tài liệu, metadata và manifest đã duyệt, mẫu an toàn trong data/captchas/approved/, thống kê ẩn danh và minh chứng đã kiểm tra trong thư mục approved của từng nhóm evidence. Không đưa dữ liệu thô, dataset lớn, trọng số chưa duyệt, bí mật, tệp cá nhân hoặc bản sao lưu lên GitHub. .gitignore không phát hiện bí mật nhúng trong nội dung. Kiểm tra từng diff trước khi stage và trước khi commit. Hồ sơ nộp chọn riêng theo [checklist](../docs/SUBMISSION_CHECKLIST.md).
