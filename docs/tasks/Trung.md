# Trung · Sổ tay nhiệm vụ

## 1. Vai trò

OCR Developer. Phân công dự kiến. Ghi rõ người thực hiện, phạm vi thay đổi và nguồn hỗ trợ trong PR.

Bắt đầu T01 bằng kiểm tra engine trong terminal IDE. Nhận smoke ngày 06 và đối chiếu header trước T02. Kiểm minh chứng, công thức với Quân và gửi nguồn IEEE cho Lũy.

## 2. Nghiên cứu

Nguyên lý OCR, lỗi đọc ký tự, khác biệt giữa engine và wrapper

## 3. Công nghệ

Python 3.11, Git, GitHub, IDE, Markdown, pytest, Pillow pytesseract. Cài riêng Tesseract, kiểm tra thư mục chứa tesseract.exe trong PATH của phiên và chạy tesseract --version.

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

config, docs/report, docs/worklogs, evidence/ocr, src/ocr, tests. Không sửa tệp của người khác hoặc API dùng chung khi chưa phối hợp và được Lũy xác nhận. Chỉ sửa tệp trong bảng sau và đầu ra được giao.

## 6. Chức năng từng tệp

|Đường dẫn|Trách nhiệm|
|---|---|
|config/ocr.json|Cấu hình ocr|
|docs/report/02_theory_threat_model.md|Lý thuyết và mối đe dọa|
|docs/report/04_ocr.md|Cài đặt OCR|
|docs/worklogs/Trung.md|Nhật ký Trung|
|evidence/ocr/.gitkeep|Giữ thư mục evidence/ocr|
|src/ocr/__init__.py|Khai báo gói ocr|
|src/ocr/evaluator.py|Đo OCR|
|src/ocr/recognizer.py|Thực nghiệm OCR nội bộ|
|tests/test_ocr.py|Kiểm thử ocr|

## 7. Yêu cầu chức năng

- T01 · Cài riêng Tesseract, kiểm PATH và ghi phiên bản cùng giới hạn OCR
- T02 · Định nghĩa đầu vào nội bộ, xử lý thiếu ảnh và ảnh hỏng
- T03 · Đo từng ảnh theo hợp đồng, kiểm tra số dòng từng mức
- T04 · Kiểm minh chứng, đối chiếu công thức với Quân, gửi nguồn IEEE, slide và demo OCR

## 8. Phi chức năng

Chỉ dùng CAPTCHA tự sinh trong lab cục bộ. Cấm thu ảnh công cộng, kết nối website thật, tự động truy cập, vượt xác thực, né chống bot hoặc cung cấp dịch vụ giải bên ngoài. Khảo sát tự nguyện, có đồng ý, không lưu thông tin nhận dạng. Không tạo số liệu, log, minh chứng hay chữ ký giả. Tên hàm, biến, lớp, module bằng tiếng Anh. Không cộng thời gian khởi tạo vào thời gian ảnh.

## 9. Đầu vào và đầu ra

|Mã|Nhận|Giao|
|---|---|---|
|T01|Máy Windows|Ghi chú môi trường|
|T02|API ảnh và smoke|Hàm recognize|
|T03|Manifest test|CSV OCR|
|T04|Log OCR|Chương OCR, slide và biên bản đối chiếu|

## 10. Giao tiếp

### TEAM01 · Trung tự kiểm tra [PR #1](https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban/pull/1)

- [ ] Ghi SHA đã đọc, đối chiếu header, khóa, Full và Common, thời gian ms. Common chính thức chỉ dùng test của bản cuối đã khóa. Không ghép khác profile, phiên bản hoặc checksum.
- [ ] Đối chiếu recognize và evaluate với CSV máy, khóa (run_id, method, sample_id).
- [ ] Kiểm TC06–08 phân biệt ảnh hỏng trước đo, lỗi engine trong khi đo và blank. Kiểm mốc sau giải mã tới chuỗi dự đoán.
- [ ] Ghi kết luận bằng tài khoản của mình, nêu điểm còn vướng. Gửi Lũy kết quả kiểm tra máy đã lọc thông tin riêng.

Khi Lũy giao việc sau TEAM01, T01 ghi phiên bản engine, eng và giới hạn OCR. Gửi ghi chú môi trường, chưa cần dataset.

### Giao diện v1

Đối chiếu [chữ ký và lỗi từng hàm](../ARCHITECTURE.md) theo hợp đồng 1.0.0. T01 ghi phiên bản engine và eng. T02 nhận ảnh Pillow đã nạp, kiểm TC07–08 ở bước nạp. T03 tách lỗi engine khỏi chuỗi rỗng, trả một CSV theo run_id, gửi Quân số dòng test mỗi mức và checksum đầu vào. Xác nhận header, khóa, Full, Common và ms trong PR L01 trước tích hợp.

Đọc [header và khóa](../DATA_CONTRACT.md), [thứ tự tích hợp](../management/INTEGRATION_PLAN.md) và [giao thức khảo sát](../SURVEY_PROTOCOL.md). Dùng một manifest.csv có split, cùng 15 ID test khóa trước đo. Đơn vị ms, không trộn hai bảng Full và Common. Lưu bản gốc riêng theo run_id. Gửi Lũy phiên bản, lệnh, tệp đầu ra và số lượt lỗi.

## 11. Trình tự

[Trạng thái chính thức](../management/TASK_TRACKER.md)

|Mã|Phụ trách|Hạn|Phụ thuộc|Đầu vào|Các bước|Tệp chính|Đầu ra|Nghiệm thu|
|---|---|---|---|---|---|---|---|---|
|T01|Trung|Ngày 04|INIT01|Máy Windows|Cài riêng Tesseract, kiểm PATH và ghi phiên bản cùng giới hạn OCR|docs/report/02_theory_threat_model.md, config/ocr.json|Ghi chú môi trường|tesseract --version chạy được trong terminal IDE|
|T02|Trung|Ngày 08|T01,L01,L02|API ảnh và smoke|Định nghĩa đầu vào nội bộ, xử lý thiếu ảnh và ảnh hỏng|src/ocr/recognizer.py, tests/test_ocr.py|Hàm recognize|TC07–08 đạt, không ghi kết quả khi lỗi|
|T03|Trung|Ngày 12|T02,L03|Manifest test|Đo từng ảnh theo hợp đồng, kiểm tra số dòng từng mức|src/ocr/evaluator.py, evidence/ocr/results.csv|CSV OCR|TC06 đạt, mỗi ID có kết quả hoặc log lỗi|
|T04|Trung|Ngày 16|T03|Log OCR|Kiểm minh chứng, đối chiếu công thức với Quân, gửi nguồn IEEE, slide và demo OCR|docs/report/04_ocr.md, evidence/ocr/|Chương OCR, slide và biên bản đối chiếu|TC06–08 đạt, CSV truy được, gửi kiểm tra chéo cho Q04|

## 12. Checklist

- [ ] T01 · Cài riêng Tesseract, kiểm PATH và ghi phiên bản cùng giới hạn OCR → Ghi chú môi trường
- [ ] T02 · Định nghĩa đầu vào nội bộ, xử lý thiếu ảnh và ảnh hỏng → Hàm recognize
- [ ] T03 · Đo từng ảnh theo hợp đồng, kiểm tra số dòng từng mức → CSV OCR
- [ ] T04 · Kiểm minh chứng, đối chiếu công thức với Quân, gửi nguồn IEEE, slide và demo OCR → Chương OCR, slide và biên bản đối chiếu

## 13. Chạy module

INIT01 chỉ chạy python main.py và kiểm tra import bằng python -c "import src.ocr.evaluator". Sau khi bổ sung điểm vào, lệnh dự kiến là python -m src.ocr.evaluator. Chưa có CLI chuyên môn.

## 14. Kiểm thử

Từ gốc chạy python -m pytest -v tests/test_ocr.py. Cùng nhóm chạy python -m pytest -v tests/test_integration.py. Thay skip khi có logic thật. Chuẩn bị Arrange, làm Act, so Assert và lưu log.

## 15. Ca kiểm thử

Thực hiện đủ nhánh trong [kế hoạch kiểm thử](../TEST_PLAN.md). Lưu log từng mã tại evidence/tests/ theo hướng dẫn của Lũy, chỉ gửi bản đã rà riêng tư.

|ID|Mục tiêu|Phụ trách|Loại|Điều kiện|Arrange|Act|Assert|Thực tế|Trạng thái|Minh chứng dự kiến|
|---|---|---|---|---|---|---|---|---|---|---|
|TC06|OCR mẫu đã biết|Trung|Integration|Tesseract và ảnh lab|ảnh test có nhãn|đo rồi đối chiếu|So độc lập với nhãn, kiểm đúng cả chuỗi rỗng và lỗi theo C|CHƯA ĐO|NOT RUN|evidence/tests/TC06/|
|TC07|OCR thiếu ảnh|Trung|Unit|Tesseract và ảnh lab|đường dẫn không tồn tại|nạp ảnh|báo FileNotFoundError|CHƯA ĐO|NOT RUN|evidence/tests/TC07/|
|TC08|OCR ảnh lỗi|Trung|Unit|Tesseract và ảnh lab|PNG hỏng|giải mã|báo lỗi định dạng, không ghi dự đoán|CHƯA ĐO|NOT RUN|evidence/tests/TC08/|
|TC16|Trước và sau phòng thủ|Cả nhóm|Integration|Đủ ba bảng|manifest, common.csv và ba bảng đã khóa|đối chiếu hai phạm vi và đối chứng E|đạt E, báo chênh lệch không áp đặt chiều|CHƯA ĐO|NOT RUN|evidence/tests/TC16/|

## 16. Nghiệm thu

- T01 · tesseract --version chạy được trong terminal IDE
- T02 · TC07–08 đạt, không ghi kết quả khi lỗi
- T03 · TC06 đạt, mỗi ID có kết quả hoặc log lỗi
- T04 · TC06–08 đạt, CSV truy được, gửi kiểm tra chéo cho Q04

## 17. Bàn giao

Ghi chú môi trường, Hàm recognize, CSV OCR, Chương OCR, slide và biên bản đối chiếu. Đính kèm PR và nhật ký tuần. Tự viết chương, gửi slide phần mình cho Quân chậm nhất ngày 16. Cùng hỗ trợ khảo sát, kiểm thử và demo.

## 18. Minh chứng

evidence/ocr/. Lưu theo evidence/{generator,ocr,cnn,comparison,tests,screenshots}/. Ghi mã nhiệm vụ, ngày, phiên bản, cấu hình, lệnh, tập dữ liệu và kết quả gốc. Tách thư mục mỗi lần chạy, không ghi đè. Che thông tin riêng trước khi chia sẻ. Chỉ dùng kết quả có thể truy lại.

## 19. Báo cáo

- 02_theory_threat_model — OCR, tài sản, tác nhân, giả định, giới hạn và phòng thủ
- 04_ocr — phiên bản Tesseract, cấu hình và kết quả từng mức

## 20. Vấn đáp

Khi OCR trả rỗng tính thế nào? Đo thời gian từ đâu?

## 21. Git và PR

Xem [Git từng bước, xử lý conflict và reviewer](../GIT_WORKFLOW.md). Sau khi PR #1 đã merge và Lũy thông báo, chạy git switch develop, git pull --ff-only rồi git switch -c feature/trung-ocr lần đầu. Kiểm tra git diff, git add từng đường dẫn, git diff --cached, chạy git commit -m "docs(scope): describe changes" với loại, phạm vi và mô tả đúng thay đổi theo Conventional Commits bằng tài khoản mình, git push -u origin feature/trung-ocr. Mở PR vào develop, ghi mã, tác giả, nguồn hỗ trợ, lệnh test và log. Xác nhận sau review trước khi Lũy tích hợp.

## 22. Thời hạn

Theo [kế hoạch](../PROJECT_PLAN.md). T01 Ngày 04, T02 Ngày 08, T03 Ngày 12, T04 Ngày 16

## 23. Phụ thuộc

T01 cần INIT01, T02 cần T01,L01,L02, T03 cần T02,L03, T04 cần T03

## 24. Lỗi thường gặp

Không thấy engine thì kiểm tra where.exe tesseract và đặt lại PATH của phiên theo mục 4. Nếu nhãn 23456 bị đọc thành số, đặt kiểu cột label là chuỗi.

## 25. Yêu cầu hỗ trợ

Khi gặp lỗi, gửi nhóm trưởng mã nhiệm vụ, nhánh, tệp liên quan, môi trường, lệnh và các bước tái hiện. Nêu kết quả mong đợi và lỗi thực tế sau khi loại thông tin riêng. Lũy cùng người phụ trách phân tích nguyên nhân và thống nhất phạm vi sửa. Chủ module phải hiểu thay đổi, kiểm tra lại và ghi kết quả trong PR. Mã nguồn cần được review trước khi tích hợp.
