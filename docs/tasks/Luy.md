# Lũy · Sổ tay nhiệm vụ

## 1. Vai trò

Nhóm trưởng, kiến trúc, generator và tích hợp. Phân công dự kiến. Ghi rõ người thực hiện, phạm vi thay đổi và nguồn hỗ trợ trong PR.

Sau nghiệm thu, đọc phản hồi của nhóm, đối chiếu config/captcha.json với hợp đồng rồi mở PR L01. Quản lý Git, hỗ trợ kỹ thuật cho nhóm, review và đóng gói.

## 2. Nghiên cứu

Pillow, seed, chia tập theo nguồn, kiểm tra đường dẫn và thiết kế CLI

## 3. Công nghệ

Python 3.11, Git, GitHub, IDE, Markdown, pytest, Pillow.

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

., config, data, data/captchas, docs, docs/management, docs/report, docs/tasks, docs/worklogs, evidence, evidence/generator, evidence/tests, scripts, src, src/common, src/generator, tests. Không sửa tệp của người khác hoặc API dùng chung khi chưa phối hợp và được Lũy xác nhận. Chỉ sửa tệp trong bảng sau và đầu ra được giao.

## 6. Chức năng từng tệp

|Đường dẫn|Trách nhiệm|
|---|---|
|.gitignore|Loại môi trường và dữ liệu riêng|
|README.md|Điều phối dự án|
|README.txt|Hướng dẫn nộp bài|
|config/captcha.json|Cấu hình captcha|
|data/README.md|Quản lý dữ liệu|
|data/captchas/.gitkeep|Giữ thư mục data/captchas|
|docs/AI_USAGE.md|Khai báo AI|
|docs/ARCHITECTURE.md|Kiến trúc dự kiến|
|docs/ASSIGNMENT.md|Phân công chi tiết|
|docs/CONTRIBUTION_CONFIRMATION.md|Xác nhận đóng góp|
|docs/DATA_CONTRACT.md|Hợp đồng dữ liệu|
|docs/GIT_WORKFLOW.md|Git và Pull Request|
|docs/PEER_REVIEW_TEMPLATE.md|Phiếu đánh giá riêng|
|docs/PROJECT_PLAN.md|Kế hoạch ba tuần|
|docs/SUBMISSION_CHECKLIST.md|Checklist nộp bài|
|docs/TEST_PLAN.md|Kế hoạch kiểm thử|
|docs/management/CHANGELOG.md|Lịch sử thay đổi|
|docs/management/INTEGRATION_PLAN.md|Kế hoạch tích hợp|
|docs/management/REVIEW_LOG.md|Nhật ký review|
|docs/management/TASK_TRACKER.md|Theo dõi nhiệm vụ|
|docs/report/00_cover.md|Bìa|
|docs/report/01_introduction.md|Giới thiệu|
|docs/report/03_design.md|Thiết kế và cài đặt|
|docs/report/08_contribution.md|Đóng góp|
|docs/report/09_references.md|Tài liệu tham khảo|
|docs/tasks/Luy.md|Hướng dẫn Lũy|
|docs/tasks/Quan.md|Hướng dẫn Quân|
|docs/tasks/Tram.md|Hướng dẫn Trâm|
|docs/tasks/Trung.md|Hướng dẫn Trung|
|docs/worklogs/Luy.md|Nhật ký Lũy|
|evidence/README.md|Quy tắc minh chứng|
|evidence/generator/.gitkeep|Giữ thư mục evidence/generator|
|evidence/tests/.gitkeep|Giữ thư mục evidence/tests|
|main.py|Hiển thị trạng thái L03|
|requirements.txt|Phiên bản Python trực tiếp và gián tiếp|
|scripts/check_environment.py|Kiểm kê môi trường|
|scripts/check_submission.py|Kiểm kê hồ sơ|
|src/__init__.py|Khai báo gói src|
|src/common/__init__.py|Khai báo gói common|
|src/common/contracts.py|Kiểm tra bản ghi|
|src/common/utils.py|Kiểm tra đường dẫn nội bộ|
|src/generator/__init__.py|Khai báo gói generator|
|src/generator/captcha_generator.py|Sinh ảnh gốc|
|src/generator/dataset_builder.py|Lập danh mục ảnh|
|src/generator/noise.py|Áp dụng mức nhiễu|
|tests/test_dataset.py|Kiểm tra full, lỗi dữ liệu và công bố|
|tests/test_generator.py|Kiểm thử generator|
|tests/test_integration.py|Kiểm thử integration|

## 7. Yêu cầu chức năng

- INIT01 · Dựng khung, đối chiếu cây và chạy main
- L01 · Duyệt schema, khóa, seed, tài nguyên và quy mô cùng nhóm
- L02 · Sinh ba mức và bàn giao bộ smoke riêng ngày 06
- L03 · Khóa manifest, common.csv, phiên bản và checksum trước đo
- L04 · Nối API đã duyệt bằng smoke, kiểm đường dẫn và import
- L05 · Chạy TC16, so log và trả lỗi cho chủ module
- L06 · Ghép chương đã duyệt, kiểm Git, giải nén và chạy lại

## 8. Phi chức năng

Chỉ dùng CAPTCHA tự sinh trong lab cục bộ. Cấm thu ảnh công cộng, kết nối website thật, tự động truy cập, vượt xác thực, né chống bot hoặc cung cấp dịch vụ giải bên ngoài. Khảo sát tự nguyện, có đồng ý, không lưu thông tin nhận dạng. Không tạo số liệu, log, minh chứng hay chữ ký giả. Tên hàm, biến, lớp, module bằng tiếng Anh. Giữ seed tái lập, không ghi ngoài gốc.

## 9. Đầu vào và đầu ra

|Mã|Nhận|Giao|
|---|---|---|
|INIT01|Yêu cầu ĐT23|Khung và hướng dẫn|
|L01|Yêu cầu ba mức|Hợp đồng v1|
|L02|Cấu hình đã duyệt|Generator và smoke|
|L03|Ảnh lab|Ảnh, manifest và 15 ID|
|L04|API đã review|Bản develop thử|
|L05|Ba bảng đo|Biên bản tích hợp|
|L06|Bản đã duyệt|NhomXX_DT23.zip|

## 10. Giao tiếp

### TEAM01 · Lũy tự kiểm tra [PR #1](https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban/pull/1)

- [ ] Ghi SHA đã đọc, đối chiếu header, khóa, Full và Common, thời gian ms. Common chính thức chỉ dùng test của bản cuối đã khóa. Không ghép khác profile, phiên bản hoặc checksum.
- [ ] Kiểm SHA, nhánh đích và phản hồi độc lập của từng người.
- [ ] Đối chiếu phiên bản, checksum, khóa nguồn và chọn common trước đo.
- [ ] Ghi kết luận bằng tài khoản của mình, nêu điểm còn vướng. Đối chiếu kết quả kiểm tra từng máy đã lọc thông tin riêng.

Sau TEAM01, chỉ bắt đầu L02 khi được phép. Chuẩn bị kế hoạch smoke 50 nguồn × 3, chia 40/5/5.

### Giao diện v1

Đối chiếu [chữ ký và lỗi từng hàm](../ARCHITECTURE.md) theo hợp đồng 1.0.0. L01 đối chiếu HEADERS với bốn CSV, yêu cầu từng người xác nhận khóa, hai phạm vi và ms trong PR. L02 giao smoke với 40/5/5 nguồn, checksum và common riêng. L03 khóa full sau khi nhận phản hồi. Xác nhận header, khóa, Full, Common và ms trong PR L01 trước tích hợp.

Đọc [header và khóa](../DATA_CONTRACT.md), [thứ tự tích hợp](../management/INTEGRATION_PLAN.md) và [giao thức khảo sát](../SURVEY_PROTOCOL.md). Dùng một manifest.csv có split, cùng 15 ID test khóa trước đo. Đơn vị ms, không trộn hai bảng Full và Common. Lưu bản gốc riêng theo run_id. Gửi Lũy phiên bản, lệnh, tệp đầu ra và số lượt lỗi.

## 11. Trình tự

[Trạng thái chính thức](../management/TASK_TRACKER.md)

|Mã|Phụ trách|Hạn|Phụ thuộc|Đầu vào|Các bước|Tệp chính|Đầu ra|Nghiệm thu|
|---|---|---|---|---|---|---|---|---|
|INIT01|Lũy|Ngày 01|-|Yêu cầu ĐT23|Dựng khung, đối chiếu cây và chạy main|README.md, docs/, scripts/|Khung và hướng dẫn|Lũy nghiệm thu sau kiểm tra cú pháp và phân công|
|L01|Lũy|Ngày 03|INIT01|Yêu cầu ba mức|Duyệt schema, khóa, seed, tài nguyên và quy mô cùng nhóm|config/captcha.json, src/common/, docs/DATA_CONTRACT.md|Hợp đồng v1|Bốn người xác nhận header, khóa, hai phạm vi và ms trong PR|
|L02|Lũy|Ngày 06|L01|Cấu hình đã duyệt|Sinh ba mức và bàn giao bộ smoke riêng ngày 06|src/generator/, tests/test_generator.py, data/captchas/|Generator và smoke|TC01–04 đạt, 50 nguồn × 3, ba bên đọc được|
|L03|Lũy|Ngày 09|L02|Ảnh lab|Khóa manifest, common.csv, phiên bản và checksum trước đo|src/generator/dataset_builder.py, data/captchas/|Ảnh, manifest và 15 ID|TC05 đạt, không giao nguồn, đủ 5 ID test mỗi mức|
|L04|Lũy|Ngày 13|L03,T02,A02,Q02|API đã review|Nối API đã duyệt bằng smoke, kiểm đường dẫn và import|main.py, requirements.txt, tests/test_integration.py|Bản develop thử|Đọc đúng schema, không chạy khi import. Đo đầy đủ tại L05|
|L05|Lũy|Ngày 17|L04,T03,A04,Q04|Ba bảng đo|Chạy TC16, so log và trả lỗi cho chủ module|tests/test_integration.py, evidence/tests/|Biên bản tích hợp|Có kết quả thật TC01–16 và xử lý lỗi chặn|
|L06|Lũy|Ngày 19|L05,T04,A05,Q05|Bản đã duyệt|Ghép chương đã duyệt, kiểm Git, giải nén và chạy lại|docs/report/ (tổng hợp), README.txt, scripts/check_submission.py|NhomXX_DT23.zip|Đủ checklist, XX đúng số nhóm|

## 12. Checklist

- [ ] INIT01 · Dựng khung, đối chiếu cây và chạy main → Khung và hướng dẫn
- [ ] L01 · Duyệt schema, khóa, seed, tài nguyên và quy mô cùng nhóm → Hợp đồng v1
- [ ] L02 · Sinh ba mức và bàn giao bộ smoke riêng ngày 06 → Generator và smoke
- [ ] L03 · Khóa manifest, common.csv, phiên bản và checksum trước đo → Ảnh, manifest và 15 ID
- [ ] L04 · Nối API đã duyệt bằng smoke, kiểm đường dẫn và import → Bản develop thử
- [ ] L05 · Chạy TC16, so log và trả lỗi cho chủ module → Biên bản tích hợp
- [ ] L06 · Ghép chương đã duyệt, kiểm Git, giải nén và chạy lại → NhomXX_DT23.zip

## 13. Chạy module

L02 chạy `python -m src.generator.dataset_builder` từ gốc theo [hướng dẫn tái tạo](../../data/README.md). L03 dùng `--profile full` khi chưa có full, thêm `--verify` để chỉ đọc kiểm tra. Xác nhận metadata, khóa, tham chiếu và bảo toàn smoke trước bàn giao.

## 14. Kiểm thử

Từ gốc chạy python -m pytest -v tests/test_generator.py tests/test_dataset.py tests/test_integration.py. Cùng nhóm chạy python -m pytest -v tests/test_integration.py. Thay skip khi có logic thật. Chuẩn bị Arrange, làm Act, so Assert và lưu log.

## 15. Ca kiểm thử

Thực hiện đủ nhánh trong [kế hoạch kiểm thử](../TEST_PLAN.md). Lưu log từng mã tại evidence/tests/ theo hướng dẫn của Lũy, chỉ gửi bản đã rà riêng tư.

|ID|Mục tiêu|Phụ trách|Loại|Điều kiện|Arrange|Act|Assert|Thực tế|Trạng thái|Minh chứng dự kiến|
|---|---|---|---|---|---|---|---|---|---|---|
|TC01|Sinh Low|Lũy|Unit|Generator sẵn sàng|Low 1/20 đường/điểm, cùng nguồn và seed 42|Sinh hai lần, giải mã và so nền, đối chiếu cả ba mức theo mục A|Đạt đủ A, gồm pixel, tham số, nhãn và tái lập|L02 · test_generator.py|PASS|evidence/tests/approved/L02-review.txt|
|TC02|Sinh Medium|Lũy|Unit|Generator sẵn sàng|Medium 3/80 đường/điểm, cùng nguồn và seed 42|Sinh hai lần, giải mã và so nền, đối chiếu cả ba mức theo mục A|Đạt đủ A, gồm pixel, tham số, nhãn và tái lập|L02 · test_generator.py|PASS|evidence/tests/approved/L02-review.txt|
|TC03|Sinh High|Lũy|Unit|Generator sẵn sàng|High 5/160 đường/điểm, cùng nguồn và seed 42|Sinh hai lần, giải mã và so nền, đối chiếu cả ba mức theo mục A|Đạt đủ A, gồm pixel, tham số, nhãn và tái lập|L02 · test_generator.py|PASS|evidence/tests/approved/L02-review.txt|
|TC04|Cấu hình lỗi|Lũy|Unit|Generator sẵn sàng|length = 0|gọi generator|từ chối trước khi ghi|L02 · test_generator.py|PASS|evidence/tests/approved/L02-review.txt|
|TC05|Ảnh và nhãn|Lũy|Integration|Generator sẵn sàng|manifest|duyệt và mở từng ảnh|ID và khóa ngoại đúng theo B, đối chiếu nhãn với nguồn trước khi biến đổi|L04A kiểm smoke, full và khóa máy tổng hợp theo B|PASS|evidence/tests/L04A/|
|TC16|Trước và sau phòng thủ|Cả nhóm|Integration|Đủ ba bảng|manifest, common.csv và ba bảng đã khóa|đối chiếu hai phạm vi và đối chứng E|đạt E, báo chênh lệch không áp đặt chiều|CHƯA ĐO|NOT RUN|evidence/tests/TC16/|

## 16. Nghiệm thu

- INIT01 · Lũy nghiệm thu sau kiểm tra cú pháp và phân công
- L01 · Bốn người xác nhận header, khóa, hai phạm vi và ms trong PR
- L02 · TC01–04 đạt, 50 nguồn × 3, ba bên đọc được
- L03 · TC05 đạt, không giao nguồn, đủ 5 ID test mỗi mức
- L04 · Đọc đúng schema, không chạy khi import. Đo đầy đủ tại L05
- L05 · Có kết quả thật TC01–16 và xử lý lỗi chặn
- L06 · Đủ checklist, XX đúng số nhóm

## 17. Bàn giao

Khung và hướng dẫn, Hợp đồng v1, Generator và smoke, Ảnh, manifest và 15 ID, Bản develop thử, Biên bản tích hợp, NhomXX_DT23.zip. Đính kèm PR và nhật ký tuần. Tự viết chương, gửi slide phần mình cho Quân chậm nhất ngày 16. Cùng hỗ trợ khảo sát, kiểm thử và demo.

## 18. Minh chứng

evidence/generator/ và evidence/tests/. Lưu theo evidence/{generator,ocr,cnn,comparison,tests,screenshots}/. Ghi mã nhiệm vụ, ngày, phiên bản, cấu hình, lệnh, tập dữ liệu và kết quả gốc. Tách thư mục mỗi lần chạy, không ghi đè. Che thông tin riêng trước khi chia sẻ. Chỉ dùng kết quả có thể truy lại.

## 19. Báo cáo

- 00_cover — học phần, đề tài, nhóm và giảng viên
- 01_introduction — câu hỏi, mục tiêu và giới hạn lab
- 03_design — sơ đồ thành phần, schema, generator, cấu hình, tích hợp
- 08_contribution — người thực hiện, AI, tỷ lệ và xác nhận
- 09_references — nguồn đã đọc theo IEEE

## 20. Vấn đáp

Vì sao chia theo nguồn trước khi tăng nhiễu? Tái lập mẫu thế nào?

## 21. Git và PR

Xem [Git từng bước, xử lý conflict và reviewer](../GIT_WORKFLOW.md). Sau khi PR #1 đã merge và Lũy thông báo, chạy git switch develop, git pull --ff-only rồi git switch feature/luy-generator nếu tiếp tục trên nhánh đã có sau khi kiểm tra lịch sử với develop. Kiểm tra git diff, git add từng đường dẫn, git diff --cached, chạy git commit -m "docs(scope): describe changes" với loại, phạm vi và mô tả đúng thay đổi theo Conventional Commits bằng tài khoản mình, git push -u origin feature/luy-generator. Mở PR vào develop, ghi mã, tác giả, nguồn hỗ trợ, lệnh test và log. Xác nhận sau review trước khi Lũy tích hợp.

## 22. Thời hạn

Theo [kế hoạch](../PROJECT_PLAN.md). INIT01 Ngày 01, L01 Ngày 03, L02 Ngày 06, L03 Ngày 09, L04 Ngày 13, L05 Ngày 17, L06 Ngày 19

## 23. Phụ thuộc

INIT01 cần yêu cầu ban đầu, L01 cần INIT01, L02 cần L01, L03 cần L02, L04 cần L03,T02,A02,Q02, L05 cần L04,T03,A04,Q04, L06 cần L05,T04,A05,Q05

## 24. Lỗi thường gặp

Sai đường dẫn khi chạy từ src thì trở về gốc. Trùng source_id giữa tập thì chia lại trước khi phát hành.

## 25. Yêu cầu hỗ trợ

Khi gặp lỗi, gửi nhóm trưởng mã nhiệm vụ, nhánh, tệp liên quan, môi trường, lệnh và các bước tái hiện. Nêu kết quả mong đợi và lỗi thực tế sau khi loại thông tin riêng. Lũy cùng người phụ trách phân tích nguyên nhân và thống nhất phạm vi sửa. Chủ module phải hiểu thay đổi, kiểm tra lại và ghi kết quả trong PR. Mã nguồn cần được review trước khi tích hợp.

### Bàn giao L03-FINAL

Kiểm PA1-v1 theo [bảng tham chiếu](../../data/README.md), so cả ba hash và lưu phiên bản cùng lần chạy. Xác nhận giao nhãn và pixel bằng 0, smoke còn nguyên, hai lần sinh khớp 15.003 tệp. Chặn sử dụng bản full cũ và không trộn kết quả. L04A đã kiểm khóa bảng máy bằng fixture. Kiểm lại dữ liệu đo thật ở TC16.

### L04A · Common

Lũy kiểm src/common/contracts.py, src/common/utils.py, tests/test_common.py và test_tc05 trong tests/test_generator.py. Chạy quick pytest, đối chiếu baseline với metadata và xác nhận trường hợp trùng khóa, sai điểm, đường dẫn và trộn profile theo [kiến trúc](../ARCHITECTURE.md). Không dùng kết quả tổng hợp thử nghiệm thay số đo.
