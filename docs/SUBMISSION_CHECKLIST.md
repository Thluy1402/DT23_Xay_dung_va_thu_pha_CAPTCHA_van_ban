# Checklist nộp bài

- [ ] Sinh Low, Medium, High và bàn giao dữ liệu mẫu nội bộ
- [ ] Đo Tesseract OCR và CNN đơn giản, so tỷ lệ đúng và thời gian từng mức với ít nhất 10 người, lưu dữ liệu ẩn danh
- [ ] src/, config/, tests/, data/, evidence/, main.py và README.txt tái hiện được trên máy sạch
- [ ] Ít nhất 10 ca chuẩn, biên, lỗi và một so sánh trước/sau phòng thủ
- [ ] BaoCao.pdf 10–20 trang không tính phụ lục, đủ chín mục, IEEE. Ghép 04 và 05 vào phần cài đặt cùng cấu hình generator và UI
- [ ] Slide.pdf hoặc Slide.pptx, video_demo.mp4 tối đa 5 phút hoặc liên kết README.txt
- [ ] Phân công, tệp/hàm/lớp, tỷ lệ thật, chữ ký, nhật ký 3 tuần hoặc Git và [khai báo AI](AI_USAGE.md) kèm bản tóm tắt trong README.txt
- [ ] Phiếu đồng đẳng 1–5 nộp riêng cho giảng viên

|Tiêu chí|Điểm|Minh chứng cần có|
|---|---|---|
|Kết quả chương trình|3,0|main.py, src/, bảng đúng và ms theo mức|
|Lý thuyết và mô hình đe dọa|1,5|02_theory_threat_model, 05_cnn|
|Chất lượng mã và an toàn|1,0|PR, REVIEW_LOG, DATA_CONTRACT|
|Kiểm thử và minh chứng|1,0|TEST_PLAN, evidence/tests/|
|Báo cáo|1,5|BaoCao.pdf|
|Thuyết trình và demo|1,0|Slide, video và DEMO_SCRIPT|
|Đóng góp và vấn đáp|1,0|CONTRIBUTION_CONFIRMATION, worklogs, PR|
|Tổng|10||

Chưa có đề gốc của giảng viên trong workspace. Lũy cần đối chiếu yêu cầu và rubric khi nhận bản chính thức. Baseline kỹ thuật do nhóm chọn.

Chạy python scripts/check_submission.py --mode scaffold để kiểm khung hoặc --mode final để kiểm hồ sơ. Exit 0 chỉ cho biết đã kiểm kê. PRESENT là hiện diện, MISSING là thiếu, INCOMPLETE là chưa đủ, NOT_APPLICABLE là ngoài chế độ. READY_FOR_MANUAL_REVIEW yêu cầu mở kiểm tra, không xác nhận đã đủ điều kiện nộp.

Lũy đối chiếu bản gốc giảng viên khi có, rà từng minh chứng, nguồn gốc dữ liệu, số trang, thời lượng, quyền truy cập video, ẩn danh và chạy lại trên bản giải nén. Chọn riêng tệp nộp theo checklist, gồm mẫu an toàn, kết quả tổng hợp, dữ liệu đã ẩn danh được phép bàn giao và trọng số cần thiết đã duyệt. Không sao chép khảo sát thô, bí mật, .git, .venv, cache hay phiếu riêng. .gitignore không phải danh mục nộp. Nén NhomXX_DT23.zip với XX là số nhóm thật.
