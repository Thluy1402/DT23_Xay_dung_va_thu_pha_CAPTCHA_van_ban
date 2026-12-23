# Nhật ký review

20/12/2026 · INIT01 · Kiểm tra kỹ thuật, chờ Lũy review.

Đã đối chiếu 91 tệp với danh mục gốc, phần bổ sung và cây README. Biên dịch trong bộ nhớ 35 tệp Python, đọc 4 JSON, kiểm 4 sổ tay × 25 mục và 21 mã phân công đồng nhất. Kiểm tra ban đầu đếm thiếu INIT01 trong số mã dự kiến. Đã sửa phép đếm và chạy lại thành công.

Python 3.11.0 chạy main.py và hai script với mã thoát 0. Môi trường lab INCOMPLETE. Lệnh python -m pytest -q dừng vì thiếu pytest. Kiểm tra tĩnh thấy đủ 16 khai báo skip. TC01–16 NOT RUN. Hồ sơ còn thiếu báo cáo, slide, video và kết quả thật theo kế hoạch.

|Ngày|Mã và PR|Reviewer|Lỗi và vị trí|Người sửa|Kiểm tra lại|Kết luận|
|---|---|---|---|---|---|---|

## INIT02 · 20/12/2026 (ghi hồi cứu)

Kiểm toán chỉ đọc, 0 BLOCKER, 3 HIGH, 9 MEDIUM, 3 LOW. ACCEPTANCE_WITH_MINOR_FIXES. Lũy chưa nghiệm thu.

## INIT03 · 21/12/2026 · Kiểm tra kỹ thuật, chờ Lũy nghiệm thu

RESOLVED áp dụng cho sửa khung và đặc tả, không xác nhận kết quả chuyên môn. Phạm vi hỗ trợ được ghi tại [bản khai báo](../AI_USAGE.md). Các chủ module chưa xác nhận.

|Mã|Mức|Trạng thái|Căn cứ kiểm tra|
|---|---|---|---|
|AUD-001|HIGH|RESOLVED|DATA_CONTRACT 34–41 và TC16 tách Full/Common, mẫu số và trung vị|
|AUD-002|HIGH|RESOLVED|DATA_CONTRACT 16–24, khóa theo bảng và ngoại, TC05/12/14|
|AUD-003|HIGH|RESOLVED|config/captcha.json và TC01–03, ba cặp thông số khác nhau, kiểm pixel dự kiến|
|AUD-004|MEDIUM|RESOLVED|Một manifest có split trong hợp đồng và TC11|
|AUD-005|MEDIUM|RESOLVED|Chấm toàn chuỗi, blank, thiếu, lỗi và ms tại TC06/15|
|AUD-006|MEDIUM|RESOLVED|21 mã, hạn phụ thuộc trước nhiệm vụ, smoke ngày 06 và dự phòng 20–21|
|AUD-007|MEDIUM|DEFERRED_TO_ENV01|Chưa khóa requirements, chờ thử trên môi trường riêng|
|AUD-008|MEDIUM|RESOLVED|Thử comment, ==, >=, <=, ~=, marker, thiếu gói, lệch phiên bản, thiếu parser|
|AUD-009|MEDIUM|RESOLVED|Đã chạy scaffold và final, kiểm kê từng đường dẫn, phân biệt exit code|
|AUD-010|MEDIUM|RESOLVED|Rà quy tắc .gitignore và mô phỏng đường dẫn, chưa kiểm Git thực|
|AUD-011|MEDIUM|RESOLVED|SURVEY_PROTOCOL và nhánh TC12/14 về từ chối, rút lui, trùng và sai trường|
|AUD-012|MEDIUM|RESOLVED|URL khớp ba tài liệu, có reviewer khác, hướng dẫn conflict và tệp chung|
|AUD-013|LOW|RESOLVED|Trung.md dùng chuỗi 23456 thuộc alphabet|
|AUD-014|LOW|RESOLVED|Tracker là nguồn trạng thái, bảng tĩnh khớp bốn sổ tay|
|AUD-015|LOW|RESOLVED|Tách nhật ký chi tiết khỏi bản khai báo tổng hợp|

Đã kiểm cú pháp 35 Python, đọc 4 JSON, đối chiếu cây 91 tệp và 29 thư mục, 70 liên kết nội bộ, 4 sổ tay × 25 mục. Kiểm tra tĩnh 16 hàm có skip và raise, TC01–16 NOT RUN. main.py, check_environment.py và check_submission.py ở cả hai chế độ thoát 0. Lab INCOMPLETE, scaffold READY_FOR_MANUAL_REVIEW, final INCOMPLETE (59 mục). Không cài đặt, không Git, chưa chạy ENV01. Chưa có tài liệu giảng viên để đối chiếu trực tiếp.

## INIT04 · 21/12/2026 · Kiểm tra tài liệu chia sẻ

Khung INIT03 đã được duyệt về kỹ thuật. Chờ Lũy phê duyệt tài liệu INIT04. Đã đối chiếu cây chia sẻ dự kiến gồm 89 tệp, kiểm tra 68 liên kết nội bộ, 21 mã nhiệm vụ và bốn sổ tay. Cú pháp 35 tệp Python hợp lệ. main.py và kiểm kê khung thoát 0, không có mục thiếu trong chế độ scaffold.

Mô phỏng trong bộ nhớ cho kết quả như nhau khi thiếu hai tệp cục bộ. Nếu thiếu bản khai báo học phần, chế độ final báo MISSING. Hồ sơ cuối kỳ vẫn INCOMPLETE. Chưa kiểm tra trên bản clone thực, chưa chạy 16 ca chuyên môn.

## ENV01 · 21/12/2026 · Chờ Lũy nghiệm thu

AUD-007 RESOLVED trên Windows 11 Pro x64, Python 3.11.0, pip 26.3.1. Đã cài trong .venv tách biệt, khóa 9 phụ thuộc trực tiếp và 44 phụ thuộc gián tiếp trong requirements.txt. Cài lại từ tệp khóa trong venv sạch tạm bằng pip --python, dùng cùng máy, nguồn chính thức và bộ nhớ đệm. Cả hai môi trường đều qua pip check và kiểm tra import, ảnh Pillow trong bộ nhớ, phép tính NumPy, DataFrame, FigureCanvasAgg và tensor CPU (1,1,64,160). Tổng sau khi cộng 2 là 20480. CUDA không hoạt động trên bản CPU theo thiết kế.

Đã xác minh tệp Tesseract 5.5.6.20261219 theo metadata và SHA-256 GitHub Releases, cài /CurrentUser, kiểm PE x64, phiên bản, eng và osd. pytesseract đọc ảnh trắng bằng eng ra chuỗi rỗng ở cả hai môi trường. PATH chỉ đặt trong phiên terminal. main.py chạy được, Lab PRESENT, scaffold 89 mục hiện diện, 0 lỗi. Pytest thu 16 ca và bỏ qua cả 16. Không có kết quả chuyên môn.

Lệnh tái lập ở README.md. Trước khi khóa, đã dùng python -m venv .venv, sau đó dùng Python của .venv với -X utf8 -m pip --isolated install --only-binary=:all: --index-url https://pypi.org/simple cho pip --upgrade rồi Pillow numpy pandas matplotlib pytesseract streamlit pytest packaging. Cài torch==2.12.1 từ https://download.pytorch.org/whl/cpu. Lần đầu gặp lỗi mã hóa đường dẫn và proxy, đã chuyển sang UTF-8 và kết nối chính thức được phép, không tắt TLS.

Máy kiểm tra có 4 nhân, 8 luồng, RAM khả dụng lúc đầu khoảng 2,24 GiB. Đề xuất thử batch 16 và nạp theo lô tại L01, đo thực tế trước khi duyệt quy mô. Chưa benchmark CNN hoặc kiểm tra trên máy khác.

## GIT01 · 21/12/2026 · Chờ Lũy phê duyệt

Đối chiếu HEAD công khai với origin/main tại ea254e6 (Initial commit). Đã bảo toàn nội dung làm việc khi nhận lịch sử. Hai tệp có sẵn trên remote là README.md và .gitignore. Trước commit cần đối chiếu số nhóm trên README gốc, các quy tắc Python gốc và xác nhận danh tính tác giả phù hợp cho repository công khai.

Kiểm tra Git thực tế với 30 đường dẫn cần loại trừ và 9 tệp giữ thư mục. Dry-run liệt kê 89 tệp, gồm 2 tệp sửa và 87 tệp mới, không stage thay đổi. Rà soát mẫu thông tin nhạy cảm không phát hiện giá trị cần che trong danh sách chia sẻ. Kiểm tra 72 liên kết nội bộ, 21 mã nhiệm vụ, cấu hình và 53 phiên bản Python. Lab PRESENT khi đặt PATH theo phiên, scaffold 0 lỗi, pip check không xung đột. Pytest thu 16 ca, bỏ qua 16 ca. Chưa kiểm tra quyền ghi bằng push.

21/12/2026 · GIT01 · Đã đối chiếu tài khoản và định dạng noreply của GitHub. Kiểm tra danh tính tác giả và người tạo commit có hiệu lực ở phạm vi local, cấu hình global không đổi. Chưa stage, commit hoặc push.

21/12/2026 · GIT02 · Kiểm tra trước commit trên nền ea254e6. main đồng bộ origin/main, dùng danh tính local noreply. Rà soát 89 tệp chia sẻ, 30 đường dẫn loại trừ, 72 liên kết và 21 mã nhiệm vụ. Lab PRESENT, scaffold 0 lỗi, pip check không phát hiện xung đột. Pytest thu 16 ca, bỏ qua 16 ca. Kết quả phát hành và nghiệm thu được xác nhận riêng sau commit.

21/12/2026 · L01 · Rà soát kỹ thuật tại cee2f3f trên nhánh feature/luy-generator. Khung cũ thiếu kiểu và quy tắc trường. Đã bổ sung đặc tả, đối chiếu 18 chữ ký và chủ tệp, 21 mã việc và TC01–16. Kiểm cú pháp 35 tệp, import 26 module src, 4 JSON, 82 liên kết nội bộ kể cả tài liệu cục bộ. main in trạng thái, Lab PRESENT, scaffold 89 tệp 0 lỗi, pip check sạch. Pytest bỏ qua 16 ca. Lũy điều phối review, chờ bốn xác nhận trong PR.

21/12/2026 · L01 · Lũy duyệt thiết kế. Làm rõ mã bản dữ liệu, nguồn common chính thức và thời gian đo từng ảnh. Chờ nhóm xác nhận header, khóa, hai phạm vi và ms trong PR.

21/12/2026 · TEAM01 · GitHub báo PR #1 mở tại 7f2d2c6 vào develop, mergeable, chưa có review hoặc luồng review. Lũy điều phối. Đã sửa hướng dẫn thời điểm tạo nhánh và kiểm tra trùng trong sổ tay Quân. Chờ từng người kiểm tra trên máy riêng và tự review.

21/12/2026 · L02 · Đồng bộ fast-forward tới e57fcc9. Ban đầu 11 ca mới gặp NotImplementedError. Sau triển khai 11 đạt, 12 bỏ qua toàn dự án. Kiểm 150 PNG và tái tạo 153/153 tệp trùng byte. Đã sửa ký tự tiêu đề thiếu glyph trên bảng minh chứng. Chờ ba bên kiểm đọc và Lũy nghiệm thu.

22/12/2026 · Review L02 · Codex kiểm tra theo yêu cầu Lũy. MEDIUM — lỗi ghi để lại smoke dở. LOW — kích thước và độ dài nhận số thực, trạng thái TC trong sổ tay cũ. Đã sửa và kiểm lại. Pytest từ 11 đạt lên 17 đạt, 12 bỏ qua. Clone tạm kèm thay đổi L02, dùng môi trường hiện có, 152 tệp dữ liệu trùng, metadata chỉ khác băm mã nguồn. Giữ nguyên bộ gốc. main.py vẫn in INIT01, chờ phê duyệt riêng.

22/12/2026 · L02-R04 · Lũy duyệt sửa hiển thị main.py. Generator báo SMOKE_READY, common và tích hợp vẫn NOT_IMPLEMENTED. Hai bản sao minh chứng được duyệt để chia sẻ. Chờ từng thành viên xác nhận tương thích.

22/12/2026 · L03 · PR #2 đã merge tại 95bb4ec trước review nhóm. Sau khi khôi phục, test_dataset.py còn nguyên. Đã mở rộng builder và chạy toàn bộ pytest với DT23_FULL_TEST=1, 32 đạt, 12 bỏ qua. Full có 5.000 nguồn, 15.000 ảnh, common 5 mỗi mức. Tái tạo cục bộ độc lập khớp 15.002 tệp dữ liệu và 1 metadata, tổng 15.003 tệp. Smoke giữ nguyên. Chưa đối chiếu trên máy khác. TC05 còn phần khóa bảng máy.

22/12/2026 · Review L03 · Chưa duyệt đánh giá chính thức. 150 ảnh smoke có trong full, gồm 120 train, 9 validation và 21 test. Common không giao smoke. Đề xuất loại nhãn smoke khỏi luồng full và kiểm trùng pixel độc lập, chờ Lũy. Giữ nguyên builder và dữ liệu. Trong thư mục tạm, hai tiến trình tranh khóa bị chặn đúng, khóa tồn đọng ngăn dùng bộ dở. Lỗi kép khi rollback có thể để lại thành phần dù khóa đã giải phóng. Đổi chỗ hai PNG và tính lại metadata cục bộ có thể qua validator, dataset_version khác tham chiếu. Cần đối chiếu độc lập. Pytest nhanh trước và sau là 31 và 34 đạt, cùng 13 bỏ qua. Lần full trước review là 32 đạt, 12 bỏ qua.

22/12/2026 · L03-FINAL · Lũy duyệt PA1. Codex tái hiện ba ca thất bại trước sửa. L03-V01/V02 kiểm pixel dựng lại và tham chiếu độc lập, từ chối tráo ảnh đã băm lại. L03-P01/L01 giữ khóa và dấu phục hồi khi lỗi kép, ghi PID, giờ UTC, profile. Full bf488be7 có 0 nhãn và 0 pixel digest giao smoke. Tái tạo khớp 15.003 tệp. DT23_FULL_TEST=1 đạt 38, bỏ qua 12. TC05 PARTIAL, chờ khóa bảng máy. Minh chứng cục bộ tại evidence/generator/L03-FINAL/ và evidence/tests/L03-FINAL-pytest.txt. Chờ Lũy nghiệm thu.

22/12/2026 · L03-GIT · Lũy nghiệm thu L03-FINAL. Kiểm lại 15.003 tệp full, 153 tệp smoke và 15.003 tệp lịch sử. Kiểm nhanh 37 đạt, 13 bỏ qua. Không chạy lại full roundtrip. Log công bố thuộc L03-FINAL (38 đạt, 12 bỏ qua). Xác minh trên ba máy thành viên PENDING.

L04A · Lũy phụ trách, Codex thực hiện. Trước sửa, Common chưa triển khai và test mới lỗi import normalize. Sau sửa, quick pytest đạt 99, bỏ qua 13 gồm symlink thiếu quyền, roundtrip full và TC06–16. Junction thoát gốc bị chặn. TC05 PASS với fixture khóa máy và đối chiếu hai profile. Chờ Lũy review.

L04A-REVIEW · Codex tái hiện 3 lỗi bảng rỗng, sửa và kiểm lại. Quick pytest 121 đạt, 13 bỏ qua. TC05 PASS. Windows không cho tạo symlink, ca junction đạt. Tỷ lệ 2/3 ghi 66.67 chưa qua kiểm tra trước làm tròn. Chờ Lũy quyết định quy tắc xuất số.

L04A-GIT · Lũy duyệt báo cáo và Summary PA1. Common 84 đạt, 1 bỏ qua. Quick pytest 122 đạt, 13 bỏ qua gồm symlink, full roundtrip và TC06–16. TC05 PASS. Đã xác minh lại full, smoke và lịch sử, không sinh lại full. Kết quả trước sửa bảng rỗng có trong review.json ở dạng tổng kết, không có log thô riêng. Chờ review mã trên PR.

L04B-01 · V7-01 HIGH. Trước sửa, reader nhận kết quả thiếu log, log sai checksum và trạng thái chưa hoàn tất. Sau sửa, kiểm lại 8 bộ smoke cho kết quả nhận 1 bộ hợp lệ, từ chối 7 bộ lỗi. Đối chiếu 6 nhóm Full Test và 9 nhóm Common theo PA1. Chờ Lũy review và xác minh số người độc lập trước khi nghiệm thu TC16.

L04B-FIX-02 · Bộ hồi quy OCR kèm probe chuyển từ 11 lỗi và 31 đạt sang 42 đạt. Đối chiếu 15 nhóm và kiểm đơn vị hai biểu đồ đạt. TC16 còn thiếu bằng chứng độc lập.
