# Khai báo sử dụng AI trong đồ án

Lũy cung cấp yêu cầu, thông tin dự án và thông số thiết kế. Nhóm sử dụng Codex trong các công việc sau.

| Giai đoạn | Phần do công cụ hỗ trợ |
|---|---|
| INIT01 · 20/12/2026 | Tạo khung Python, cấu hình, tài liệu, công cụ kiểm tra và khai báo kiểm thử chưa triển khai |
| INIT02 · 20/12/2026 | Đọc và kiểm toán khung, báo cáo 15 vấn đề |
| INIT03 · 21/12/2026 | Sửa đặc tả, kế hoạch, cấu hình, chính sách dữ liệu và hai script kiểm tra |
| INIT04 · 21/12/2026 | Biên tập tài liệu chia sẻ, cập nhật quy tắc loại trừ và kiểm kê hồ sơ, kiểm tra tính nhất quán |
| ENV01 · 21/12/2026 | Thiết lập môi trường Python, xác minh và cài Tesseract cho người dùng hiện tại, kiểm tra phụ thuộc và cập nhật hướng dẫn cài đặt. Không thực nghiệm CAPTCHA. |
| GIT01 · 21/12/2026 | Hỗ trợ kết nối lịch sử Git cục bộ, rà soát danh mục chia sẻ, quy tắc loại trừ và kiểm tra trước commit. Chưa tạo commit hoặc push. |
| GIT02 · 21/12/2026 | Hỗ trợ kiểm tra và đưa bộ khung lên GitHub theo phạm vi nhóm trưởng phê duyệt. Danh tính Git của người bàn giao không đại diện cho tác giả từng tệp. |
| L01 · 21/12/2026 | Codex soạn đặc tả, kiểu, hằng số, chữ ký khung, hướng dẫn và kiểm tra tính nhất quán theo yêu cầu của Lũy. Lũy đã duyệt thiết kế và giao Codex kiểm tra, chuẩn bị commit, push nhánh tính năng và mở PR. Chờ nhóm review. |
| TEAM01 · 21/12/2026 | Codex hỗ trợ rà Git và PR, soạn hướng dẫn thiết lập, checklist review, bảng trạng thái và hỗ trợ công bố tài liệu qua PR #1. Các thành viên tự kiểm tra và xác nhận. |
| L02 · 21/12/2026 | Codex viết generator, noise, builder và test L02 theo yêu cầu của Lũy, chạy sinh smoke, kiểm tra tái tạo và tạo bảng minh chứng từ PNG thật. |
| Review L02 · 22/12/2026 | Codex rà mã, sửa kiểm kiểu và ghi dữ liệu dở, bổ sung test hồi quy, đối chiếu ảnh và thử bàn giao cục bộ. |
| Bàn giao L02 · 22/12/2026 | Codex cập nhật hiển thị main.py, đối chiếu dữ liệu, sao chép minh chứng đã duyệt và hỗ trợ công bố bản mã để nhóm review. |
| L03 · 22/12/2026 | Codex hỗ trợ Lũy mở rộng builder, kiểm tra dữ liệu, viết và chạy test, sinh full cục bộ, đối chiếu tái tạo và soạn hướng dẫn bàn giao. |
| Review L03 · 22/12/2026 | Codex rà soát chồng lấp giữa hai bộ dữ liệu, kiểm thử khóa và lỗi, cập nhật main.py, tài liệu và đề xuất phương pháp. Chưa thay đổi dữ liệu. |
| L03-FINAL · 22/12/2026 | Lũy chọn PA1. Codex sửa builder, validator, khóa và test, chạy sinh và đối chiếu dữ liệu cục bộ, lập minh chứng và tài liệu. Lũy đã nghiệm thu PA1-v1. |
| L03-GIT · 22/12/2026 | Codex hỗ trợ rà soát dữ liệu công bố, kiểm tra nhanh, cập nhật hướng dẫn và chuẩn bị commit, push, PR theo yêu cầu của Lũy. |
| L04A | Codex triển khai Common, viết fixture và test, đối chiếu dữ liệu hiện có và soạn tài liệu theo yêu cầu Lũy. Chưa thực hiện đo nhận dạng hoặc khảo sát. |
| L04A-REVIEW | Codex rà soát Common, sửa kiểm tra bảng rỗng, bổ sung test, kiểm baseline và cập nhật trạng thái hiển thị theo yêu cầu Lũy. |
| L04A-GIT | Lũy duyệt Summary PA1. Codex hỗ trợ cập nhật đặc tả, kiểm thử, rà minh chứng và chuẩn bị commit, push, PR theo yêu cầu Lũy. |
| A01–A05 · 22/12/2026 | Kế thừa khung giao diện `INIT01`/`L01` do Codex tạo; Antigravity hỗ trợ Trâm triển khai mã nguồn `src/cnn/*`, bộ kiểm thử `tests/test_cnn.py`, sinh biểu đồ minh chứng `evidence/cnn/approved/` và biên tập chương `docs/report/05_cnn.md` trên nhánh `feature/tram-cnn`. Trâm kiểm tra thực nghiệm, log huấn luyện và kết quả đo Full PA1-v1. |
| PR #5 Review · 22/12/2026 | Theo các góp ý review PR #5 của Lũy (bao gồm F5-1, F5-2, F5-3), Antigravity hỗ trợ Trâm siết chặt xác minh `dataset_identity`/`manifest_sha256`, bỏ `--skip-identity` ở cả CLI và API trực tiếp, ràng buộc gốc ảnh loader theo dataset đã xác minh, kiểm tra va chạm/thu hồi ghi đầu ra, lưu JSON metadata từng run đánh giá, bổ sung `6` regression test (`15/15 PASS` trên `Python 3.11.0` / `torch==2.12.1+cpu`) và rà soát tài liệu phân biệt kiểm tra toàn vẹn ảnh `test` với quá trình học/chọn mô hình. |

Các phần do công cụ tạo không được ghi nhận là mã sinh viên tự viết. Hiện đã triển khai sinh ảnh `smoke` và `full` (`L02`/`L03`), kiểm thử chuẩn hóa `Common` (`L04A`), và huấn luyện/đánh giá thực nghiệm mô hình `CNN` (`A01–A05`) với minh chứng đã kiểm chứng trên `Python 3.11.0`; các phần `OCR` (`T03`), `Khảo sát người dùng` (`Q03`) và tích hợp đối chiếu tổng hợp (`TC16`/`L05`) vẫn đang tiếp tục thực hiện. Tên người phụ trách trong tài liệu chỉ thể hiện phân công. Khi hoàn thiện báo cáo, đối chiếu tác giả, phần tự thực hiện và kết quả kiểm tra với PR, nhật ký và xác nhận của từng thành viên.

### L04B-01 · 23/12/2026

Lũy điều phối tích hợp. Codex hỗ trợ sửa bước xác minh bộ OCR, viết lệnh so sánh sơ bộ và kiểm thử, đối chiếu số liệu với các hiện vật đã có. Phần việc này không tạo thêm lượt đo hoặc xác nhận người tham gia. TC16 chính thức còn chờ minh chứng điều phối độc lập.

L04B-FIX-02 · Lũy phụ trách. Codex hỗ trợ sửa luồng đọc metadata OCR, bổ sung kiểm thử nhất quán và đối chiếu kết quả đã khóa. Không tạo dữ liệu khảo sát.
