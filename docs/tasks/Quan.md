# Quân · Sổ tay nhiệm vụ

## 1. Vai trò

UI Developer & Research Analyst. Phân công dự kiến. Ghi rõ người thực hiện, phạm vi thay đổi và nguồn hỗ trợ trong PR.

Sau L01, bắt đầu Q01 bằng sơ đồ đồng ý, từ chối và rút lui. Chạy thử luồng bằng smoke trước khi mời người. Điều phối slide, không viết thay thành viên khác.

## 2. Nghiên cứu

Streamlit session_state, đồng hồ đơn điệu, đồng ý và mẫu số thống kê

## 3. Công nghệ

Python 3.11, Git, GitHub, IDE, Markdown, pytest, streamlit pandas matplotlib.

## 4. Chuẩn bị

Trong TEAM01, xem [cách clone và kiểm tra đúng bản PR trước merge](../GIT_WORKFLOW.md) và [cài đặt chung](../../README.md#setup). Dùng Python 3.11 x64, chọn .venv\Scripts\python.exe trong VS Code. Cài torch từ kho CPU trước khi cài requirements.txt. Không dùng pip toàn hệ thống. Từ thư mục chứa main.py, kiểm tra bằng PowerShell.

    $ocr = Join-Path $env:LOCALAPPDATA 'Programs\Tesseract-OCR'
    $env:Path = "$ocr;$env:Path"
    tesseract --version
    tesseract --list-langs
    .\.venv\Scripts\python.exe -X utf8 -m pip check
    .\.venv\Scripts\python.exe -X utf8 scripts/check_environment.py
    .\.venv\Scripts\python.exe -X utf8 main.py

Trong các lệnh bên dưới, thay python bằng `.\.venv\Scripts\python.exe -X utf8` khi môi trường chưa kích hoạt. Lặp lại bước đặt PATH mỗi khi mở PowerShell mới. Nếu thiếu Tesseract hoặc eng, báo Lũy và tiếp tục phần không phụ thuộc engine. Với lỗi import, kiểm tra lại interpreter và phiên bản trong requirements.txt trước khi sửa mã.

## 5. Phạm vi

config, data/survey, docs, docs/presentation, docs/report, docs/worklogs, evidence/comparison, evidence/screenshots, src/evaluation, src/survey, src/ui, src/ui/pages, tests. Không sửa tệp của người khác hoặc API dùng chung khi chưa phối hợp và được Lũy xác nhận. Chỉ sửa tệp trong bảng sau và đầu ra được giao.

## 6. Chức năng từng tệp

|Đường dẫn|Trách nhiệm|
|---|---|
|config/survey.json|Cấu hình survey|
|data/survey/.gitkeep|Giữ thư mục data/survey|
|docs/DEMO_SCRIPT.md|Kịch bản thuyết trình|
|docs/SURVEY_PROTOCOL.md|Quy trình khảo sát|
|docs/presentation/SLIDE_OUTLINE.md|Dàn ý slide|
|docs/report/06_testing_results.md|Thử nghiệm|
|docs/report/07_evaluation.md|Đánh giá|
|docs/worklogs/Quan.md|Nhật ký Quân|
|evidence/comparison/.gitkeep|Giữ thư mục evidence/comparison|
|evidence/screenshots/.gitkeep|Giữ thư mục evidence/screenshots|
|src/evaluation/__init__.py|Khai báo gói evaluation|
|src/evaluation/charts.py|Vẽ biểu đồ|
|src/evaluation/comparison.py|So sánh ba phương pháp|
|src/evaluation/metrics.py|Tính chỉ số|
|src/survey/__init__.py|Khai báo gói survey|
|src/survey/storage.py|Lưu ẩn danh|
|src/survey/survey_manager.py|Quản lý lượt giải|
|src/ui/__init__.py|Khai báo gói ui|
|src/ui/app.py|Hiển thị khảo sát|
|src/ui/pages/__init__.py|Khai báo gói ui/pages|
|tests/test_metrics.py|Kiểm thử metrics|
|tests/test_survey.py|Kiểm thử survey|

## 7. Yêu cầu chức năng

- Q01 · Vẽ màn hình đồng ý, giải ảnh, dừng và kết thúc
- Q02 · Tạo phiên, đo lúc hiển thị, chặn gửi lặp và lọc trường lưu
- Q03 · Xin đồng ý, tổ chức từng phiên và kiểm đếm lượt hợp lệ
- Q04 · Tách Full và Common, đối chiếu công thức với Trung, vẽ biểu đồ
- Q05 · Ghép slide của nhóm, hoàn thiện kết luận và tập demo chung

## 8. Phi chức năng

Chỉ dùng CAPTCHA tự sinh trong lab cục bộ. Cấm thu ảnh công cộng, kết nối website thật, tự động truy cập, vượt xác thực, né chống bot hoặc cung cấp dịch vụ giải bên ngoài. Khảo sát tự nguyện, có đồng ý, không lưu thông tin nhận dạng. Không tạo số liệu, log, minh chứng hay chữ ký giả. Tên hàm, biến, lớp, module bằng tiếng Anh. Không ghi câu trả lời tự do hoặc thông tin liên hệ.

## 9. Đầu vào và đầu ra

|Mã|Nhận|Giao|
|---|---|---|
|Q01|Quy tắc ẩn danh|Kịch bản khảo sát|
|Q02|Kịch bản và smoke|Ứng dụng cục bộ|
|Q03|Ảnh test|CSV ẩn danh|
|Q04|Ba CSV|Hai CSV tổng hợp và biểu đồ|
|Q05|Kết quả và slide từng người|Slide và video|

## 10. Giao tiếp

### TEAM01 · Quân tự kiểm tra [PR #1](https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban/pull/1)

- [ ] Ghi SHA đã đọc, đối chiếu header, khóa, Full và Common, thời gian ms. Common chính thức chỉ dùng test của bản cuối đã khóa. Không ghép khác profile, phiên bản hoặc checksum.
- [ ] Kiểm TC12–14 về đồng thuận, UUID4, chống gửi trùng sau tải lại và withdraw xóa phiên cùng bản sao.
- [ ] Kiểm TC15–16 về thời gian từ hiển thị đến gửi, phiên mất hết lượt, blank trong mẫu số, 6 nhóm Full và 9 nhóm Common.
- [ ] Ghi kết luận bằng tài khoản của mình, nêu điểm còn vướng. Gửi Lũy kết quả kiểm tra máy đã lọc thông tin riêng.

Khi Lũy giao việc sau TEAM01, Q01 giao sơ đồ đồng ý, từ chối, rút lui và kết thúc cho cùng 15 ảnh. Chưa mời người tham gia.

### Giao diện v1

Đối chiếu [chữ ký và lỗi từng hàm](../ARCHITECTURE.md) theo hợp đồng 1.0.0. Q01 vẽ luồng đồng thuận và rút lui. Q02 đối chiếu khóa trên đĩa sau rerun, thử phiên thiếu hết lượt trên smoke. Q03 chỉ nhận common chính thức. Q04 kiểm 6 nhóm full và 9 nhóm common với Trung. Xác nhận header, khóa, Full, Common và ms trong PR L01 trước tích hợp.

Đọc [header và khóa](../DATA_CONTRACT.md), [thứ tự tích hợp](../management/INTEGRATION_PLAN.md) và [giao thức khảo sát](../SURVEY_PROTOCOL.md). Dùng một manifest.csv có split, cùng 15 ID test khóa trước đo. Đơn vị ms, không trộn hai bảng Full và Common. Lưu bản gốc riêng theo run_id. Gửi Lũy phiên bản, lệnh, tệp đầu ra và số lượt lỗi.

## 11. Trình tự

[Trạng thái chính thức](../management/TASK_TRACKER.md)

|Mã|Phụ trách|Hạn|Phụ thuộc|Đầu vào|Các bước|Tệp chính|Đầu ra|Nghiệm thu|
|---|---|---|---|---|---|---|---|---|
|Q01|Quân|Ngày 05|INIT01,L01|Quy tắc ẩn danh|Vẽ màn hình đồng ý, giải ảnh, dừng và kết thúc|docs/SURVEY_PROTOCOL.md, config/survey.json|Kịch bản khảo sát|Đủ 5 ảnh mỗi mức, từ chối không ghi|
|Q02|Quân|Ngày 08|Q01,L02|Kịch bản và smoke|Tạo phiên, đo lúc hiển thị, chặn gửi lặp và lọc trường lưu|src/ui/, src/survey/, tests/test_survey.py|Ứng dụng cục bộ|TC12–14 đạt trước khi mời người|
|Q03|Quân|Ngày 13|Q02,L03|Ảnh test|Xin đồng ý, tổ chức từng phiên và kiểm đếm lượt hợp lệ|data/survey/results.csv|CSV ẩn danh|Ít nhất 10 người và 150 lượt, đủ mỗi mức|
|Q04|Quân|Ngày 16|Q03,T03,A04|Ba CSV|Tách Full và Common, đối chiếu công thức với Trung, vẽ biểu đồ|src/evaluation/, tests/test_metrics.py, evidence/comparison/|Hai CSV tổng hợp và biểu đồ|TC15 đạt, đủ 6 nhóm full và 9 nhóm chung, báo lượt thiếu|
|Q05|Quân|Ngày 18|Q04,L05,A05,T04|Kết quả và slide từng người|Ghép slide của nhóm, hoàn thiện kết luận và tập demo chung|docs/report/06_testing_results.md, docs/report/07_evaluation.md, docs/presentation/, docs/DEMO_SCRIPT.md|Slide và video|Số liệu có nguồn, video tối đa 5 phút|

## 12. Checklist

- [ ] Q01 · Vẽ màn hình đồng ý, giải ảnh, dừng và kết thúc → Kịch bản khảo sát
- [ ] Q02 · Tạo phiên, đo lúc hiển thị, chặn gửi lặp và lọc trường lưu → Ứng dụng cục bộ
- [ ] Q03 · Xin đồng ý, tổ chức từng phiên và kiểm đếm lượt hợp lệ → CSV ẩn danh
- [ ] Q04 · Tách Full và Common, đối chiếu công thức với Trung, vẽ biểu đồ → Hai CSV tổng hợp và biểu đồ
- [ ] Q05 · Ghép slide của nhóm, hoàn thiện kết luận và tập demo chung → Slide và video

## 13. Chạy module

INIT01 chỉ chạy python main.py và kiểm tra import bằng python -c "import src.ui.app". Sau khi bổ sung điểm vào, lệnh dự kiến là python -m streamlit run src/ui/app.py. Chưa có CLI chuyên môn.

## 14. Kiểm thử

Từ gốc chạy python -m pytest -v tests/test_metrics.py tests/test_survey.py. Cùng nhóm chạy python -m pytest -v tests/test_integration.py. Thay skip khi có logic thật. Chuẩn bị Arrange, làm Act, so Assert và lưu log.

## 15. Ca kiểm thử

Thực hiện đủ nhánh trong [kế hoạch kiểm thử](../TEST_PLAN.md). Lưu log từng mã tại evidence/tests/ theo hướng dẫn của Lũy, chỉ gửi bản đã rà riêng tư.

|ID|Mục tiêu|Phụ trách|Loại|Điều kiện|Arrange|Act|Assert|Thực tế|Trạng thái|Minh chứng dự kiến|
|---|---|---|---|---|---|---|---|---|---|---|
|TC12|Trả lời đúng|Quân|Unit|Phiên lab có đồng ý|đáp án trùng|gửi một lần|đúng, chỉ một dòng|CHƯA ĐO|NOT RUN|evidence/tests/TC12/|
|TC13|Sai hoặc rỗng|Quân|Unit|Phiên lab có đồng ý|chuỗi sai rồi chuỗi rỗng trên hai lượt|gửi từng lượt|cả hai sai, không bỏ lượt|CHƯA ĐO|NOT RUN|evidence/tests/TC13/|
|TC14|Ẩn danh|Quân|Integration|Lab cách ly, chưa mời người|CSV khảo sát|kiểm trường và các nhánh D|đạt toàn bộ D|CHƯA ĐO|NOT RUN|evidence/tests/TC14/|
|TC15|Thống kê|Quân|Unit|Bảng đã kiểm tay|nhóm lượt đã kiểm tay và nhóm trống|tính theo mức|đúng công thức C, nhóm rỗng CHƯA ĐO|CHƯA ĐO|NOT RUN|evidence/tests/TC15/|
|TC16|Trước và sau phòng thủ|Cả nhóm|Integration|Đủ ba bảng|manifest, common.csv và ba bảng đã khóa|đối chiếu hai phạm vi và đối chứng E|đạt E, báo chênh lệch không áp đặt chiều|CHƯA ĐO|NOT RUN|evidence/tests/TC16/|

## 16. Nghiệm thu

- Q01 · Đủ 5 ảnh mỗi mức, từ chối không ghi
- Q02 · TC12–14 đạt trước khi mời người
- Q03 · Ít nhất 10 người và 150 lượt, đủ mỗi mức
- Q04 · TC15 đạt, đủ 6 nhóm full và 9 nhóm chung, báo lượt thiếu
- Q05 · Số liệu có nguồn, video tối đa 5 phút

## 17. Bàn giao

Kịch bản khảo sát, Ứng dụng cục bộ, CSV ẩn danh, Hai CSV tổng hợp và biểu đồ, Slide và video. Đính kèm PR và nhật ký tuần. Tự viết chương, gửi slide phần mình cho Quân chậm nhất ngày 16. Cùng hỗ trợ khảo sát, kiểm thử và demo.

## 18. Minh chứng

evidence/comparison/ và evidence/screenshots/. Lưu theo evidence/{generator,ocr,cnn,comparison,tests,screenshots}/. Ghi mã nhiệm vụ, ngày, phiên bản, cấu hình, lệnh, tập dữ liệu và kết quả gốc. Tách thư mục mỗi lần chạy, không ghi đè. Che thông tin riêng trước khi chia sẻ. Chỉ dùng kết quả có thể truy lại.

## 19. Báo cáo

- 06_testing_results — giao diện, khảo sát, kiểm thử và so sánh trước sau
- 07_evaluation — thống kê, thiên lệch, hạn chế và kết luận

## 20. Vấn đáp

Vì sao 150 lượt không phải 150 người? Xử lý nhóm trống ra sao?

## 21. Git và PR

Xem [Git từng bước, xử lý conflict và reviewer](../GIT_WORKFLOW.md). Sau khi PR #1 đã merge và Lũy thông báo, chạy git switch develop, git pull --ff-only rồi git switch -c feature/quan-survey-evaluation lần đầu. Kiểm tra git diff, git add từng đường dẫn, git diff --cached, chạy git commit -m "docs(scope): describe changes" với loại, phạm vi và mô tả đúng thay đổi theo Conventional Commits bằng tài khoản mình, git push -u origin feature/quan-survey-evaluation. Mở PR vào develop, ghi mã, tác giả, nguồn hỗ trợ, lệnh test và log. Xác nhận sau review trước khi Lũy tích hợp.

## 22. Thời hạn

Theo [kế hoạch](../PROJECT_PLAN.md). Q01 Ngày 05, Q02 Ngày 08, Q03 Ngày 13, Q04 Ngày 16, Q05 Ngày 18

## 23. Phụ thuộc

Q01 cần INIT01,L01, Q02 cần Q01,L02, Q03 cần Q02,L03, Q04 cần Q03,T03,A04, Q05 cần Q04,L05,A05,T04

## 24. Lỗi thường gặp

Khi rerun, kiểm trial_id và bộ (session_id, participant_id, sample_id) trên đĩa kể cả khi trial_id thay đổi. session_state riêng lẻ không đủ. Nếu n bằng 0, hiển thị CHƯA ĐO.

## 25. Yêu cầu hỗ trợ

Khi gặp lỗi, gửi nhóm trưởng mã nhiệm vụ, nhánh, tệp liên quan, môi trường, lệnh và các bước tái hiện. Nêu kết quả mong đợi và lỗi thực tế sau khi loại thông tin riêng. Lũy cùng người phụ trách phân tích nguyên nhân và thống nhất phạm vi sửa. Chủ module phải hiểu thay đổi, kiểm tra lại và ghi kết quả trong PR. Mã nguồn cần được review trước khi tích hợp.
