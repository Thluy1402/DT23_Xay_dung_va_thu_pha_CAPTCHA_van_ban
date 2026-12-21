# Hợp đồng dữ liệu v1 · INIT03

Đây là baseline thiết kế của nhóm, chưa có đề gốc của giảng viên để đối chiếu. Chỉ áp dụng trong lab cục bộ với ảnh tự sinh. Chưa có dữ liệu đo.

## Cấu hình và nguồn

- config/captcha.json quy định PNG rộng 160 cao 64, nhãn chuỗi đúng 5 ký tự thuộc ABCDEFGHJKLMNPQRSTUVWXYZ23456789 (32 ký tự duy nhất). CNN nhận N×1×64×160, đầu ra dự kiến N×5×32. CPU mặc định, GPU tùy chọn, ghi thiết bị khi đo.
- Đề xuất cho mỗi ảnh Low 1 đường và 20 điểm, Medium 3 và 80, High 5 và 160. Đếm thao tác vẽ trong khung, không suy số đường từ số pixel giao nhau. Giữ ảnh nền cùng nguồn để kiểm tra ảnh giải mã. Không suy trước thứ tự accuracy.
- Mục tiêu 5.000 nguồn × 3 biến thể = 15.000 ảnh. Seed 42. Sắp source_id rồi xáo bằng bộ sinh ngẫu nhiên riêng có seed, ghi thuật toán và phiên bản. Chia nguồn trước biến đổi, mỗi nguồn chỉ một split và có đủ ba mức. Mỗi mức train 4.000, validation 500, test 500 (80/10/10). Kiểm tra cả ảnh trùng giữa các split. Chỉ train để học, validation để chọn, khóa cấu hình trước khi đo test, không dùng test để điều chỉnh.
- ENV01 và L01 đánh giá RAM, CPU, thời gian, dung lượng. Đề xuất smoke test 50 nguồn × 3 (40/5/5 nguồn), kiểm luồng riêng, không báo như kết quả chính. Nếu thiếu tài nguyên, trình Lũy phương án 500 nguồn × 3 (400/50/50), ghi phiên bản và giới hạn mới trước khi chạy.

## CSV UTF-8

Header theo thứ tự dưới đây, dấu phẩy, số thập phân dùng dấu chấm. Đọc ID, nhãn và dự đoán dưới dạng chuỗi. Đường dẫn tương đối từ gốc. Mỗi lần chạy lưu riêng, đường dẫn kết quả dưới đây là bản bàn giao đã chọn.

|Tệp|Header|Khóa và điều kiện|
|---|---|---|
|data/captchas/manifest.csv|sample_id,source_id,level,image_path,label,split|Một manifest chính. sample_id duy nhất. source_id được lặp cùng split và nhãn. image_path phải trỏ PNG tồn tại bên trong data/captchas/ sau khi giải đường dẫn.|
|data/captchas/common.csv|sample_id|15 ID test duy nhất, 5 mỗi mức. Khóa danh sách cùng phiên bản manifest.|
|evidence/ocr/results.csv và evidence/cnn/results.csv|run_id,sample_id,level,method,prediction,status,correct,duration_ms|Khóa (run_id, method, sample_id). method là OCR hoặc CNN tương ứng. Cho phép cùng mẫu qua phương pháp hoặc lần chạy khác.|
|data/survey/results.csv|session_id,trial_id,participant_id,sample_id,level,method,status,correct,duration_ms|Human. trial_id duy nhất. participant_id và sample_id có thể lặp. Tối đa một lượt hợp lệ cho (session_id, participant_id, sample_id), kể cả khi gửi lại với trial_id khác.|

- Mọi sample_id kết quả tham chiếu manifest, thuộc test và khớp level. Human còn phải thuộc common.csv. Đối chiếu phiên bản manifest, cấu hình, seed và run_id trong nhật ký mỗi lần đo. Không cộng gộp nhiều run tùy ý. Không đưa nhãn cho bộ nhận dạng hoặc giao diện.
- Kiểm header, khóa không rỗng, miền giá trị, khóa ngoại và trùng trước khi ghép. Cách ly bản ghi vi phạm, ghi số lượng và lý do theo nhóm, dừng công bố cho tới khi đối soát. Không tự giữ dòng cuối. Đối chiếu danh sách dự kiến để phát hiện lượt vắng, kể cả khi không có dòng CSV.

## Chấm điểm và thời gian

Chỉ bỏ khoảng trắng hai đầu rồi chuyển hoa (strip và upper) cho mọi dự đoán và câu trả lời. Không sửa ký tự gần giống, không dùng nhãn để sửa. Câu trả lời người chỉ xử lý trong bộ nhớ.

- status=answered cho chuỗi có nội dung, correct=1 khi khớp toàn chuỗi, còn lại 0 kể cả sai độ dài. status=blank cho chuỗi rỗng sau chuẩn hóa, correct=0. Cả hai đều thuộc mẫu số. prediction của máy có thể trống khi blank.
- status=technical_error cho lỗi xử lý, để trống correct, duration_ms và prediction. Ghi lý do riêng không chứa dữ liệu cá nhân. Không coi thiếu trường bắt buộc hay không có bản ghi là blank. Ghi riêng số thiếu, số loại theo lý do và số rút lui tổng hợp.
- duration_ms hữu hạn ≥ 0 cho lượt hợp lệ, đồng hồ đơn điệu, millisecond. Người từ khi ảnh hiển thị tới lúc gửi. Máy từ ảnh đã nạp, bắt đầu xử lý gồm tiền xử lý tới chuỗi dự đoán, không tính huấn luyện hoặc khởi tạo một lần. Hai khoảng thời gian đo hai hoạt động khác nhau.

## Hai phạm vi báo cáo

1. Full Test Evaluation — mỗi phương pháp máy đo toàn bộ test, mỗi mẫu một kết quả trong run đã chọn. Xuất evidence/comparison/full_test.csv.
2. Common Human-Machine Evaluation — trước khi xem bất kỳ kết quả nào, sắp ID test từng mức, lấy mẫu không hoàn lại bằng seed 42 theo thứ tự Low, Medium, High, lưu common.csv. Đối chiếu chính xác 15 ID cho mỗi máy bằng cách lọc cùng run trên test, không nhân bản dòng máy theo số người. Ít nhất 10 người cùng giải 15 ảnh, xáo thứ tự riêng, ≥150 lượt hợp lệ. Xuất evidence/comparison/common.csv.

Mỗi bảng nhóm theo method và level. Báo số dự kiến, số hợp lệ n, số đúng, sai, trống, thiếu, lỗi kỹ thuật, loại và lý do, số rút lui phù hợp phạm vi. Accuracy chính = 100 × tổng correct / n. Tỷ lệ lỗi kỹ thuật = 100 × số lượt lỗi kỹ thuật / số lượt dự kiến trong phạm vi (loại phiên rút lui, báo riêng). Báo trung bình và trung vị duration_ms trên n, kể cả lượt sai và trống. Mẫu số 0 ghi CHƯA ĐO. Nếu thêm character accuracy, định nghĩa riêng cách tính và mẫu số. Nêu rõ lượt lặp theo người và ảnh, không suy rộng mẫu nhỏ.

Header tối thiểu cho cả hai bảng tổng hợp — method,level,expected,valid,correct,wrong,blank,missing,technical_errors,excluded,accuracy_pct,error_pct,mean_ms,median_ms. Khóa (method, level) trong từng bảng của lần báo cáo. wrong chỉ đếm answered sai, blank tính riêng. Ghi số rút lui tổng hợp và lý do loại trong biên bản, không nhân theo mức. Tránh đếm đôi lỗi thử lại bằng cách đối soát mỗi vị trí dự kiến với trạng thái cuối, ghi các lần thử lỗi riêng trong log.
