# Theo dõi nhiệm vụ

Nguồn trạng thái chính thức duy nhất. Lũy cập nhật khi nhận việc, mở PR, bị chặn và nghiệm thu. P0 trước P1 khi cùng sẵn sàng. Ghi người thực hiện thật và PR trong nhật ký. [Kế hoạch](../PROJECT_PLAN.md).

INIT01–INIT04, ENV01 trên máy Lũy và GIT01 đã được chấp thuận. 15/15 vấn đề đã xử lý. Lũy đã nghiệm thu GIT02 tại cee2f3f. Mỗi thành viên vẫn phải xác minh môi trường máy riêng.

|Mã|Phụ trách|Trạng thái|Ưu tiên|Hạn|Phụ thuộc|Đầu vào|Các bước|Tệp chính|Đầu ra|Nghiệm thu|
|---|---|---|---|---|---|---|---|---|---|---|
|INIT01|Lũy|Khung được duyệt tại INIT03|P0|Ngày 01|-|Yêu cầu ĐT23|Dựng khung, đối chiếu cây và chạy main|README.md, docs/, scripts/|Khung và hướng dẫn|Lũy nghiệm thu sau kiểm tra cú pháp và phân công|
|L01|Lũy|PR #1 đã merge vào develop · e57fcc9|P0|Ngày 03|INIT01|Yêu cầu ba mức|Duyệt schema, khóa, seed, tài nguyên và quy mô cùng nhóm|config/captcha.json, src/common/, docs/DATA_CONTRACT.md|Hợp đồng v1|Bốn người xác nhận header, khóa, hai phạm vi và ms trong PR|
|L02|Lũy|MERGED · PR #2 · tương thích trên ba máy PENDING|P0|Ngày 06|L01|Cấu hình đã duyệt|Sinh ba mức và bàn giao bộ smoke riêng ngày 06|src/generator/, tests/test_generator.py, data/captchas/|Generator và smoke|TC01–04 đạt, 50 nguồn × 3, ba bên đọc được|
|L03|Lũy|PA1-v1 đã nghiệm thu · PR #3 đã merge · TC05 PASS tại L04A|P0|Ngày 09|L02|Ảnh lab|Khóa manifest, common.csv, phiên bản và checksum trước đo|src/generator/dataset_builder.py, data/captchas/|Ảnh, manifest và 15 ID|TC05 đạt, không giao nguồn, đủ 5 ID test mỗi mức|
|L04|Lũy|L04B-FIX-02 chờ review|P0|Ngày 13|L03,T02,A02,Q02|API đã review|Nối API, kiểm bộ OCR và đối chiếu hiện vật đã khóa|main.py, src/evaluation/, tests/test_integration.py, tests/test_ocr_bundle.py|Hai bảng sơ bộ và biểu đồ|Chặn bộ v7 lỗi và metadata mâu thuẫn trên cả hai đường đọc, giữ v3 và đúng mẫu số 6/9 nhóm. TC16 còn chờ đối soát độc lập|
|L05|Lũy|Chưa bắt đầu|P0|Ngày 17|L04,T03,A04,Q04|Ba bảng đo|Chạy TC16, so log và trả lỗi cho chủ module|tests/test_integration.py, evidence/tests/|Biên bản tích hợp|Có kết quả thật TC01–16 và xử lý lỗi chặn|
|L06|Lũy|Chưa bắt đầu|P0|Ngày 19|L05,T04,A05,Q05|Bản đã duyệt|Ghép chương đã duyệt, kiểm Git, giải nén và chạy lại|docs/report/ (tổng hợp), README.txt, scripts/check_submission.py|NhomXX_DT23.zip|Đủ checklist, XX đúng số nhóm|
|T01|Trung|Chưa bắt đầu|P0|Ngày 04|INIT01|Máy Windows|Cài riêng Tesseract, kiểm PATH và ghi phiên bản cùng giới hạn OCR|docs/report/02_theory_threat_model.md, config/ocr.json|Ghi chú môi trường|tesseract --version chạy được trong terminal IDE|
|T02|Trung|Chưa bắt đầu|P0|Ngày 08|T01,L01,L02|API ảnh và smoke|Định nghĩa đầu vào nội bộ, xử lý thiếu ảnh và ảnh hỏng|src/ocr/recognizer.py, tests/test_ocr.py|Hàm recognize|TC07–08 đạt, không ghi kết quả khi lỗi|
|T03|Trung|Chưa bắt đầu|P0|Ngày 12|T02,L03|Manifest test|Đo từng ảnh theo hợp đồng, kiểm tra số dòng từng mức|src/ocr/evaluator.py, evidence/ocr/results.csv|CSV OCR|TC06 đạt, mỗi ID có kết quả hoặc log lỗi|
|T04|Trung|Chưa bắt đầu|P1|Ngày 16|T03|Log OCR|Kiểm minh chứng, đối chiếu công thức với Quân, gửi nguồn IEEE, slide và demo OCR|docs/report/04_ocr.md, evidence/ocr/|Chương OCR, slide và biên bản đối chiếu|TC06–08 đạt, CSV truy được, gửi kiểm tra chéo cho Q04|
|A01|Trâm|Chưa bắt đầu|P0|Ngày 05|INIT01,L01|Alphabet và kích thước|Vẽ tensor, lên phương án CPU và dự phòng RAM cùng Lũy|config/cnn.json, docs/report/05_cnn.md|Thiết kế CNN|Đầu ra có đủ vị trí và lớp ký tự|
|A02|Trâm|Chưa bắt đầu|P0|Ngày 08|A01,L02|Thiết kế và smoke|Tách bộ đọc theo split, kiểm shape lô và đầu ra mô hình|src/cnn/dataset.py, src/cnn/model.py, tests/test_cnn.py|Loader và model|TC09–10 đạt|
|A03|Trâm|Chưa bắt đầu|P0|Ngày 12|A02,L03|Train và validation|Kiểm tra giao tập trước khi học, lưu seed, log và trọng số đã chọn|src/cnn/train.py, models/, evidence/cnn/|Checkpoint nội bộ|TC11 đạt, chọn theo validation, chưa dùng test để chỉnh|
|A04|Trâm|Chưa bắt đầu|P0|Ngày 13|A03|Checkpoint cố định|Đọc lại trọng số, đo test ba mức và xuất bảng|src/cnn/evaluator.py, evidence/cnn/results.csv|CSV CNN|ID khớp test, ghi rõ lỗi thiếu và ms|
|A05|Trâm|Chưa bắt đầu|P1|Ngày 16|A04|Log và CSV|Đối chiếu log, gửi biểu đồ, minh chứng, chương và slide CNN|docs/report/05_cnn.md, evidence/cnn/|Báo cáo, slide và biểu đồ CNN|Đối chiếu được cấu hình, biểu đồ và TC09–11|
|Q01|Quân|Chưa bắt đầu|P0|Ngày 05|INIT01,L01|Quy tắc ẩn danh|Vẽ màn hình đồng ý, giải ảnh, dừng và kết thúc|docs/SURVEY_PROTOCOL.md, config/survey.json|Kịch bản khảo sát|Đủ 5 ảnh mỗi mức, từ chối không ghi|
|Q02|Quân|Chưa bắt đầu|P0|Ngày 08|Q01,L02|Kịch bản và smoke|Tạo phiên, đo lúc hiển thị, chặn gửi lặp và lọc trường lưu|src/ui/, src/survey/, tests/test_survey.py|Ứng dụng cục bộ|TC12–14 đạt trước khi mời người|
|Q03|Quân|Chưa bắt đầu|P0|Ngày 13|Q02,L03|Ảnh test|Xin đồng ý, tổ chức từng phiên và kiểm đếm lượt hợp lệ|data/survey/results.csv|CSV ẩn danh|Ít nhất 10 người và 150 lượt, đủ mỗi mức|
|Q04|Quân|Chưa bắt đầu|P0|Ngày 16|Q03,T03,A04|Ba CSV|Tách Full và Common, đối chiếu công thức với Trung, vẽ biểu đồ|src/evaluation/, tests/test_metrics.py, evidence/comparison/|Hai CSV tổng hợp và biểu đồ|TC15 đạt, đủ 6 nhóm full và 9 nhóm chung, báo lượt thiếu|
|Q05|Quân|Chưa bắt đầu|P1|Ngày 18|Q04,L05,A05,T04|Kết quả và slide từng người|Ghép slide của nhóm, hoàn thiện kết luận và tập demo chung|docs/report/06_testing_results.md, docs/report/07_evaluation.md, docs/presentation/, docs/DEMO_SCRIPT.md|Slide và video|Số liệu có nguồn, video tối đa 5 phút|

GIT02 dùng danh tính riêng của repository đã xác nhận, chỉ chia sẻ danh sách tệp đã rà soát.

## TEAM01 · Lũy điều phối · PENDING_TEAM_ACTION

[Quy trình trên từng máy](../GIT_WORKFLOW.md) · [Phân công](../ASSIGNMENT.md) · [PR #1](https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban/pull/1)

|Thành viên|Username xác minh|Đã mời|Đã nhận lời|Quyền ghi|Môi trường|Review PR #1|Nhánh cá nhân|
|---|---|---|---|---|---|---|---|
|Trung|PENDING|Đã mời theo Lũy|Đã nhận theo Lũy|PENDING|PENDING|PENDING|PENDING|
|Trâm|PENDING|Đã mời theo Lũy|Đã nhận theo Lũy|PENDING|PENDING|PENDING|PENDING|
|Quân|PENDING|Đã mời theo Lũy|Đã nhận theo Lũy|PENDING|PENDING|PENDING|PENDING|

Bảng theo dõi 7 mục cho mỗi người, tổng cộng 21 mục. PENDING nghĩa là chưa đủ bằng chứng. Cột username chỉ ghi trạng thái xác minh. Giữ thông tin tài khoản và minh chứng riêng tư ngoài kho công khai. Không suy quyền ghi từ khả năng clone. Lũy xác nhận cả ba đã nhận lời mời. PR #1 đã merge, không suy ra review cá nhân từ việc merge.

### Nghiệm thu TEAM01

- [ ] Lũy đối chiếu tài khoản riêng, xác nhận trước khi mời, kiểm tra lời mời, chấp nhận và quyền thực tế.
- [ ] Ba người tự chạy hướng dẫn, gửi SHA và kết quả từng máy đã lọc. Xử lý sai lệch trước khi xác nhận.
- [ ] Bốn người ghi kết luận về header, khóa, Full/Common và ms tại PR. Lũy kiểm tra có review độc lập, lỗi chặn đã được xử lý, SHA mới nhất đã được xem lại và không xung đột.
- [ ] Lũy quyết định merge riêng. Sau khi PR đã merge và có thông báo, ba người tự đồng bộ develop, tạo đúng nhánh và báo tên nhánh, SHA gốc. Không yêu cầu tạo nhánh trước merge.
- [ ] Lũy nghiệm thu và giao việc riêng theo [kế hoạch](../PROJECT_PLAN.md). L02 cần L01, A01 và Q01 cần INIT01 cùng L01. T01 phụ thuộc INIT01, có thể kiểm tra engine khi chuẩn bị máy. Lũy đã cho phép L03. PR #2 đã merge trước review của ba thành viên. Không suy ra trạng thái máy cá nhân.

## CLEAN01 · NOT_STARTED

Chỉ dọn dẹp cuối dự án sau khi tích hợp và kiểm thử hoàn chỉnh, có phê duyệt riêng của Lũy.

L04A · Lũy · Common đã nghiệm thu ở mức báo cáo. TC05 PASS theo mục B. Không khởi động L04B hoặc tích hợp hệ thống. Minh chứng tại evidence/tests/L04A/.

L04A-REVIEW · Lũy đã duyệt báo cáo, chờ review mã trên PR. TC05 PASS. Giữ nguyên PA1-v1, chưa khởi động tích hợp.
