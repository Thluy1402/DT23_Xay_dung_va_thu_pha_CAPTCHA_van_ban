# Nhật ký Quân

CHƯA CẬP NHẬT

## Tuần 1

- Công việc và người thực hiện —
- Tệp và PR —
- Kết quả —
- Khó khăn —
- Kế hoạch tiếp —

## Tuần 2

- Công việc và người thực hiện —
- Tệp và PR —
- Kết quả —
- Khó khăn —
- Kế hoạch tiếp —

## Tuần 3

- Công việc và người thực hiện —
- Tệp và PR —
- Kết quả —
- Khó khăn —
- Kế hoạch tiếp —

## Bản nháp hỗ trợ AI · 22/12/2026

ChatGPT triển khai bản nháp UI, storage, scoring, metrics, comparison, charts và test trong phạm vi Quân. 5 test đơn vị đạt trong môi trường Linux; chưa có Streamlit để chạy UI. Chưa kiểm thử reload trình duyệt, phục hồi phiên, xóa bản sao, danh sách phiên mất hết lượt, metadata liên nhóm hoặc TC16. Không khảo sát thật, không tạo kết quả nghiên cứu. Quân cần review và xác nhận trước PR. Sidecar đề xuất: results.metadata.json chứa năm trường định danh dataset; cần thống nhất với nhóm. Không sao lưu phiên đang mở.

## 22/12/2026 · Bản triển khai với hỗ trợ Codex

- Đọc phân công, hợp đồng và mã liên quan. Bản giải nén thiếu .git nên đã khởi tạo Git cục bộ ở feature/quan-survey-evaluation. Chưa có lịch sử upstream hay commit.
- Q01–Q02 cập nhật giao diện, đồng thuận, đồng hồ đơn điệu, ghi nguyên phiên và bộ đếm rút lui.
- Q03 giữ nguyên 15 lượt smoke có sẵn. Không thu dữ liệu chính thức.
- Q04 tách Full/Common, xác minh metadata, thêm dashboard, CSV và biểu đồ. Chưa có dữ liệu ba nguồn để đối soát với Trung.
- Q05 viết chương 06–07, nội dung slide và kịch bản. Chưa nhận slide nhóm, chưa ghi hình hay xác nhận thay thành viên.
- Windows, Python 3.11, Streamlit 1.68.0. Lệnh python -X utf8 -m pytest -q --tb=short đạt 140 ca, bỏ qua 9 ca trong 29,04 giây. AppTest dùng bản ghi smoke sẵn có cho bước xác nhận trong thư mục tạm. Không kiểm thử trình duyệt thật.

## 22/12/2026 · Đồng bộ với GitHub

- Sao lưu mã và tài liệu cục bộ trước khi nối nhánh feature/quan-survey-evaluation với origin/develop tại 9a6e398. Không gộp các nhánh thành viên.
- Đối chiếu mã nguồn feature/trung-ocr tại 2f89619 và feature/tram-cnn tại 091729a. Cả hai xuất đúng tám cột machine và dùng ms. Chưa thấy bước ghi results.metadata.json trong hai evaluator. Chưa nhận CSV thô nên chưa kiểm tra tích hợp đầu cuối. Dẫn nguồn báo cáo A04 riêng ở chương 06.
- Dashboard cảnh báo CSV thiếu metadata, lưu kết quả xác minh trong bộ nhớ và kiểm tra từng ảnh theo SHA-256. Chạy lại pytest đạt 140 ca, 9 ca bỏ qua trong 14,64 giây.
- Chạy python -X utf8 -m src.generator.dataset_builder --profile full thành công trong 267,58 giây, gồm xác minh trước khi công bố cục bộ. Phiên bản full-bf488be714c2bb22696d85802644af1c1688f2d41bff5dca41fd498efbc5f24a khớp A04. AppTest Chính thức đã đọc đủ 9 nhóm Common và 6 nhóm Full, chưa ghi lượt Human nào.
- Cập nhật chương 06–07 và nội dung slide theo một phiên Human chính thức đã xác minh trên 15 ID Common. Kết quả sơ bộ đạt 15/15, trung bình 6,07 giây/ảnh. Xuất bảng và biểu đồ Human cục bộ tại evidence/comparison/quan-pilot-01/. Q03 còn thiếu chín người. Không đưa mã phiên hay dữ liệu thô vào Git.
- Cập nhật chương 06–07 theo hai phiên có sẵn và kiểm tra định dạng metadata CNN tại 1eacfaa. Pytest đạt 141 ca, 9 ca bỏ qua. Tạo đoạn demo 63 giây bằng ảnh chụp Chrome cục bộ và phụ đề, không gửi thêm câu trả lời. Không chỉnh slide trong lần cập nhật này.
- Đối chiếu hai phiên cục bộ và một phiên Render cùng Common PA1-v1. Cập nhật báo cáo sơ bộ với 44/45 lượt đúng, một lượt bỏ trống. Chỉ nộp thống kê tổng hợp, giữ video, khóa truy cập và CSV cá nhân ngoài bản nộp.

## 22/12/2026 · Review PR #6 với hỗ trợ Codex

- Tạm dừng nhận phiên chính thức ở cả máy cục bộ và Render. Đã kiểm tra trang đang đóng và thao tác xuất bằng quyền điều phối. Không mời thêm người.
- F6-1 và F6-3 dùng giao dịch SQLite/PostgreSQL, sổ phiên riêng và kiểm đếm người do điều phối viên xác nhận. Di chuyển theo cách đọc bản cũ, giữ nguyên dữ liệu gốc. Mô phỏng mất phản hồi sau commit trên PostgreSQL 18 cục bộ qua TLS bằng phiên smoke đã có.
- F6-2 và F6-4 kiểm method, run hoặc export, dataset, SHA-256 và sổ phiên. Gói Human xuất trong bộ nhớ, thư mục báo cáo công bố sau khi ghi xong.
- F6-5 loại mã mời trong URL, tách khóa quản trị và mã mời mới, hạn chế ACL cục bộ, ghi quy trình thu hồi và hủy ở SURVEY_PROTOCOL.md. Chưa xóa dữ liệu. Không đưa bản xuất vào Git.
- F6-6 bổ sung kiểu trả về, kiểm tra video cục bộ và lịch sử theo chương 06, không rewrite lịch sử.
- python -X utf8 -m pytest -q --tb=short đạt 153 ca, 9 ca bỏ qua, 0 lỗi. Hai nguồn giữ đủ 135 lượt của chín phiên. Kết quả vẫn là sơ bộ. Chờ nhóm duyệt trước khi mở lại.
- Chạy riêng python -X utf8 -m pytest tests/test_survey.py tests/test_metrics.py -q --tb=short -rs trên máy có bộ smoke, 31/31 ca đạt trong 13,43 giây. Các ca phát lại phiên có thể bỏ qua ở bản clone thiếu tệp thử cục bộ.
