# Kế hoạch ba tuần

Xem trạng thái và hạn chính thức trong [TASK_TRACKER](management/TASK_TRACKER.md).

Ngày 01 là ngày bắt đầu dự án, chưa có ngày nộp chính thức. Kế hoạch giả định 21 ngày liên tiếp. Chốt bản nộp nội bộ ngày 19, dành ngày 20–21 để sửa lỗi và chạy lại. Nếu lịch thực tế ngắn hơn, Lũy điều chỉnh trước khi giao việc.

|Tuần|Lũy|Trung|Trâm|Quân|
|---|---|---|---|---|
|1 · 01–07|Chốt hợp đồng ngày 03, chia bộ smoke riêng ngày 06|Môi trường và OCR|Thiết kế, phương án CPU|Giao diện, đồng thuận|
|2 · 08–14|Nhận phản hồi smoke ngày 08, khóa dữ liệu ngày 09, nối API ngày 13|Đo OCR trước ngày 13|Học và đo trước ngày 14|Khảo sát xong ngày 13|
|3 · 15–21|Tích hợp ngày 17, đóng gói ngày 19, hai ngày dự phòng|Kiểm chứng, công thức, nguồn, slide|Biểu đồ, chương và slide CNN|Hai bảng ngày 16, ghép slide và demo ngày 18|

Mỗi người tự viết chương, slide và nhật ký của mình. Lũy cung cấp phần kiến trúc và generator. Gửi nội dung cho Quân trước hết ngày 16. Trung và Quân kiểm tra chéo song song ngày 15–16, Lũy kiểm biên bản tại L05. Cả nhóm hỗ trợ khảo sát, kiểm thử và demo. 25% mỗi người là dự kiến.

|Mã|Phụ trách|Hạn|Phụ thuộc|Đầu vào|Các bước|Tệp chính|Đầu ra|Nghiệm thu|
|---|---|---|---|---|---|---|---|---|
|INIT01|Lũy|Ngày 01|-|Yêu cầu ĐT23|Dựng khung, đối chiếu cây và chạy main|README.md, docs/, scripts/|Khung và hướng dẫn|Lũy nghiệm thu sau kiểm tra cú pháp và phân công|
|L01|Lũy|Ngày 03|INIT01|Yêu cầu ba mức|Duyệt schema, khóa, seed, tài nguyên và quy mô cùng nhóm|config/captcha.json, src/common/, docs/DATA_CONTRACT.md|Hợp đồng v1|Bốn người xác nhận header, khóa, hai phạm vi và ms trong PR|
|L02|Lũy|Ngày 06|L01|Cấu hình đã duyệt|Sinh ba mức và bàn giao bộ smoke riêng ngày 06|src/generator/, tests/test_generator.py, data/captchas/|Generator và smoke|TC01–04 đạt, 50 nguồn × 3, ba bên đọc được|
|L03|Lũy|Ngày 09|L02|Ảnh lab|Khóa manifest, common.csv, phiên bản và checksum trước đo|src/generator/dataset_builder.py, data/captchas/|Ảnh, manifest và 15 ID|TC05 đạt, không giao nguồn, đủ 5 ID test mỗi mức|
|L04|Lũy|Ngày 13|L03,T02,A02,Q02|API đã review|Nối API đã duyệt bằng smoke, kiểm đường dẫn và import|main.py, requirements.txt, tests/test_integration.py|Bản develop thử|Đọc đúng schema, không chạy khi import. Đo đầy đủ tại L05|
|L05|Lũy|Ngày 17|L04,T03,A04,Q04|Ba bảng đo|Chạy TC16, so log và trả lỗi cho chủ module|tests/test_integration.py, evidence/tests/|Biên bản tích hợp|Có kết quả thật TC01–16 và xử lý lỗi chặn|
|L06|Lũy|Ngày 19|L05,T04,A05,Q05|Bản đã duyệt|Ghép chương đã duyệt, kiểm Git, giải nén và chạy lại|docs/report/ (tổng hợp), README.txt, scripts/check_submission.py|NhomXX_DT23.zip|Đủ checklist, XX đúng số nhóm|
|T01|Trung|Ngày 04|INIT01|Máy Windows|Cài riêng Tesseract, kiểm PATH và ghi phiên bản cùng giới hạn OCR|docs/report/02_theory_threat_model.md, config/ocr.json|Ghi chú môi trường|tesseract --version chạy được trong terminal IDE|
|T02|Trung|Ngày 08|T01,L01,L02|API ảnh và smoke|Định nghĩa đầu vào nội bộ, xử lý thiếu ảnh và ảnh hỏng|src/ocr/recognizer.py, tests/test_ocr.py|Hàm recognize|TC07–08 đạt, không ghi kết quả khi lỗi|
|T03|Trung|Ngày 12|T02,L03|Manifest test|Đo từng ảnh theo hợp đồng, kiểm tra số dòng từng mức|src/ocr/evaluator.py, evidence/ocr/results.csv|CSV OCR|TC06 đạt, mỗi ID có kết quả hoặc log lỗi|
|T04|Trung|Ngày 16|T03|Log OCR|Kiểm minh chứng, đối chiếu công thức với Quân, gửi nguồn IEEE, slide và demo OCR|docs/report/04_ocr.md, evidence/ocr/|Chương OCR, slide và biên bản đối chiếu|TC06–08 đạt, CSV truy được, gửi kiểm tra chéo cho Q04|
|A01|Trâm|Ngày 05|INIT01,L01|Alphabet và kích thước|Vẽ tensor, lên phương án CPU và dự phòng RAM cùng Lũy|config/cnn.json, docs/report/05_cnn.md|Thiết kế CNN|Đầu ra có đủ vị trí và lớp ký tự|
|A02|Trâm|Ngày 08|A01,L02|Thiết kế và smoke|Tách bộ đọc theo split, kiểm shape lô và đầu ra mô hình|src/cnn/dataset.py, src/cnn/model.py, tests/test_cnn.py|Loader và model|TC09–10 đạt|
|A03|Trâm|Ngày 12|A02,L03|Train và validation|Kiểm tra giao tập trước khi học, lưu seed, log và trọng số đã chọn|src/cnn/train.py, models/, evidence/cnn/|Checkpoint nội bộ|TC11 đạt, chọn theo validation, chưa dùng test để chỉnh|
|A04|Trâm|Ngày 13|A03|Checkpoint cố định|Đọc lại trọng số, đo test ba mức và xuất bảng|src/cnn/evaluator.py, evidence/cnn/results.csv|CSV CNN|ID khớp test, ghi rõ lỗi thiếu và ms|
|A05|Trâm|Ngày 16|A04|Log và CSV|Đối chiếu log, gửi biểu đồ, minh chứng, chương và slide CNN|docs/report/05_cnn.md, evidence/cnn/|Báo cáo, slide và biểu đồ CNN|Đối chiếu được cấu hình, biểu đồ và TC09–11|
|Q01|Quân|Ngày 05|INIT01,L01|Quy tắc ẩn danh|Vẽ màn hình đồng ý, giải ảnh, dừng và kết thúc|docs/SURVEY_PROTOCOL.md, config/survey.json|Kịch bản khảo sát|Đủ 5 ảnh mỗi mức, từ chối không ghi|
|Q02|Quân|Ngày 08|Q01,L02|Kịch bản và smoke|Tạo phiên, đo lúc hiển thị, chặn gửi lặp và lọc trường lưu|src/ui/, src/survey/, tests/test_survey.py|Ứng dụng cục bộ|TC12–14 đạt trước khi mời người|
|Q03|Quân|Ngày 13|Q02,L03|Ảnh test|Xin đồng ý, tổ chức từng phiên và kiểm đếm lượt hợp lệ|data/survey/results.csv|CSV ẩn danh|Ít nhất 10 người và 150 lượt, đủ mỗi mức|
|Q04|Quân|Ngày 16|Q03,T03,A04|Ba CSV|Tách Full và Common, đối chiếu công thức với Trung, vẽ biểu đồ|src/evaluation/, tests/test_metrics.py, evidence/comparison/|Hai CSV tổng hợp và biểu đồ|TC15 đạt, đủ 6 nhóm full và 9 nhóm chung, báo lượt thiếu|
|Q05|Quân|Ngày 18|Q04,L05,A05,T04|Kết quả và slide từng người|Ghép slide của nhóm, hoàn thiện kết luận và tập demo chung|docs/report/06_testing_results.md, docs/report/07_evaluation.md, docs/presentation/, docs/DEMO_SCRIPT.md|Slide và video|Số liệu có nguồn, video tối đa 5 phút|
