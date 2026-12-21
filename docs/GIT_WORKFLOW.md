# Git và Pull Request

Repository chính thức https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban

Chỉ thực hiện sau khi được Lũy thông báo. Lũy kiểm tra lịch sử, nhánh mặc định, quyền truy cập và quy tắc thực có trên GitHub trước khi đồng bộ. Không mặc định repo trống hoặc đã có branch protection. Nếu workspace chưa kết nối, dùng bản clone riêng và đối chiếu thay đổi trước khi đưa khung vào. Không ghi đè lịch sử. Lũy điều phối main và develop, chỉ thông báo bắt đầu khi develop sẵn sàng.

## TEAM01 · Kiểm tra PR trước khi tạo nhánh

Mở [PR #1](https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban/pull/1) và [phân công](ASSIGNMENT.md). Kiểm tra tài khoản, nhận lời mời đúng repository nếu đã được mời. Clone được kho công khai chưa chứng minh quyền push. Chỉ gửi username cho Lũy qua kênh riêng. Không chia sẻ token, email hoặc ảnh màn hình chứa đường dẫn cá nhân.

### Lần đầu trên máy từng người

1. Cài Git, đăng nhập GitHub bằng tài khoản của mình, mở PowerShell tại thư mục cha sạch. Nếu đã clone, vào thư mục chứa main.py, bỏ qua hai lệnh đầu và dừng nếu git status --short có thay đổi. Chạy từng dòng, dừng nếu lỗi.

```sh
git clone https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban.git
cd DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban
git remote -v
git status --short
git fetch origin
git switch --detach origin/feature/luy-generator
git rev-parse HEAD
```

2. Kiểm tra origin đúng kho trên và HEAD trùng commit mới nhất ở tab Commits của PR. Mỗi khi PR có cập nhật, kiểm tra cây làm việc sạch rồi chạy lại từ `git fetch origin` đến `git rev-parse HEAD`. Nếu SHA vẫn khác, dừng và báo Lũy. Chế độ detached HEAD chỉ dùng để đọc và kiểm tra. Không commit tại đây. Tự kiểm tra riêng bằng git config user.name và git config user.email. Nếu identity thiếu hoặc sai, đặt trong bản clone bằng git config --local user.name "TÊN CỦA BẠN" và git config --local user.email "NOREPLY ĐÃ XÁC MINH TRONG GITHUB SETTINGS EMAILS" sau khi thay nội dung. Không dùng danh nghĩa người khác. Nếu thiếu develop, báo Lũy.
### Kiểm tra máy Windows và tự review

Cài Python 3.11 x64 và Python Launcher. Kiểm tra py -3.11 --version. Chỉ chạy py -3.11 -m venv .venv nếu chưa có môi trường. Chọn .venv\Scripts\python.exe trong IDE. Làm theo [cài đặt từng bước](../README.md#setup) từ mục phụ thuộc Python, gồm pip, torch CPU rồi requirements.txt. Kiểm nguồn và SHA-256 bộ cài Tesseract theo README, cài cho tài khoản hiện tại kèm eng. Không cần kích hoạt venv hoặc đổi PATH hệ thống.

Chạy từng lệnh sau tại gốc, dừng khi có lỗi. Nếu cài engine ở vị trí khác, thay thư mục trong dòng đầu. Đặt lại PATH phiên mỗi lần mở terminal mới.

```powershell
$ocr = Join-Path $env:LOCALAPPDATA 'Programs\Tesseract-OCR'
$env:Path = "$ocr;$env:Path"
$py = '.\.venv\Scripts\python.exe'
& $py -X utf8 --version
& $py -X utf8 -m pip check
tesseract --version
tesseract --list-langs
& $py -X utf8 -c "import pytesseract as t; print(t.get_tesseract_version()); assert 'eng' in t.get_languages()"
& $py -X utf8 main.py
& $py -X utf8 scripts/check_environment.py
& $py -X utf8 scripts/check_submission.py --mode scaffold
& $py -X utf8 -m pytest -q -o cache_dir=.venv/pytest_cache
git status --short
```

Kết quả dự kiến cho bộ khung hiện tại gồm Python 3.11, Tesseract 5.5.6.20261219 có eng, pip không xung đột, Lab PRESENT, scaffold 89 tệp và 0 lỗi, 16 skipped, Git sạch. Gửi Lũy bản tóm tắt đã lọc gồm SHA, phiên bản, kết quả từng lệnh, lỗi và bước tái hiện. Đừng gửi log thô chứa tên máy. Giữ PENDING khi chưa kiểm chứng.

Trong Files changed, so [hợp đồng](DATA_CONTRACT.md), [API](ARCHITECTURE.md) và mục 10 sổ tay của mình. Chọn Review changes, ghi SHA đã xem, kết luận từng mục, tệp và dòng cần sửa nếu có. Tự chọn Comment khi cần trao đổi, Request changes khi còn lỗi chặn hoặc Approve nếu thực sự đồng ý và có quyền. Kiểm tra lại khi SHA đổi. Lũy ghi xác nhận thiết kế với tư cách tác giả, không tự duyệt PR.

### Sau khi L01 đã merge và Lũy thông báo

Chỉ tiếp tục nếu cây làm việc sạch và PR hiển thị Merged vào develop.

```powershell
git status --short
git fetch origin
git switch develop
git pull --ff-only origin develop
git rev-list --left-right --count HEAD...origin/develop
git log -1 --oneline
```

Kỳ vọng 0 và 0. Đối chiếu SHA tích hợp với Lũy và kiểm tra docs/DATA_CONTRACT.md trên develop có phiên bản 1.0.0 trước khi tạo nhánh. Nếu lệch, có thay đổi chưa lưu hoặc không thể fast-forward, dừng và báo Lũy. Chọn đúng nhánh dưới đây. Thay TEN_NHANH, DUONG_DAN và thông điệp ví dụ trước khi chạy. Dùng git switch TEN_NHANH nếu nhánh đã tồn tại.

|Người|Nhánh|
|---|---|
|Lũy|feature/luy-generator|
|Trung|feature/trung-ocr|
|Trâm|feature/tram-cnn|
|Quân|feature/quan-survey-evaluation|

```sh
git switch -c TEN_NHANH develop
git status -sb
```

Chỉ sau khi đã có thay đổi được giao và kiểm thử mới thực hiện các bước gửi mã sau.

```sh
git diff
git add -- DUONG_DAN
git diff --cached
git commit -m "docs(scope): describe reviewed changes"
git push -u origin TEN_NHANH
```

Trước khi commit, kiểm tra tệp mới trong diff đã stage, chạy test phạm vi và kiểm [chính sách dữ liệu](../data/README.md). Không stage toàn bộ theo thói quen. Mở Pull requests → New pull request, base develop, compare nhánh cá nhân. Ghi mã, tác giả thật, nguồn hỗ trợ, phạm vi, lệnh, kết quả, minh chứng và rủi ro. Chọn reviewer và gửi PR.
Lũy review PR của Trung, Trâm và Quân. PR của Lũy cần ít nhất một thành viên khác phù hợp phạm vi kiểm tra. Chủ module đọc, hiểu, kiểm tra và xác nhận. Không tự động merge khi chưa review, không force push. Lũy điều phối PR develop → main sau kiểm thử tích hợp và nghiệm thu.

## Phạm vi chia sẻ

Chỉ đưa tài liệu kỹ thuật, hướng dẫn, mẫu biểu chưa điền thông tin cá nhân, bản tổng hợp khai báo học phần và minh chứng đã duyệt lên GitHub. Giữ riêng hướng dẫn phát triển cục bộ, nhật ký trao đổi chi tiết, chữ ký và thông tin sinh viên. Tạo bản có thông tin xác nhận trong hồ sơ nộp riêng. Kiểm tra diff và [checklist nộp bài](SUBMISSION_CHECKLIST.md) độc lập với danh sách Git.

## Xung đột và tệp chung

Trên nhánh cá nhân sạch, chạy git fetch origin rồi git merge origin/develop. Khi conflict, xem git status, trao đổi chủ tệp, sửa từng đoạn trong IDE, bỏ dấu conflict, chạy lại test, git add từng tệp, kiểm git diff --cached rồi git merge --continue và cập nhật PR. Nếu chưa thống nhất, dùng git merge --abort trong merge đang dở và báo Lũy.

Lũy quản lý main.py, requirements.txt, hợp đồng, tracker, TEST_PLAN và README. Gửi đề xuất qua PR, chỉ sửa sau phối hợp. Mỗi người sửa chương báo cáo và nhật ký của mình, gửi minh chứng theo mã TC cho Lũy. Quân ghép slide. Nếu gặp lỗi, gửi nhóm trưởng các bước tái hiện và log đã loại thông tin riêng. Chủ module kiểm tra và chịu trách nhiệm về thay đổi. Ghi đóng góp bằng tài khoản thật.

Conventional Commits

- feat(generator): add captcha configuration
- test(generator): add validation tests
- docs(ocr): update experiment notes
- docs(cnn): describe model architecture
- feat(survey): add anonymous survey storage
- fix(integration): resolve interface issue
