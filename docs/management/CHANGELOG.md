# Lịch sử thay đổi

20/12/2026 · INIT01 · Tạo khung Python, tài liệu phân công, phân định trách nhiệm nhóm trưởng, schema đề xuất và kế hoạch TC01–16. Chưa phát hành.

20/12/2026 · INIT02 · Audit chỉ đọc, ghi hồi cứu ngày 21/12. Không thay đổi khung trong INIT02.

21/12/2026 · INIT03 · Tách Full/Common, khóa theo bảng, baseline và nhánh test, kế hoạch 19+2, chính sách dữ liệu, Git và kiểm kê hai chế độ. AUD-007 DEFERRED_TO_ENV01. Chờ nghiệm thu.

21/12/2026 · INIT04 · Bộ khung INIT03 được duyệt về kỹ thuật. Chuẩn hóa tài liệu GitHub và hướng dẫn nộp bài, tách các tệp cục bộ khỏi danh mục kiểm tra bản chia sẻ.

21/12/2026 · ENV01 · Khóa phiên bản Windows x64, xác minh lại trên môi trường sạch và cập nhật hướng dẫn Tesseract theo người dùng. AUD-007 RESOLVED. Chờ nghiệm thu.

21/12/2026 · GIT01 · Nối main cục bộ với lịch sử main hiện có tại ea254e6. Bổ sung quy tắc loại trừ môi trường, wheel, bộ cài OCR, cache và cấu hình PyPI. Chưa commit hoặc push bộ khung.

21/12/2026 · GIT01 · Cấu hình danh tính Git riêng cho bản làm việc của nhóm trưởng. Thành viên dùng danh tính riêng khi clone.

21/12/2026 · GIT02 · Chuẩn bị bản bộ khung dùng chung từ lịch sử main hiện có. Các module chuyên môn vẫn chưa triển khai.

21/12/2026 · L01 · GIT02 đã được nghiệm thu. Đặc tả 1.0.0, ma trận API, kế hoạch kiểm thử và bàn giao smoke đã được Lũy duyệt về thiết kế, chờ nhóm review. Chưa triển khai nghiệp vụ.

21/12/2026 · TEAM01 · Tách bước kiểm tra PR trước merge và tự tạo nhánh sau merge. Bổ sung hướng dẫn từng máy, bảng theo dõi và checklist cá nhân.

21/12/2026 · L02 · Generator Pillow, ba mức nhiễu, builder giới hạn smoke, metadata SHA-256 và kiểm thử trong thư mục tạm. Chưa tạo full hoặc fallback.

22/12/2026 · L02 · Chỉ công bố smoke sau khi ghi xong, kiểm kiểu số nguyên, bổ sung hồi quy và hướng dẫn checksum.

22/12/2026 · L02 · main.py hiển thị SMOKE_READY và lệnh sinh dữ liệu. Bổ sung ảnh đối chiếu và log kiểm thử đã duyệt trong evidence.

22/12/2026 · L03 · Mở rộng builder cho full, khóa từng profile, kiểm tra trước khi công bố, bổ sung --verify và test hồi quy. Giữ hai CSV chính thức ngoài Git. Không đổi hợp đồng 1.0.0.

22/12/2026 · Review L03 · Đồng bộ trạng thái hiển thị, thêm kiểm thử khóa liên tiến trình, gián đoạn và split sai, bổ sung hướng dẫn phục hồi. Chưa đổi phương pháp hoặc tạo lại full.

22/12/2026 · L03-FINAL · Áp dụng PA1-v1, cập nhật validator, khóa, phục hồi, test và bàn giao. Đã chuyển riêng bốn thành phần full sau đối chiếu. Bảo toàn bản trước và smoke. Schema 1.0.0.

22/12/2026 · L03-GIT · Bàn giao full PA1-v1 đã nghiệm thu và sáu minh chứng nhỏ đã kiểm tra. Dữ liệu và bản lịch sử chỉ lưu cục bộ.

L04A · Triển khai kiểm dòng, bảng, đường dẫn PNG và định danh. Giữ schema 1.0.0 và PA1-v1. Thêm kiểm thử Common và thay placeholder TC05 bằng kiểm thử thực thi.

L04A-REVIEW · Chặn bảng tham chiếu và báo cáo rỗng, bổ sung kiểm thử và tách trạng thái Common khỏi Integration trong main.py.

L04A-GIT · Chốt Summary PA1, giữ schema 1.0.0 và chính sách dữ liệu PA1-v1. Bổ sung test tỷ lệ 2/3 và minh chứng Common đã duyệt.

L04B-01 · Dùng chung bước xác minh OCR cho dashboard và bảng so sánh. Thêm lệnh tạo hai bảng sơ bộ cùng biểu đồ từ bộ bàn giao đã khóa. Giữ nguyên schema 1.0.0 và dữ liệu PA1-v1.

L04B-FIX-02 · Reader OCR đối chiếu bản sao do bên gọi cung cấp với CSV và metadata trên đĩa trước khi chấp nhận. Giữ chữ ký API và quy tắc v3.
