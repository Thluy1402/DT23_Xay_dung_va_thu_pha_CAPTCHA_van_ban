# Checklist nộp bài

- [ ] Chỉ dùng CAPTCHA tự sinh ở Low, Medium, High. Nộp mã sinh ảnh và nhận dạng, bảng tỷ lệ phá theo mức, dữ liệu mẫu và dữ liệu khảo sát đã có đồng ý, đã ẩn danh.
- [ ] Đo Tesseract OCR và CNN đơn giản, so tỷ lệ đúng và thời gian với ít nhất 10 người. Đối chiếu minh chứng về người tham gia riêng với số phiên.
- [ ] src/, config/, tests/, data/, evidence/, main.py và README.txt tái hiện được trên máy sạch
- [ ] Ít nhất 10 ca chuẩn, biên, lỗi và một so sánh trước/sau phòng thủ
- [ ] BaoCao.pdf 10–20 trang không tính phụ lục, đủ chín mục, trích dẫn nhất quán IEEE hoặc APA. Ghép 04 và 05 vào phần cài đặt cùng cấu hình generator và UI.
- [ ] Slide.pdf hoặc Slide.pptx và video_demo.mp4 tối đa 5 phút. Nếu video quá lớn, thay tệp bằng đường dẫn trong README.txt và thử quyền xem.
- [ ] Trình bày 10 phút, vấn đáp 5 phút. Mọi thành viên tham gia. Demo trực tiếp chức năng chính và ít nhất một kịch bản tấn công–phòng thủ trong lab. Chỉ dùng video thay demo khi lỗi môi trường, khi đó giảng viên ghi nhận là demo không trực tiếp.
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

Đã đối chiếu “Danh mục 30 đề tài báo cáo cuối kỳ – An toàn Thông tin (31221010)”, ĐT23 trang 9–10, quy định chung trang 12–15 và rubric trang 15–17. Đề cho phép nhật ký ba tuần hoặc lịch sử Git. Ghi tác giả thực tế ở đầu tệp nguồn, cấu hình hoặc trong docstring phù hợp. Yêu cầu sổ phiên độc lập và verified_people để chạy TC16 chính thức do nhóm đặt ra. Không nộp bảng ánh xạ cá nhân.

Chạy python scripts/check_submission.py --mode scaffold để kiểm khung hoặc --mode final để kiểm hồ sơ. Exit 0 chỉ cho biết đã kiểm kê. PRESENT là hiện diện, MISSING là thiếu, INCOMPLETE là chưa đủ, NOT_APPLICABLE là ngoài chế độ. READY_FOR_MANUAL_REVIEW yêu cầu mở kiểm tra, không xác nhận đã đủ điều kiện nộp.

Lũy rà từng minh chứng, nguồn gốc dữ liệu, số trang, thời lượng, quyền truy cập video, ẩn danh và chạy lại trên bản giải nén. Chọn riêng tệp nộp theo checklist, gồm mẫu an toàn, kết quả tổng hợp, dữ liệu đã ẩn danh được phép bàn giao và trọng số cần thiết đã duyệt. Không sao chép khảo sát thô, bí mật, .git, .venv, cache hay phiếu riêng. Quy tắc Git ignore không phải danh mục nộp. Nén NhomXX_DT23.zip với XX là số nhóm thật.
