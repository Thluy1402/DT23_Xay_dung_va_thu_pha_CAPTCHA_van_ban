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

2. Cài đặt
Giải nén bản nộp hoặc clone như dưới đây. Chạy tại thư mục chứa main.py.
Cài Python 3.11 x64 (https://www.python.org/downloads/windows/) với Python Launcher và Git. Mở PowerShell ở thư mục cha sau khi nhóm đã chia sẻ mã. Nếu đã có bản dự án, bỏ qua hai dòng đầu và mở terminal tại thư mục chứa main.py.

git clone https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban.git
cd DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -X utf8 -m pip --version


Chỉ tạo môi trường khi chưa có .venv. Trong VS Code, cài tiện ích Python, nhấn Ctrl+Shift+P → Python: Select Interpreter → Enter interpreter path, chọn .venv\Scripts\python.exe của bản dự án này. Các lệnh bên dưới gọi trực tiếp interpreter, không cần kích hoạt hay đổi Execution Policy.

### Cài phụ thuộc Python

Bộ phiên bản dành cho Windows x64 và Python 3.11. Bước cài torch chỉ lấy wheel CPU, bước tiếp theo cài đủ các phụ thuộc đã khóa, bao gồm cả phụ thuộc gián tiếp của torch. Dùng kho CPU chính thức của PyTorch (https://pytorch.org/get-started/previous-versions/) cho torch. Các gói trực tiếp còn lại dùng PyPI. Chạy từng lệnh và dừng nếu có lỗi.

.\.venv\Scripts\python.exe -X utf8 -m pip --isolated install --index-url https://pypi.org/simple pip==26.3.1
.\.venv\Scripts\python.exe -X utf8 -m pip --isolated install --index-url https://download.pytorch.org/whl/cpu --no-deps torch==2.12.1+cpu
.\.venv\Scripts\python.exe -X utf8 -m pip --isolated install --index-url https://pypi.org/simple -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 -m pip check


### Engine OCR trên Windows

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

3. Chạy và kiểm thử
.\.venv\Scripts\python.exe -X utf8 main.py
.\.venv\Scripts\python.exe -X utf8 scripts/check_environment.py
.\.venv\Scripts\python.exe -X utf8 scripts/check_submission.py --mode scaffold
.\.venv\Scripts\python.exe -X utf8 -m pytest --collect-only -q
.\.venv\Scripts\python.exe -X utf8 -m pytest -q

main.py hiện chỉ hiển thị trạng thái. Đã thu thập 16 ca và bỏ qua cả 16 vì
chưa triển khai. Xem docs/TEST_PLAN.md. Kiểm tra hồ sơ bằng
.\.venv\Scripts\python.exe -X utf8 scripts/check_submission.py --mode final
Mã thoát 0 chỉ xác nhận chạy được lệnh, cần mở và đối chiếu từng sản phẩm.

4. Tái hiện dự kiến sau khi triển khai
1. Ghi môi trường, seed 42, cấu hình, phông và phiên bản. Chia theo nguồn rồi sinh PNG 160×64, nhãn 5 ký tự. Kiểm SHA-256, manifest.csv duy nhất và common.csv theo data/README.md.
2. Khóa mô hình sau train và validation. Đo test, lưu evidence/ocr/results.csv và evidence/cnn/results.csv kèm run_id.
3. Thu tự nguyện tối thiểu 10 người × cùng 15 ảnh test (5 mỗi mức, thứ tự xáo riêng), lưu data/survey/results.csv cục bộ theo docs/SURVEY_PROTOCOL.md.
4. Tính lại từ đúng bản ghi đã duyệt theo docs/DATA_CONTRACT.md. Tách Full Test Evaluation (máy) và Common Human-Machine Evaluation (15 ID), lưu evidence/comparison/full_test.csv và evidence/comparison/common.csv. Báo accuracy toàn chuỗi, mẫu số, lỗi, trung bình và trung vị ms. Đối chứng Low và High, báo cả Medium. Chưa có lệnh chuyên môn.
Đối chiếu quy tắc chia 80/10/10 theo nguồn, không chỉnh mô hình theo test.
Chỉ dùng ảnh tự sinh trong lab cục bộ. Khảo sát tự nguyện, có đồng thuận.
Không công bố dữ liệu cá nhân hoặc bảng lượt giải thô.

5. Sản phẩm dự kiến
- NhomXX_DT23.zip với XX là số nhóm chính thức.
- main.py, src/, config/, scripts/, requirements.txt, tests/, README.md,
  README.txt, data/ với mẫu an toàn, evidence/ và tài liệu trong docs/.
- BaoCao.pdf 10–20 trang không tính phụ lục, Slide.pdf hoặc Slide.pptx.
- video_demo.mp4 tối đa 5 phút hoặc đường dẫn bên dưới.
- Phân công, nhật ký, xác nhận đóng góp và docs/AI_USAGE.md.
- Phiếu đánh giá đồng đẳng nộp riêng cho giảng viên.

6. Giới hạn và khai báo
Bộ khung đã được duyệt về kỹ thuật. Chưa có chức năng chuyên môn,
dữ liệu, kết quả, báo cáo hoàn chỉnh hoặc video. Danh mục còn chờ đối
chiếu với đề gốc của giảng viên.
Khai báo AI: Codex hỗ trợ tạo khung, kiểm toán, chỉnh tài liệu, cấu hình
và script kiểm tra, hỗ trợ cài đặt và xác minh môi trường Python. Chi tiết phạm vi và trách nhiệm tại docs/AI_USAGE.md.

Video demo: CHƯA CẬP NHẬT
