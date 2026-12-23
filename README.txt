HƯỚNG DẪN CHO GIẢNG VIÊN
An toàn Thông tin · 31221010
ĐT23 – Xây dựng và thử phá CAPTCHA văn bản
CAPTCHA Security Lab
https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban

Nhóm thực hiện gồm Lũy (nhóm trưởng), Trung, Trâm và Quân.
Họ tên đầy đủ, MSSV, số nhóm và hạn nộp — CHƯA CẬP NHẬT.

1. Môi trường
Windows 11 Pro 64-bit build 22621, Python 3.11.0, pip 26.3.1 trong .venv.
pillow==13.0.0, pytesseract==0.3.13, torch==2.12.1+cpu, numpy==2.4.6, pandas==3.1.2, matplotlib==3.11.2, streamlit==1.68.0, pytest==9.2.0, packaging==26.4.
requirements.txt khóa cả phụ thuộc gián tiếp cho Windows x64. Tesseract là
chương trình riêng. Đã xác minh Tesseract 5.5.6.20261219 x64 và eng trên máy kiểm tra.

2. Lấy mã và cài đặt
Bản tích hợp nằm trên develop. Nhánh mặc định main ở cee2f3f khi kiểm tra và dự kiến nhận bản phát hành cuối sau nghiệm thu. Clone mặc định có thể lấy mã cũ. Để tái lập đúng phiên bản đã kiểm tra, dùng một thư mục cha mới trong PowerShell với Git và Python 3.11 x64 (https://www.python.org/downloads/windows/) có Python Launcher. Dừng nếu một lệnh lỗi. Lưu hướng dẫn này trước khi chuyển về commit cũ vì README tại mốc đó chưa có các bước dưới đây.

git clone --branch develop https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban.git
Set-Location DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban
git switch --detach ad55033c266ddc67b7915a71efb68cf98a75abfe
git rev-parse HEAD

HEAD phải khớp đủ 40 ký tự trong lệnh trên. Đây là bản chỉ dùng để tái lập. Muốn xem đầu nhánh develop hiện tại, bỏ bước switch trong bản clone mới và ghi lại SHA thực tế. Với gói giải nén đã xác minh, bỏ khối Git. Luôn chạy tại thư mục chứa main.py. Không chuyển nhánh trong thư mục đang có công việc chưa lưu.

Python 3.11 trên Windows

py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -X utf8 -m pip --version

Chỉ tạo môi trường khi chưa có .venv. Trong VS Code, cài tiện ích Python, nhấn Ctrl+Shift+P → Python: Select Interpreter → Enter interpreter path, chọn .venv\Scripts\python.exe của bản dự án này. Các lệnh bên dưới gọi trực tiếp interpreter, không cần kích hoạt hay đổi Execution Policy.

Cài phụ thuộc Python

Bộ phiên bản dành cho Windows x64 và Python 3.11. Bước cài torch chỉ lấy wheel CPU, bước tiếp theo cài đủ các phụ thuộc đã khóa, bao gồm cả phụ thuộc gián tiếp của torch. Dùng kho CPU chính thức của PyTorch (https://pytorch.org/get-started/previous-versions/) cho torch. Các gói trực tiếp còn lại dùng PyPI. Chạy từng lệnh và dừng nếu có lỗi.

.\.venv\Scripts\python.exe -X utf8 -m pip --isolated install --index-url https://pypi.org/simple pip==26.3.1
.\.venv\Scripts\python.exe -X utf8 -m pip --isolated install --index-url https://download.pytorch.org/whl/cpu --no-deps torch==2.12.1+cpu
.\.venv\Scripts\python.exe -X utf8 -m pip --isolated install --index-url https://pypi.org/simple -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 -m pip check

Engine OCR trên Windows

pytesseract là thư viện Python. Engine Tesseract cần được cài riêng một lần trên mỗi máy. Tài liệu Tesseract (https://tesseract-ocr.github.io/tessdoc/Installation.html) dẫn đến UB Mannheim (https://github.com/UB-Mannheim/tesseract/wiki), từ đó đến danh sách bộ cài Windows (https://github.com/stweil/tesseract/wiki).

1. Tải bộ cài Windows x64 5.5.6.20261219 (https://github.com/tesseract-ocr/tesseract/releases/download/5.5.6/tesseract-ocr-w64-setup-5.5.6.20261219.exe) từ GitHub Releases chính thức. Tại thư mục tải về, dùng PowerShell kiểm tra tệp.

$f = Get-Item .\tesseract-ocr-w64-setup-5.5.6.20261219.exe
$f.VersionInfo.ProductVersion
(Get-FileHash $f.FullName -Algorithm SHA256).Hash

2. Phiên bản phải là 5.5.6.20261219 và SHA-256 phải khớp 094084a2c183be3b2d834ae5e15a942ebb85695ea164b1364e50d650c931d7e8. Bản này không có chữ ký Authenticode. Nếu nguồn, phiên bản hoặc mã băm khác, dừng và báo nhóm trưởng.
3. Nếu đã có engine, kiểm tra trước khi cài lại. Trên máy mới, chọn cài cho người dùng hiện tại (Current User), thư mục riêng mới %LOCALAPPDATA%\Programs\Tesseract-OCR, giữ dữ liệu tiếng Anh. Nếu trình cài yêu cầu nâng quyền, dừng và báo nhóm trưởng. Không sửa PATH hệ thống hoặc tắt bảo vệ Windows.
4. Quay về thư mục dự án. Chạy hai dòng đầu mỗi lần mở terminal PowerShell mới. Nếu cài tại vị trí khác, đặt $ocr thành thư mục thực tế chứa tesseract.exe. Biến này chỉ có hiệu lực trong phiên hiện tại.

$ocr = Join-Path $env:LOCALAPPDATA 'Programs\Tesseract-OCR'
$env:Path = "$ocr;$env:Path"
where.exe tesseract
tesseract --version
tesseract --list-langs
.\.venv\Scripts\python.exe -X utf8 -c "import pytesseract as t; print(t.get_tesseract_version(), t.get_languages()); assert 'eng' in t.get_languages()"

Kỳ vọng phiên bản 5.5.6.20261219 và danh sách có eng. Nếu thiếu eng, kiểm tra tệp tessdata\eng.traineddata trong thư mục cài và thành phần English. Nếu không tìm thấy chương trình, kiểm tra lại $ocr và chạy trong cùng terminal. Nếu thiếu gói, kiểm tra đường dẫn pip ở trên và cài lại đúng môi trường. Nếu báo thiếu torch có hậu tố +cpu, chạy bước kho CPU trước. Dùng -X utf8 khi đường dẫn tiếng Việt gây lỗi mã hóa. Khi gặp lỗi chứng chỉ, kiểm tra kết nối và chứng chỉ với quản trị viên, giữ kiểm tra TLS bật.

3. Hướng dẫn chạy

Chọn cách trình diễn

- Xem kết quả đã lưu — Mở bảng và biểu đồ L04B (evidence/tests/approved/L04B/README.md) ngay trong repo. Không cần Python hay dữ liệu riêng.
- Xem trạng thái và trợ giúp — Python 3.11. main.py là CLI. Giao diện khảo sát dùng lệnh Streamlit riêng.
- Thử khảo sát cục bộ — Các gói Python và bộ smoke 150 ảnh. Chỉ dùng dữ liệu thử.
- Tạo lại bảng so sánh — Bộ full 15.000 ảnh đã xác minh và bốn tệp bàn giao đúng SHA. Không huấn luyện hay gọi Tesseract để đọc lại kết quả.
- Thực thi nhận dạng OCR — Cần engine Tesseract và eng bên cạnh pytesseract. Không cần chạy lại thực nghiệm để demo.

Chạy sau khi tạo .venv. Biến $py dùng lại trong các phần bên dưới. Đặt lại biến mỗi khi mở PowerShell mới, kể cả terminal chạy suite.

$py = '.\.venv\Scripts\python.exe'
& $py -X utf8 main.py
& $py -X utf8 main.py --help

Dữ liệu ngoài Git

Git không chứa bộ ảnh đầy đủ, checkpoint hoặc khảo sát thô. Nếu được cấp dữ liệu, giữ nguyên cây thư mục theo hướng dẫn dữ liệu (data/README.md). Mỗi bộ gồm images/, manifest.csv, common.csv và metadata.json. Smoke ở data/captchas/smoke/, full ở data/captchas/. Đường dẫn ảnh tính từ gốc dự án.

Chọn đúng một profile. Chỉ sinh khi chưa có bộ tương ứng trong bản làm việc riêng. Nếu đã có dữ liệu, bỏ qua khối sinh và chỉ xác minh. Không chạy đồng thời, ghi đè hoặc tự xóa khóa.

Sinh smoke để thử giao diện
& $py -X utf8 -m src.generator.dataset_builder --profile smoke

Sinh full khi cần tái lập bảng so sánh
& $py -X utf8 -m src.generator.dataset_builder --profile full

Xác minh riêng bộ đang có. Đối chiếu toàn bộ phiên bản theo data/README.md, smoke bắt đầu bằng smoke-07ef1688 và full PA1-v1 bằng full-bf488be7. Nếu lệch, giữ nguyên bộ lỗi, dừng ghép, kiểm tra phiên bản mã, Pillow, FreeType, phông và cấu hình. Không sửa checksum.

& $py -X utf8 -m src.generator.dataset_builder --profile smoke --verify

& $py -X utf8 -m src.generator.dataset_builder --profile full --verify

Demo Streamlit với smoke

Mở terminal riêng ở gốc bản thử không có thông tin kết nối dịch vụ, biến triển khai hay dữ liệu khảo sát thật. Chọn cổng trống nếu 8501 đang bận.

.\.venv\Scripts\python.exe -X utf8 -m streamlit run src/ui/app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true

Mở http://127.0.0.1:8501, chọn Chạy thử và Khảo sát. Kiểm tra đồng ý hoặc từ chối, trả lời 15 ảnh rồi xác nhận, sau đó xem Thống kê. Có thể rút lui trước xác nhận. Dữ liệu thử ghi dưới data/survey/smoke/. Dừng bằng Ctrl+C. Không mở khảo sát thật để demo. Khi thiếu ảnh, dùng các biểu đồ đã duyệt bên trên.

So sánh từ hiện vật đã khóa

Chỉ dành cho người có quyền truy cập. Theo bố trí mặc định, đặt DT23_HANDOFF cạnh thư mục dự án, ngoài Git. Giữ nguyên tên và byte của các tệp sau.

DT23_HANDOFF/
  Trung_OCR/results_v3.csv
  Trung_OCR/results_v3.metadata.json
  Tram_CNN/L05_cnn_handoff.zip
  Quan_Survey/Human-FINAL-v2.zip

ZIP CNN đã chứa checkpoint cnn_best.pt, cấu hình và kết quả run full_l03_seed42_py311_f5. ZIP Human chứa bản xuất và sổ phiên. Không giải nén vào repo. So SHA-256 theo tên tệp trong audit (evidence/tests/approved/L04B/audit.json). Nếu thiếu hoặc sai, dừng và xin đúng bộ được cấp. Không dùng dữ liệu thay thế. Sau khi xác minh full, chạy với thư mục đầu ra mới.

& $py -X utf8 main.py --handoff ../DT23_HANDOFF --output evidence/comparison/preliminary

Nếu đặt nơi khác, thay đối số --handoff bằng thư mục gốc thực tế. Đầu ra gồm full_test.csv và common.csv, hai PNG cùng tên và report.json. Chỉ công bố bản tổng hợp đã rà soát. Không đưa report.json nội bộ, tệp bàn giao, thông tin mời hay đáp án lên Git.

Hướng dẫn kiểm thử

Sau khi cài các gói, các lệnh sau dùng được trên clone chưa có ảnh và tệp bàn giao. Kiểm tra môi trường báo INCOMPLETE nếu thiếu Tesseract trên PATH.

& $py -X utf8 scripts/check_environment.py
& $py -X utf8 scripts/check_submission.py --mode scaffold
& $py -X utf8 -m pytest --collect-only -q
& $py -X utf8 -m pytest tests/test_ocr_bundle.py tests/test_metrics.py -q

Chạy suite có dữ liệu trong terminal riêng sau khi chuẩn bị cả hai profile, Tesseract và bộ bàn giao trên. TC06 đọc bản sao nguyên byte của results_v3.csv và results_v3.metadata.json lần lượt tại evidence/ocr/results.csv và evidence/ocr/results.metadata.json. Nếu tệp đích đã có, kiểm SHA trước và dừng khi khác. Không ghi đè. Hai biến môi trường dưới đây chỉ dùng trong phiên kiểm thử. DT23_FULL_TEST=1 bật roundtrip tạm thời, cần thêm thời gian và dung lượng.

$py = '.\.venv\Scripts\python.exe'
$env:DT23_HANDOFF = (Resolve-Path ../DT23_HANDOFF).Path
$env:DT23_FULL_TEST = '1'
& $py -X utf8 -m pytest -q -rs --tb=short -p no:cacheprovider

Theo kế hoạch kiểm thử (docs/TEST_PLAN.md), TC16 chính thức cần DT23_COORDINATOR_RECORD trỏ tới hồ sơ đối soát riêng đã kiểm chứng theo giao thức (docs/SURVEY_PROTOCOL.md). Khi chưa có, giữ SKIPPED, không tạo ánh xạ từ UUID. Log L04B (evidence/tests/approved/L04B/full.txt) ghi 241 đạt, 0 lỗi, 2 bỏ qua (symlink Windows và TC16). Kết quả phụ thuộc nền tảng và hiện vật.

& $py -X utf8 scripts/check_submission.py --mode final

Mã thoát 0 chỉ xác nhận đã kiểm kê. Kiểm riêng sản phẩm và đường dẫn trong checklist (docs/SUBMISSION_CHECKLIST.md). Thư mục preliminary không tự đáp ứng các đường dẫn cố định của bộ nộp.

4. Trạng thái dự án

Bản tích hợp đã có Generator, OCR, CNN, khảo sát và thống kê. Kết quả sơ bộ (evidence/tests/approved/L04B/README.md) trên Common gồm Human 159/165, OCR 1/15 và CNN 15/15. Full Test gồm OCR 286/1.500 và CNN 1.494/1.500. Không nhân số dự đoán máy theo số phiên.

Có 11 phiên, 165 lượt hợp lệ. Điều phối viên xác nhận 11 người khác nhau. Đối soát độc lập còn chờ, TC16 chưa đạt nghiệm thu chính thức. Xem minh chứng train (evidence/generator/approved/L03/L03-train.png) và mẫu smoke (evidence/generator/approved/L02-smoke.png).

Hồ sơ học phần và demo

Theo “Danh mục 30 đề tài báo cáo cuối kỳ – An toàn Thông tin (31221010)”, ĐT23 trang 9–10 và quy định trang 12–15, nhóm nộp NhomXX_DT23.zip với số nhóm thật. Cần mã nguồn, cấu hình, kiểm thử, dữ liệu mẫu, minh chứng, hướng dẫn và các sản phẩm sau.

- BaoCao.pdf 10–20 trang không tính phụ lục, Slide.pdf hoặc Slide.pptx. Ghi nguồn theo IEEE hoặc APA, khai báo AI và đóng góp có xác nhận.
- Nộp video_demo.mp4 tối đa 5 phút. Nếu tệp quá lớn, ghi đường dẫn có quyền xem trong README.txt. Khi thuyết trình, demo trực tiếp chức năng chính và một kịch bản tấn công–phòng thủ trong lab. Chỉ dùng video thay demo khi môi trường gặp lỗi.
- Kèm mã sinh ảnh, OCR, CNN, bảng tỷ lệ theo mức, thời gian so sánh người và máy cùng dữ liệu khảo sát đã đồng ý và ẩn danh. Đề yêu cầu ít nhất 10 người. Bảng đối soát riêng của nhóm không thuộc bản công khai.

Dữ liệu mẫu và tệp được phép giao cho giảng viên cần chuẩn bị riêng. Không đưa định danh cá nhân, sổ phiên, khóa, mật khẩu hay dữ liệu thô lên GitHub. Bản clone không phải gói nộp hoàn chỉnh.

5. Khai báo và bàn giao
Khai báo AI: Codex hỗ trợ khởi tạo, mã nguồn, kiểm thử, rà soát, tích hợp, phân tích kết quả và tài liệu. Phạm vi từng phần và trách nhiệm của thành viên ghi trong docs/AI_USAGE.md.
Khi đối chiếu kết quả dùng docs/DATA_CONTRACT.md, docs/TEST_PLAN.md và evidence/tests/approved/L04B/audit.json. Mọi phép đo mới cần tách khỏi số liệu đã khóa. Lịch sử Git hoặc nhật ký tuần minh chứng phần việc. Phiếu đánh giá đồng đẳng nộp riêng cho giảng viên.

Video demo: CHƯA CẬP NHẬT
