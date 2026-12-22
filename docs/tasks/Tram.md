# Trâm · Sổ tay nhiệm vụ

## 1. Vai trò

AI Developer. Phân công dự kiến. Ghi rõ người thực hiện, phạm vi thay đổi và nguồn hỗ trợ trong PR.

Đọc cấu hình đã duyệt tại L01, bắt đầu A01 trên CPU. Ước lượng RAM và thời gian với smoke trước khi nhận toàn bộ dữ liệu. Gửi biểu đồ và slide CNN cho Quân.

## 2. Nghiên cứu

Tensor, tích chập, hàm mất mát, quá khớp và rò rỉ dữ liệu

## 3. Công nghệ

Python 3.11, Git, GitHub, IDE, Markdown, pytest, torch numpy Pillow matplotlib.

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

config, docs/report, docs/worklogs, evidence/cnn, models, src/cnn, tests. Không sửa tệp của người khác hoặc API dùng chung khi chưa phối hợp và được Lũy xác nhận. Chỉ sửa tệp trong bảng sau và đầu ra được giao.

## 6. Chức năng từng tệp

|Đường dẫn|Trách nhiệm|
|---|---|
|config/cnn.json|Cấu hình cnn|
|docs/report/05_cnn.md|CNN|
|docs/worklogs/Tram.md|Nhật ký Trâm|
|evidence/cnn/.gitkeep|Giữ thư mục evidence/cnn|
|models/.gitkeep|Giữ thư mục models|
|src/cnn/__init__.py|Khai báo gói cnn|
|src/cnn/dataset.py|Nạp tập độc lập|
|src/cnn/evaluator.py|Đo CNN|
|src/cnn/model.py|Định nghĩa CNN|
|src/cnn/train.py|Huấn luyện cục bộ|
|tests/test_cnn.py|Kiểm thử cnn|

## 7. Yêu cầu chức năng

- A01 · Vẽ tensor, lên phương án CPU và dự phòng RAM cùng Lũy
- A02 · Tách bộ đọc theo split, kiểm shape lô và đầu ra mô hình
- A03 · Kiểm tra giao tập trước khi học, lưu seed, log và trọng số đã chọn
- A04 · Đọc lại trọng số, đo test ba mức và xuất bảng
- A05 · Đối chiếu log, gửi biểu đồ, minh chứng, chương và slide CNN

## 8. Phi chức năng

Chỉ dùng CAPTCHA tự sinh trong lab cục bộ. Cấm thu ảnh công cộng, kết nối website thật, tự động truy cập, vượt xác thực, né chống bot hoặc cung cấp dịch vụ giải bên ngoài. Khảo sát tự nguyện, có đồng ý, không lưu thông tin nhận dạng. Không tạo số liệu, log, minh chứng hay chữ ký giả. Tên hàm, biến, lớp, module bằng tiếng Anh. Lưu cấu hình và seed, không dùng test để chọn mô hình.

## 9. Đầu vào và đầu ra

|Mã|Nhận|Giao|
|---|---|---|
|A01|Alphabet và kích thước|Thiết kế CNN|
|A02|Thiết kế và smoke|Loader và model|
|A03|Train và validation|Checkpoint nội bộ|
|A04|Checkpoint cố định|CSV CNN|
|A05|Log và CSV|Báo cáo, slide và biểu đồ CNN|

## 10. Giao tiếp

### TEAM01 · Trâm tự kiểm tra [PR #1](https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban/pull/1)

- [ ] Ghi SHA đã đọc, đối chiếu header, khóa, Full và Common, thời gian ms. Common chính thức chỉ dùng test của bản cuối đã khóa. Không ghép khác profile, phiên bản hoặc checksum.
- [ ] Kiểm TC09–11, N×1×64×160 → N×5×32, chỉ số 0–31, chia theo nguồn và lô cuối.
- [ ] Kiểm chọn checkpoint bằng validation, đo gồm chuyển tensor, loại thời gian nạp trọng số.
- [ ] Ghi kết luận bằng tài khoản của mình, nêu điểm còn vướng. Gửi Lũy kết quả kiểm tra máy đã lọc thông tin riêng.

Khi Lũy giao việc sau TEAM01, A01 giao sơ đồ tensor và kế hoạch CPU, batch 16, num_workers 0. Ghi cách đánh giá RAM khi có smoke.

### Giao diện v1

Đối chiếu [chữ ký và lỗi từng hàm](../ARCHITECTURE.md) theo hợp đồng 1.0.0. A01 ghi CPU, batch_size 16 và num_workers 0. A02 đối chiếu sample_id và shape cả lô cuối trên smoke. A03 kiểm TC11 trước khi học. A04 giao Quân CSV cùng mã checkpoint và run_id. Xác nhận header, khóa, Full, Common và ms trong PR L01 trước tích hợp.

Đọc [header và khóa](../DATA_CONTRACT.md), [thứ tự tích hợp](../management/INTEGRATION_PLAN.md) và [giao thức khảo sát](../SURVEY_PROTOCOL.md). Dùng một manifest.csv có split, cùng 15 ID test khóa trước đo. Đơn vị ms, không trộn hai bảng Full và Common. Lưu bản gốc riêng theo run_id. Gửi Lũy phiên bản, lệnh, tệp đầu ra và số lượt lỗi.

## 11. Trình tự

[Trạng thái chính thức](../management/TASK_TRACKER.md)

|Mã|Phụ trách|Hạn|Phụ thuộc|Đầu vào|Các bước|Tệp chính|Đầu ra|Nghiệm thu|
|---|---|---|---|---|---|---|---|---|
|A01|Trâm|Ngày 05|INIT01,L01|Alphabet và kích thước|Vẽ tensor, lên phương án CPU và dự phòng RAM cùng Lũy|config/cnn.json, docs/report/05_cnn.md|Thiết kế CNN|Đầu ra có đủ vị trí và lớp ký tự|
|A02|Trâm|Ngày 08|A01,L02|Thiết kế và smoke|Tách bộ đọc theo split, kiểm shape lô và đầu ra mô hình|src/cnn/dataset.py, src/cnn/model.py, tests/test_cnn.py|Loader và model|TC09–10 đạt|
|A03|Trâm|Ngày 12|A02,L03|Train và validation|Kiểm tra giao tập trước khi học, lưu seed, log và trọng số đã chọn|src/cnn/train.py, models/, evidence/cnn/|Checkpoint nội bộ|TC11 đạt, chọn theo validation, chưa dùng test để chỉnh|
|A04|Trâm|Ngày 13|A03|Checkpoint cố định|Đọc lại trọng số, đo test ba mức và xuất bảng|src/cnn/evaluator.py, evidence/cnn/results.csv|CSV CNN|ID khớp test, ghi rõ lỗi thiếu và ms|
|A05|Trâm|Ngày 16|A04|Log và CSV|Đối chiếu log, gửi biểu đồ, minh chứng, chương và slide CNN|docs/report/05_cnn.md, evidence/cnn/|Báo cáo, slide và biểu đồ CNN|Đối chiếu được cấu hình, biểu đồ và TC09–11|

## 12. Checklist

- [x] A01 · Vẽ tensor, lên phương án CPU và dự phòng RAM cùng Lũy → Thiết kế CNN
- [x] A02 · Tách bộ đọc theo split, kiểm shape lô và đầu ra mô hình → Loader và model
- [x] A03 · Kiểm tra giao tập trước khi học, lưu seed, log và trọng số đã chọn → Checkpoint nội bộ
- [x] A04 · Đọc lại trọng số, đo test ba mức và xuất bảng → CSV CNN
- [x] A05 · Đối chiếu log, gửi biểu đồ, minh chứng, chương và slide CNN → Báo cáo, slide và biểu đồ CNN

## 13. Chạy module

INIT01 chỉ chạy python main.py và kiểm tra import bằng python -c "import src.cnn.train". Sau khi bổ sung điểm vào, lệnh dự kiến là python -m src.cnn.train rồi python -m src.cnn.evaluator. Chưa có CLI chuyên môn.

## 14. Kiểm thử

Từ gốc chạy python -m pytest -v tests/test_cnn.py. Cùng nhóm chạy python -m pytest -v tests/test_integration.py. Thay skip khi có logic thật. Chuẩn bị Arrange, làm Act, so Assert và lưu log.

## 15. Ca kiểm thử

Thực hiện đủ nhánh trong [kế hoạch kiểm thử](../TEST_PLAN.md). Lưu log từng mã tại evidence/tests/ theo hướng dẫn của Lũy, chỉ gửi bản đã rà riêng tư.

|ID|Mục tiêu|Phụ trách|Loại|Điều kiện|Arrange|Act|Assert|Thực tế|Trạng thái|Minh chứng dự kiến|
|---|---|---|---|---|---|---|---|---|---|---|
|TC09|Kích thước CNN|Trâm|Unit|CNN và tập riêng|lô N ảnh|đọc tensor|shape N×1×64×160, nhãn N×5 `int64` (`2` ca trong `test_cnn.py`)|PASS|evidence/tests/approved/A02-A04-cnn-tests.txt|
|TC10|Đầu ra CNN|Trâm|Unit|CNN và tập riêng|lô hợp lệ|chạy forward|shape N×5×32 (`N=16,4,1`), lưu metadata run, kiểm va chạm/thu hồi ghi, từ chối thiếu/sai identity & checksum (`8` ca)|PASS|evidence/tests/approved/A02-A04-cnn-tests.txt|
|TC11|Tách tập|Trâm|Integration|CNN và tập riêng|manifest.csv nhóm theo split|so từng cặp tập, source_id và dấu vết ảnh|0 giao nguồn/pixel, đúng tỷ lệ 80/10/10, đọc ảnh `test` chỉ để kiểm toàn vẹn (không dùng khi học), gắn gốc ảnh loader và chặn `--skip-identity` (`5` ca)|PASS|evidence/tests/approved/A02-A04-cnn-tests.txt|
|TC16|Trước và sau phòng thủ|Cả nhóm|Integration|Đủ ba bảng|manifest, common.csv và ba bảng đã khóa|đối chiếu hai phạm vi và đối chứng E|đạt E, báo chênh lệch không áp đặt chiều|CHƯA ĐO|NOT RUN|evidence/tests/TC16/|

## 16. Nghiệm thu

- A01 · Đầu ra có đủ vị trí và lớp ký tự
- A02 · TC09–10 đạt
- A03 · TC11 đạt, chọn theo validation, chưa dùng test để chỉnh
- A04 · ID khớp test, ghi rõ lỗi thiếu và ms
- A05 · Đối chiếu được cấu hình, biểu đồ và TC09–11

## 17. Bàn giao

Thiết kế CNN, Loader và model, Checkpoint nội bộ, CSV CNN, Báo cáo, slide và biểu đồ CNN. Đính kèm PR và nhật ký tuần. Tự viết chương, gửi slide phần mình cho Quân chậm nhất ngày 16. Cùng hỗ trợ khảo sát, kiểm thử và demo.

## 18. Minh chứng

models/ và evidence/cnn/. Lưu theo evidence/{generator,ocr,cnn,comparison,tests,screenshots}/. Ghi mã nhiệm vụ, ngày, phiên bản, cấu hình, lệnh, tập dữ liệu và kết quả gốc. Tách thư mục mỗi lần chạy, không ghi đè. Che thông tin riêng trước khi chia sẻ. Chỉ dùng kết quả có thể truy lại.

## 19. Báo cáo

- 05_cnn — lý thuyết, kiến trúc, cài đặt, chia tập, huấn luyện, đánh giá

## 20. Vấn đáp

Vì sao cần validation? Giải thích N×5×32 và chọn checkpoint.

## 21. Git và PR

Xem [Git từng bước, xử lý conflict và reviewer](../GIT_WORKFLOW.md). Sau khi PR #1 đã merge và Lũy thông báo, chạy git switch develop, git pull --ff-only rồi git switch -c feature/tram-cnn lần đầu. Kiểm tra git diff, git add từng đường dẫn, git diff --cached, chạy git commit -m "docs(scope): describe changes" với loại, phạm vi và mô tả đúng thay đổi theo Conventional Commits bằng tài khoản mình, git push -u origin feature/tram-cnn. Mở PR vào develop, ghi mã, tác giả, nguồn hỗ trợ, lệnh test và log. Xác nhận sau review trước khi Lũy tích hợp.

## 22. Thời hạn

Theo [kế hoạch](../PROJECT_PLAN.md). A01 Ngày 05, A02 Ngày 08, A03 Ngày 12, A04 Ngày 13, A05 Ngày 16

## 23. Phụ thuộc

A01 cần INIT01,L01, A02 cần A01,L02, A03 cần A02,L03, A04 cần A03, A05 cần A04

## 24. Lỗi thường gặp

Sai shape thì kiểm thứ tự NCHW và alphabet. Nếu hết bộ nhớ, giảm batch và ghi lại cấu hình.

## 25. Yêu cầu hỗ trợ

Khi gặp lỗi, gửi nhóm trưởng mã nhiệm vụ, nhánh, tệp liên quan, môi trường, lệnh và các bước tái hiện. Nêu kết quả mong đợi và lỗi thực tế sau khi loại thông tin riêng. Lũy cùng người phụ trách phân tích nguyên nhân và thống nhất phạm vi sửa. Chủ module phải hiểu thay đổi, kiểm tra lại và ghi kết quả trong PR. Mã nguồn cần được review trước khi tích hợp.
