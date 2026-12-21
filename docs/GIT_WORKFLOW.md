# Git và Pull Request

Repository chính thức https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban

Chỉ thực hiện sau khi được Lũy thông báo. Lũy kiểm tra lịch sử, nhánh mặc định, quyền truy cập và quy tắc thực có trên GitHub trước khi đồng bộ. Không mặc định repo trống hoặc đã có branch protection. Nếu workspace chưa kết nối, dùng bản clone riêng và đối chiếu thay đổi trước khi đưa khung vào. Không ghi đè lịch sử. Lũy điều phối main và develop, chỉ thông báo bắt đầu khi develop sẵn sàng.

## Lần đầu trên máy từng người

1. Cài Git, đăng nhập GitHub bằng tài khoản của mình, nhận lời mời. Mở terminal tại thư mục cha sạch. Chạy từng dòng, dừng nếu lỗi.

```sh
git clone https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban.git
cd DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban
git remote -v
git config user.name
git config user.email
git fetch origin
git switch develop
git pull --ff-only origin develop
```

2. Nếu identity thiếu hoặc sai, đặt trong bản clone bằng git config --local user.name "TÊN CỦA BẠN" và git config --local user.email "EMAIL GITHUB CỦA BẠN" sau khi thay nội dung. Không dùng danh nghĩa người khác. Nếu thiếu develop, báo Lũy.
3. Chọn đúng nhánh dưới đây. Thay TEN_NHANH, DUONG_DAN và thông điệp ví dụ trước khi chạy. Dùng git switch TEN_NHANH nếu nhánh đã tồn tại.

|Người|Nhánh|
|---|---|
|Lũy|feature/luy-generator|
|Trung|feature/trung-ocr|
|Trâm|feature/tram-cnn|
|Quân|feature/quan-survey-evaluation|

```sh
git switch -c TEN_NHANH
git status --short
git diff
git add -- DUONG_DAN
git diff --cached
git commit -m "docs(scope): describe reviewed changes"
git push -u origin TEN_NHANH
```

4. Trước khi commit, kiểm tra tệp mới trong diff đã stage, chạy test phạm vi và kiểm [chính sách dữ liệu](../data/README.md). Không stage toàn bộ theo thói quen. Mở Pull requests → New pull request, base develop, compare nhánh cá nhân. Ghi mã, tác giả thật, nguồn hỗ trợ, phạm vi, lệnh, kết quả, minh chứng và rủi ro. Chọn reviewer và gửi PR.
5. Lũy review PR của Trung, Trâm và Quân. PR của Lũy cần ít nhất một thành viên khác phù hợp phạm vi kiểm tra. Chủ module đọc, hiểu, kiểm tra và xác nhận. Không tự động merge khi chưa review, không force push. Lũy điều phối PR develop → main sau kiểm thử tích hợp và nghiệm thu.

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
