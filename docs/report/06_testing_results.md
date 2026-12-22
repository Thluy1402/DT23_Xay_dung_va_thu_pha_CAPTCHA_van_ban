# 06 · Thử nghiệm khảo sát và tổng hợp kết quả

**Trần Thế Quân · DT23 · 22/12/2026**

## Môi trường và thiết kế

Chạy tại máy Windows với Python 3.11 và Streamlit 1.68.0. Bộ smoke có 15 ảnh test. Ứng dụng xác minh bộ ảnh, xáo thứ tự theo phiên, gán UUID4 và chấm trên máy chủ. Từ lúc gửi ảnh cho Streamlit đến lúc máy chủ nhận biểu mẫu, đồng hồ đơn điệu đo khoảng thời gian bằng nano giây rồi đổi sang ms. Phép đo chưa xác định chính xác thời điểm trình duyệt vẽ xong ảnh.

Ứng dụng đăng ký mã phiên khi người dùng đồng ý. Các lượt đang nhập chỉ nằm trong bộ nhớ. Khi người dùng xác nhận, cơ sở dữ liệu chốt trạng thái và 15 lượt trong một giao dịch. Tải lại trình duyệt trước khi xác nhận làm mất tiến độ. Nếu mất phản hồi sau khi xác nhận, giữ nguyên tab để đối soát và thử lại.

## Kiểm tra hồi quy

Chạy từ thư mục chứa main.py bằng `python -X utf8 -m pytest -q --tb=short`. Kiểm tra riêng bằng `python -m pytest tests/test_survey.py tests/test_metrics.py -v`.

|Ca|Nội dung kiểm tra|
|---|---|
|TC12|Chuẩn hóa chuỗi, chấm đúng, ghi lại cùng lượt và từ chối lượt trùng khóa.|
|TC13|Nhập sai và bỏ trống đều tính sai, phân biệt hai trạng thái.|
|TC14|Đồng thuận, từ chối, UUID, mức ảnh, thời gian, trường được phép, rút lui và lưu phiên.|
|TC15|Mẫu số, lỗi kỹ thuật, nhóm thiếu, phiên mất hết lượt, thời gian chẵn/lẻ và tách 6/9 nhóm.|

AppTest thực thi giao diện Streamlit trong Python. Đã kiểm tra giao diện trong Chrome bằng Playwright, gồm màn hình đồng ý, ảnh chạy thử và biểu đồ chính thức. Chưa xác minh được các bản sao nằm ngoài phạm vi máy và dịch vụ khảo sát.

## Quan sát từ dữ liệu chạy thử có sẵn

Nguồn cục bộ là `data/survey/smoke/results.csv` và `results.metadata.json`. Bảng làm tròn đến 0,1 ms.

|Mức|Hợp lệ|Trống|Đúng|Trung bình (ms)|Trung vị (ms)|
|---|---:|---:|---:|---:|---:|
|Low|5|5|0|340,6|250,0|
|Medium|5|5|0|310,0|235,0|
|High|5|5|0|481,4|375,0|

Cả 15 lượt đều trống nên thời gian chỉ phản ánh thao tác gửi trống. Không có cơ sở đo khả năng đọc hay ảnh hưởng của nhiễu từ phiên này.

## Trạng thái thực nghiệm

### Khảo sát sơ bộ trên bộ chính thức

Hai phiên cục bộ và bảy phiên Render dùng cùng 15 ID Common PA1-v1. Sau chuyển đổi, đối chiếu từng dòng với bản trước sửa cho thấy còn đủ 30 lượt cục bộ và 105 lượt Render. Không có phiên trùng giữa hai nguồn. Không đưa dữ liệu smoke vào kết quả.

|Mức|Đúng|Sai có nhập|Trống|Tỷ lệ đúng|Trung bình (ms)|Trung vị (ms)|
|---|---:|---:|---:|---:|---:|---:|
|Low|45/45|0|0|100%|7.100,6|6.582,5|
|Medium|45/45|0|0|100%|7.051,4|6.650,8|
|High|42/45|2|1|93,33%|8.115,2|7.188,0|
|Tổng|132/135|2|1|97,78%|7.422,4|6.732,2|

**Q03 chưa đạt điều kiện nghiệm thu.** Có 9 phiên hoàn tất, 135/150 lượt hợp lệ, không có vị trí thiếu trong chín phiên đã ghi nhận. Hai lần rút lui cục bộ không tính vào mẫu số. Sổ được khởi tạo từ các nguồn cũ nên không chứng minh được số người riêng biệt hay phát hiện phiên đã biến mất trước thời điểm chuyển đổi. Đợt khảo sát đang tạm dừng. Không công bố đây là so sánh chính thức ba phương pháp.

### Đối soát sau review PR #6

|Mã|Kiểm tra|Kết quả|
|---|---|---|
|F6-1|Dùng lại một phiên smoke trên PostgreSQL 18 tạm, TLS, gây mất phản hồi sau commit và thử rút lui rồi gửi lại|Đọc lại trạng thái đã chốt, không tăng lượt rút lui hoặc ghi trùng. SQLite thử thêm rollback trước commit.|
|F6-2|Thiếu trường định danh, tráo run, đổi CSV hoặc sổ phiên sau khi xuất|Từ chối đầu vào. Đối chiếu thành công hai gói Human cục bộ và Render.|
|F6-3|Trong DB tạm, giữ sổ và bỏ khối lượt của bản smoke. Kiểm tra ngưỡng bằng số đếm riêng.|Báo 15 vị trí thiếu. Thiếu xác nhận người, trùng người hoặc thiếu lượt đều chặn nghiệm thu.|
|F6-4|Giả lập lỗi ghi bảng thứ hai và lỗi công bố CSV chạy thử|Không xuất thư mục báo cáo dở dang. Không ghi đè báo cáo cũ. Gói Human tải về chứa cả dữ liệu, sổ và metadata.|
|F6-5|Kiểm tra trang công khai Render, xác thực xuất, tải ZIP và đăng xuất|Trang khảo sát tạm dừng. Sau đăng xuất trình duyệt quay về màn hình nhập khóa. Hai tệp đại diện trên máy không còn quyền chung Everyone, Users, Authenticated Users.|
|F6-6|Kiểm tra kiểu trả về và video trong lịch sử|Có `render() -> None`. Video chỉ có một luồng H.264, không có âm thanh.|

Video dài 63 giây, 24 hình/giây. Tệp trên máy khớp blob Git `f890fafb54ffa4e612450f0dc7c05d0b8ad5c75b` tại commit `87c2b67`. Đã xem cả chín cảnh tĩnh và hai khung có biến động ở 10,42 và 20,83 giây, đồng thời so sánh tự động 1.512 khung với ảnh nguồn. Đoạn 0–14 giây có tên tác giả và màn hình đồng thuận. Đoạn 14–28 giây hiển thị ảnh smoke. Đoạn 28–63 giây có bảng tổng hợp cũ của hai phiên. Không thấy thông tin người tham gia, khóa, URL mời hoặc CSV cá nhân. Không sử dụng video làm minh chứng kết quả mới. Tệp vẫn nằm trong lịch sử Git, không có trong bản nộp hiện tại.

### Bằng chứng CNN đã công bố trong nhóm

Theo [báo cáo A04 của Trâm tại commit 091729a](https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban/blob/091729afefc001ddfa71f63109707cefa7e3d87f/evidence/cnn/approved/A01-A05-full-summary.txt), lần chạy `full_l03_seed42` trên PA1-v1 có kết quả sau.

|Phạm vi|Đúng toàn chuỗi|Tỷ lệ|Trung bình (ms)|Trung vị (ms)|
|---|---:|---:|---:|---:|
|Full Test|1.494/1.500|99,60%|2,491|2,430|
|Common|15/15|100,00%|2,585|2,474|

Đây là số liệu do Trâm báo cáo. Chưa có CSV gốc để kiểm tra độc lập từng dòng. Không đưa số liệu tổng hợp này vào đầu vào của dashboard.

**Kết quả chạy ngày 22/12/2026** — Toàn dự án có 153 ca đạt, 9 ca bỏ qua, 0 ca lỗi trong 41,97 giây. Các ca bỏ qua chưa được nghiệm thu. Không dùng kết quả kiểm thử phần mềm làm lượt khảo sát.

**Xác minh Full PA1-v1 trên máy khảo sát** — Bộ sinh đã xác minh 15.000 ảnh trong quá trình tạo. Tập train, validation và test lần lượt có 12.000, 1.500 và 1.500 ảnh. Common gồm 15 ID test, năm ID mỗi mức. Phiên bản bộ ảnh và checksum hai CSV khớp báo cáo A04. AppTest đã mở cả hai bảng Chính thức, xác nhận 9 nhóm Common và 6 nhóm Full trước khi thu dữ liệu Human.

### TEAM-REVIEW-02, ngày 22/12/2026

Chạy `python -X utf8 -m pytest -q --tb=short tests/test_survey.py tests/test_metrics.py -rs` được 33 PASS, 0 SKIP, 0 FAIL. Bộ smoke do pytest dựng trong thư mục tạm. Kiểm thử nhập lặp, chồng lấn, đảo thứ tự gói và từ chối phiên mâu thuẫn. Kiểm thử migration từ chối nguồn thay đổi và mất lượt trong ledger.

Trên cụm PostgreSQL 18 tạm chỉ lắng nghe loopback, dùng SSL và dữ liệu chạy thử tách biệt, đã kiểm tra migration lặp, rollback, mất phản hồi sau commit, gửi lại, rút lui lặp và từ chối rút lui sau khi đã chốt. Không chạy giao dịch thử trên dịch vụ thật.

Đối chiếu snapshot lịch sử với hai bản xuất sau migration khớp toàn bộ trường và danh sách phiên. Local có 2 phiên với 30 lượt, Render có 7 phiên với 105 lượt. Tổng 135 lượt hợp lệ, 132 đúng (97,78%), hai lượt rút lui theo bộ đếm riêng. Có 9 mã người tham gia, chưa xác minh được số người riêng biệt. Kết quả sơ bộ, chưa đạt ngưỡng nghiệm thu. Giữ đóng khảo sát trong khi chờ kiểm chứng triển khai.
