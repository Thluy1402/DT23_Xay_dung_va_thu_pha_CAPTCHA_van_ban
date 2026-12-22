# Khảo sát dự kiến · Quân điều phối

## Trước khi mời

Áp dụng [hợp đồng v1](DATA_CONTRACT.md). Cả nhóm hỗ trợ mời và kiểm thử. Giải thích mục tiêu so sánh người và máy trong lab, 15 ảnh, dữ liệu sẽ giữ, cách đo thời gian, quyền từ chối, rút lui và thời hạn lưu. Chỉ bắt đầu sau đồng thuận tự nguyện. Từ chối thì kết thúc, không tạo phiên hay lưu thông tin.

## Phiên và quyền riêng tư

1. Tạo participant_id ngẫu nhiên, không lập bảng liên kết danh tính. Một phiên hoàn tất mỗi người. Không lưu tên, số điện thoại, email, IP, câu trả lời tự do trong CSV, log hay ảnh chụp. Chỉ lưu các trường Human đã duyệt.
2. Tối thiểu 10 người, cùng 15 ảnh test trong common.csv đã khóa bằng seed 42 trước khi đo, 5 mỗi mức. Xáo thứ tự riêng từng người. Tính ms từ hiển thị đến gửi. Chặn gửi lại cả khi tải lại trang. Bỏ trống tính sai, lỗi kỹ thuật ghi riêng và không coi là câu trả lời. Lượt thiếu phải được đối soát.
3. Cho phép dừng và rút lui trước khi xác nhận kết thúc bằng nút rút lui. Xóa dữ liệu phiên khỏi bộ nhớ, lưu trữ và bản sao nếu có. Chỉ công bố tổng số rút lui. Sổ giao dịch giữ dấu băm chống lặp đến hạn xóa, không giữ mã người hoặc mã phiên gốc của lượt đã rút. Thông báo trước rằng sau khi kết thúc và tách danh tính không thể tra cứu theo tên. Mời bổ sung để đủ 10 người hoàn tất và ≥150 lượt hợp lệ.
4. Quân và Lũy được truy cập dữ liệu thô cục bộ trong thư mục hạn chế quyền. Không đưa lên GitHub. Chỉ sao lưu phiên đã chốt vào kho mã hóa cùng quyền, ghi vị trí và hạn xóa. Lưu tới khi chấm điểm xong hoặc hạn đã thông báo trước, xóa cả bản gốc và bản sao khi hết hạn. Chỉ công bố tổng hợp, rà soát nhóm nhỏ có thể nhận diện.

## Báo cáo

Full Test Evaluation dành riêng OCR và CNN trên toàn test. Common Human-Machine Evaluation lọc cùng 15 ID cho cả hai máy, mỗi phương pháp 15 kết quả, không lặp theo người. Thời gian máy gồm tiền xử lý đến dự đoán, không gồm khởi tạo và huấn luyện. Lượt cùng người không độc lập, không coi mẫu nhỏ đại diện toàn bộ người dùng.

Theo từng nhóm, n gồm answered và blank. Accuracy = 100 × số khớp toàn chuỗi / n. Thời gian trung bình = tổng ms / n. Trung vị lấy giá trị giữa hoặc trung bình hai giá trị giữa sau sắp xếp. Mẫu số 0 ghi CHƯA ĐO. Kèm số dự kiến, thiếu, trống, loại và lý do, lỗi kỹ thuật và tỷ lệ theo hợp đồng, số rút lui tổng hợp.

### Mẫu bảng chung

|Mức|Phương pháp|n|Đúng (%)|Trung bình (ms)|Trung vị (ms)|Lỗi kỹ thuật (%)|
|---|---|---|---|---|---|---|
|Low|Human|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|Low|OCR|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|Low|CNN|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|Medium|Human|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|Medium|OCR|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|Medium|CNN|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|High|Human|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|High|OCR|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|
|High|CNN|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|CHƯA ĐO|

## Luồng giao diện đề xuất Q01

Đọc thông tin → từ chối (không ghi) hoặc đồng ý → xác minh bộ ảnh → xáo 15 ID → hiển thị ảnh → gửi (kể cả trống) → giữ lượt trong bộ nhớ → lặp → xác nhận kết thúc. Trước xác nhận có nút rút lui. Smoke tách khỏi dữ liệu chính thức. Chưa mời người cho tới khi kiểm thử giao diện và quyền riêng tư đạt.

## Q01–Q03 · Hướng dẫn vận hành

```mermaid
flowchart TD
    A[Thông tin và chọn bộ ảnh] -->|Từ chối| B[Kết thúc, không ghi]
    A -->|Đồng ý| C[Xác minh bộ ảnh và xáo thứ tự]
    C --> D[Hiển thị ảnh và bắt đầu đo]
    D -->|Gửi| E[Chấm trong bộ nhớ]
    E -->|Còn ảnh| D
    E -->|Đủ 15| F[Xem thông báo hoàn tất]
    F -->|Xác nhận| G[Chốt phiên và ghi lượt trong cùng giao dịch]
    D -->|Rút lui| H[Hủy dữ liệu, tăng bộ đếm]
    F -->|Rút lui| H
```

## Quy trình sau review PR #6

**Tạm dừng khảo sát.** Chỉ mở lại khi nhóm đã duyệt F6-1 và quyền riêng tư. Chạy thử vẫn tách riêng. Phiên đang nhập không được tính là đã hoàn thành.

### Giao dịch và khôi phục

- Khi đồng ý, ứng dụng tạo mã UUID4 cho phiên và người, ghi trạng thái `open`. Câu nhập chỉ dùng để chấm. Lượt đã chấm ở trong bộ nhớ cho tới khi xác nhận.
- PostgreSQL dùng khóa giao dịch để tuần tự hóa các quyết định. Máy cục bộ dùng SQLite với `BEGIN IMMEDIATE`. Xác nhận lưu đủ 15 lượt và chuyển trạng thái sang `confirmed` trong cùng giao dịch. Nếu lỗi xảy ra trước commit, cả hai thay đổi cùng hoàn tác.
- Trước khi xác nhận, rút lui đóng phiên ở trạng thái `withdrawn`, xóa hai mã và không lưu lượt. Dấu băm chống lặp không chứa câu nhập. Gửi lại cùng thao tác không tăng bộ đếm lần hai. Nếu sổ báo đã chốt, hệ thống không thực hiện rút lui.
- Khi mất phản hồi, giữ tab hiện tại và chọn **Kiểm tra và thử lại**. UI chỉ cho thử lại quyết định đã chọn sau khi đọc trạng thái. Không báo thành công nếu chưa xác minh. Nếu tải lại hẳn trình duyệt, Streamlit mất bộ nhớ phiên. Điều phối viên đối soát sổ trước khi mời làm lại.
- Dữ liệu cũ được đọc một lần vào sổ theo phiên bản, không viết đè bản CSV hay bảng PostgreSQL cũ. Phần đã mất trước mốc nhập ban đầu không thể khôi phục từ chính các tệp ấy. Dashboard máy tính chỉ thống kê dữ liệu trên máy.

### Quản lý quyền và lưu trữ

1. PostgreSQL Render đặt tại Singapore, chặn kết nối công cộng bằng `ipAllowList: []`. Web dùng đường dẫn nội bộ từ `DT23_DB`, bắt buộc TLS. Chỉ Quân và Lũy được giữ quyền quản lý hạ tầng và dữ liệu. Kiểm tra danh sách thành viên workspace trước khi mở lại. Không cấp quyền quản trị cho người tham gia.
2. Mặc định đóng. Khi đã duyệt, tạo khóa mới ngẫu nhiên ít nhất 32 ký tự cho `DT23_INVITE_V2`, khác khóa cũ và `DT23_EXPORT`. Đặt trong biến bí mật của Render. Chỉ sau đó mới đặt `DT23_OPEN=1`. Chia sẻ mã mời riêng, không đưa khóa lên URL, Git hoặc log. Liên kết có mã mời cũ không mở được khảo sát. Để thu hồi, đặt `DT23_OPEN=0`, thay khóa và triển khai lại. Thay ngay khóa xuất nếu nghi lộ.
3. Quản trị viên mở đường dẫn gốc với `?export=1`, nhập khóa xuất vào ô mật khẩu, tải ZIP rồi đăng xuất. Phiên xác thực xuất hết hiệu lực sau 5 phút khi ứng dụng xử lý yêu cầu tiếp theo. Mã mời không cấp quyền tải. Không đăng ZIP, tệp SQLite, CSV gốc, sổ phiên hay ảnh màn hình chứa khóa. Chỉ lưu bản cần đối soát trong thư mục hạn chế quyền trên ổ mã hóa. ZIP không tự mã hóa.
4. Đóng thu thập trước ngày 20/01/2027 UTC hoặc ngay khi chấm xong nếu sớm hơn. Quân kiểm tra bản xuất cuối, Lũy xác nhận thời điểm hủy. Thu hồi khóa, xóa dữ liệu PostgreSQL kể cả bảng cũ, sổ SQLite, CSV, gói tải xuống và bản sao lưu khi đến hạn. Ghi biên bản theo ngày và phạm vi, không ghi định danh. Việc xóa cần người quản lý thực hiện, không dựa vào thời hạn tự hết của nhà cung cấp. Không xóa dữ liệu trong lần sửa này.

### Đối soát cho Q04

Mỗi lần xuất Human tạo một ZIP mới gồm `results.csv`, `sessions.json` và `results.metadata.json`. Metadata chứa `method=Human`, UUID4 `export_id`, định danh dataset, `results_csv_sha256`, `sessions_sha256` và số rút lui. Sổ trong ZIP lấy từ bảng trạng thái riêng. Một phiên đã chốt thiếu toàn bộ câu trả lời vẫn tạo 15 vị trí thiếu. Không cộng hai bản xuất có chung phiên.

Mỗi máy bàn giao một CSV và metadata cùng tên gốc. Bắt buộc có `method`, `run_id`, `results_csv_sha256` và định danh dataset đã duyệt, ở cấp gốc hoặc trong `dataset_identity`. Kiểm tra SHA-256 trên chính các byte dùng để đọc CSV. Tệp chỉ có năm trường dataset không đủ cho báo cáo so sánh. Bản smoke cũ được dùng riêng cho giao diện chạy thử.

Dùng `src.evaluation.comparison.compare` với `human` là danh sách hai đường dẫn ZIP, một bản mới nhất mỗi nguồn. Tham số `sessions` là sổ phiên đã chốt do điều phối viên đối soát riêng, ánh xạ mã phiên sang mã người trong sổ. Mỗi đợt chọn thư mục đầu ra mới. Mặc định báo cáo là `preliminary`. Truyền `charts=True` để xuất cả biểu đồ và đối chiếu `report.json` trước khi công bố. Dùng `official=True` chỉ khi có bảng `verified_people` do điều phối viên xác nhận độc lập, ánh xạ mã phiên sang UUID4 ẩn danh ổn định cho từng người. Một người chỉ có một mã trong toàn đợt. Không tự tạo mã khác nhau theo phiên để thay xác nhận.

Điều kiện tối thiểu gồm 10 người khác nhau, mỗi người hoàn tất đủ 15 ảnh Common, ít nhất 150 lượt hợp lệ, 50 lượt mỗi mức. Chỉ số tiến độ trên màn hình đếm phiên, không chứng minh số người. Thiếu xác nhận, trùng người hoặc thiếu vị trí đều chặn báo cáo chính thức. Thư mục kết quả chỉ xuất hiện sau khi ghi xong các bảng, biểu đồ yêu cầu và metadata.

## TEAM-REVIEW-02 — Đối soát và nhập lại

Giữ nguyên CSV, metadata và bảng phiên cũ. Khi mở giao dịch, đối chiếu digest của nguồn cũ, từng mã phiên, mã người tham gia, trạng thái và toàn bộ lượt với ledger. Nếu nguồn thay đổi hoặc thiếu bản đã chốt, dừng giao dịch để kiểm tra bản lưu. Không xóa mốc migration để chạy lại.

Mỗi đợt dùng một sổ Local và một sổ Render. Số rút lui là bộ đếm tích lũy theo nguồn trong `withdrawals_by_source`. Khi nhập nhiều lần, mỗi nguồn lấy giá trị lớn nhất, sau đó cộng giữa các nguồn độc lập. Không dùng chung tên nguồn cho các sổ độc lập hoặc đặt lại bộ đếm. Phiên trùng phải khớp người và từng lượt. Dữ liệu mâu thuẫn hoặc nhiều gói cũ chưa rõ nguồn phải được đối soát riêng. Giữ nguyên bản gốc khi tạo gói mới.

Gói riêng chứa `Human.zip` để nhập, ba tệp đã giải nén, log và SHA256SUMS.txt. Kiểm tra SHA-256 ngoài gói trước khi giải nén. Chọn một đầu vào duy nhất là Human.zip hoặc results.csv kèm hai tệp bên cạnh. Không đưa dữ liệu từng lượt vào PR.

Giữ đóng đăng ký. Trước khi mở lại, kiểm tra trên staging riêng với PostgreSQL rỗng, xác minh khóa mời và xuất, thử ngắt phản hồi sau commit, kiểm tra retry và đối chiếu gói xuất. Điều phối viên xác nhận độc lập số người trước khi nghiệm thu.
