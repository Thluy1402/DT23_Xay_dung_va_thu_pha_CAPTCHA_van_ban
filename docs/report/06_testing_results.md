# 06 · Thử nghiệm khảo sát và tổng hợp kết quả

**Trần Thế Quân · DT23 · 22/12/2026**

## Môi trường và thiết kế

Chạy tại máy Windows với Python 3.11 và Streamlit 1.68.0. Bộ smoke có 15 ảnh test. Ứng dụng xác minh bộ ảnh, xáo thứ tự theo phiên, gán UUID4 và chấm trên máy chủ. Từ lúc gửi ảnh cho Streamlit đến lúc máy chủ nhận biểu mẫu, đồng hồ đơn điệu đo khoảng thời gian bằng nano giây rồi đổi sang ms. Phép đo chưa xác định chính xác thời điểm trình duyệt vẽ xong ảnh.

Trước thay đổi, mỗi lần gửi ghi ngay một dòng. Phiên bỏ dở có thể xuất hiện trong CSV. Bản mới giữ các lượt đã chấm trong bộ nhớ và chỉ ghi cả phiên khi xác nhận. Khóa tệp, kiểm tra khóa trùng và thay tệp nguyên tử giúp tránh nhân đôi lượt. Đổi lại, tải lại trình duyệt trước khi xác nhận làm mất tiến độ.

## Kiểm tra hồi quy

Chạy từ thư mục chứa main.py bằng `python -X utf8 -m pytest -q --tb=short`. Kiểm tra riêng bằng `python -m pytest tests/test_survey.py tests/test_metrics.py -v`.

|Ca|Nội dung kiểm tra|
|---|---|
|TC12|Chuẩn hóa chuỗi, chấm đúng, ghi lại cùng lượt và từ chối lượt trùng khóa.|
|TC13|Nhập sai và bỏ trống đều tính sai, phân biệt hai trạng thái.|
|TC14|Đồng thuận, từ chối, UUID, mức ảnh, thời gian, trường được phép, rút lui và lưu phiên.|
|TC15|Mẫu số, lỗi kỹ thuật, nhóm thiếu, phiên mất hết lượt, thời gian chẵn/lẻ và tách 6/9 nhóm.|

AppTest thực thi giao diện Streamlit trong Python. Đã kiểm tra giao diện trong Chrome bằng Playwright, gồm màn hình đồng ý, ảnh chạy thử và biểu đồ chính thức. Chưa kiểm tra quyền thư mục hay các bản sao ngoài ứng dụng.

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

Bảng gộp hai phiên cục bộ và một phiên trên Render. Cả ba phiên dùng cùng 15 ID Common PA1-v1. Nhóm đối chiếu phiên bản và checksum của manifest và Common, kiểm tra khóa trùng rồi tính lại trên từng lượt. Không tính dữ liệu chạy thử. Không có lỗi kỹ thuật hoặc lượt thiếu trong ba phiên.

|Mức|Đúng|Bỏ trống|Tỷ lệ đúng|Trung bình (ms)|Trung vị (ms)|
|---|---:|---:|---:|---:|---:|
|Low|15/15|0|100%|5.761,3|5.562|
|Medium|15/15|0|100%|6.223,9|6.125|
|High|14/15|1|93,33%|7.263,1|5.531|
|Tổng|44/45|1|97,78%|6.416,1|5.734|

**Q03 chưa đủ mẫu.** Ba phiên đóng góp 45/150 lượt theo mục tiêu. Số phiên không xác nhận số người riêng biệt. Chưa có kết quả OCR để đối chiếu. Cần ít nhất 10 người riêng biệt hoàn tất 150 lượt trên cùng 15 ảnh. Nhận kết quả máy tại `evidence/ocr/results.csv` và `evidence/cnn/results.csv`, mỗi tệp đi kèm metadata. Từ Thống kê, xuất `full_test.csv`, `common.csv` cùng PNG vào thư mục riêng dưới `evidence/comparison/`. Đối chiếu mẫu số và phiên bản với nhóm trước khi trích dẫn.

### Bằng chứng CNN đã công bố trong nhóm

Theo [báo cáo A04 của Trâm tại commit 091729a](https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban/blob/091729afefc001ddfa71f63109707cefa7e3d87f/evidence/cnn/approved/A01-A05-full-summary.txt), lần chạy `full_l03_seed42` trên PA1-v1 có kết quả sau.

|Phạm vi|Đúng toàn chuỗi|Tỷ lệ|Trung bình (ms)|Trung vị (ms)|
|---|---:|---:|---:|---:|
|Full Test|1.494/1.500|99,60%|2,491|2,430|
|Common|15/15|100,00%|2,585|2,474|

Đây là số liệu do Trâm báo cáo. Chưa có CSV gốc để kiểm tra độc lập từng dòng. Không đưa số liệu tổng hợp này vào đầu vào của dashboard.

**Kết quả chạy ngày 22/12/2026** — Toàn dự án có 141 ca đạt, 9 ca bỏ qua, 0 ca lỗi trong 48,69 giây. Các ca bỏ qua chưa được nghiệm thu. Không dùng kết quả kiểm thử phần mềm làm lượt khảo sát.

**Xác minh Full PA1-v1 trên máy khảo sát** — Bộ sinh đã xác minh 15.000 ảnh trong quá trình tạo. Tập train, validation và test lần lượt có 12.000, 1.500 và 1.500 ảnh. Common gồm 15 ID test, năm ID mỗi mức. Phiên bản bộ ảnh và checksum hai CSV khớp báo cáo A04. AppTest đã mở cả hai bảng Chính thức, xác nhận 9 nhóm Common và 6 nhóm Full trước khi thu dữ liệu Human.
