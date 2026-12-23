# Hợp đồng dữ liệu v1 · 1.0.0 · L01

Đây là baseline thiết kế của nhóm, chưa có đề gốc của giảng viên để đối chiếu. Chỉ áp dụng trong lab cục bộ với ảnh tự sinh. Chưa có dữ liệu đo.

## Cấu hình và nguồn

- config/captcha.json quy định PNG rộng 160 cao 64, nhãn chuỗi đúng 5 ký tự thuộc ABCDEFGHJKLMNPQRSTUVWXYZ23456789 (32 ký tự duy nhất). CNN nhận N×1×64×160, đầu ra N×5×32. CPU mặc định, batch_size 16 và num_workers 0 trên Windows, GPU tùy chọn, ghi thiết bị khi đo.
- Thông số cho mỗi ảnh Low 1 đường và 20 điểm, Medium 3 và 80, High 5 và 160. Đếm thao tác vẽ trong khung, không suy số đường từ số pixel giao nhau. Giữ ảnh nền cùng nguồn để kiểm tra ảnh giải mã. Không suy trước thứ tự accuracy.
- Mục tiêu 5.000 nguồn × 3 biến thể = 15.000 ảnh. Seed 42. Sắp source_id rồi xáo bằng bộ sinh ngẫu nhiên riêng có seed, ghi thuật toán và phiên bản. Chia nguồn trước biến đổi, mỗi nguồn chỉ một split và có đủ ba mức. Mỗi mức train 4.000, validation 500, test 500 (80/10/10). Kiểm tra cả ảnh trùng giữa các split. Chỉ train để học, validation để chọn, khóa cấu hình trước khi đo test, không dùng test để điều chỉnh.
- Đo tài nguyên thực tế tại L02. Smoke test 50 nguồn × 3 (40/5/5 nguồn), kiểm luồng riêng, không báo như kết quả chính. Nếu thiếu tài nguyên, trình Lũy phương án 500 nguồn × 3 (400/50/50), ghi phiên bản và giới hạn mới trước khi chạy.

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

## Từ điển trường 1.0.0

M = manifest, C = common, R = máy, H = người. Mọi cột bắt buộc xuất hiện. Chỉ các ô ghi rõ điều kiện mới được rỗng, dùng chuỗi rỗng thay cho NULL. Không tự ép kiểu hoặc chuyển chuỗi NA thành giá trị thiếu. Đơn vị duy nhất là ms ở duration_ms. Các ví dụ từng ô dưới đây là **dữ liệu giả lập minh họa cú pháp**, không ghép thành lượt đo.

|Bảng|Trường|Kiểu và điều kiện kiểm tra|Ví dụ giả lập|
|---|---|---|---|
|M C R H|sample_id|Chuỗi bắt buộc, ghép source_id, dấu gạch dưới và level đúng hoa thường. C, R, H tra chính xác trong M.|S00001_Low|
|M|source_id|Chuỗi S và 5 chữ số ASCII, số từ 1 tới số nguồn của profile. Mỗi cặp nguồn và mức duy nhất.|S00001|
|M R H|level|Enum chuỗi bắt buộc Low, Medium, High, trùng hậu tố ID và mức trong M.|Low|
|M|image_path|Chuỗi bắt buộc, đường dẫn duy nhất dùng /, tên sample_id.png. Cấm tuyệt đối, .. và liên kết thoát gốc. Mở kiểm PNG 160×64.|data/captchas/images/S00001_Low.png|
|M|label|Chuỗi bắt buộc đúng 5 ký tự alphabet, khớp nguồn kể cả nhãn toàn số.|23456|
|M|split|Enum chuỗi bắt buộc train, validation, test. Một giá trị mỗi nguồn.|validation|
|R|run_id|Chuỗi bắt buộc khớp toàn bộ [A-Za-z0-9_-]{1,64}, cấp mới mỗi lần chạy, giữ nguyên trong một CSV.|demo_01|
|R H|method|Enum chuỗi bắt buộc OCR, CNN theo tệp máy hoặc Human cho H.|Human|
|R|prediction|Chuỗi sau strip và upper, có nội dung chỉ khi answered. Giữ cả ký tự ngoài alphabet và sai độ dài.|AB?|
|R H|status|Enum chuỗi bắt buộc answered, blank hoặc technical_error theo quy tắc dưới.|blank|
|R H|correct|Số nguyên 0 hoặc 1 bắt buộc khi answered hoặc blank, rỗng khi lỗi kỹ thuật. Kiểm lại điểm máy theo M và điểm người trong bộ nhớ.|0|
|R H|duration_ms|Số thực hữu hạn không âm, bắt buộc khi answered hoặc blank, rỗng khi lỗi kỹ thuật.|12.5 ms (ô ghi 12.5)|
|H|session_id|UUID4 bắt buộc, cấp khi đồng ý, liên kết đúng một participant_id.|beae8901-1185-4c3c-9463-df7bf3169872|
|H|trial_id|UUID4 bắt buộc, duy nhất mỗi lượt, giữ nguyên khi gửi lại.|81a0b419-0057-4d6e-85cf-85fa1cb7ab41|
|H|participant_id|UUID4 bắt buộc, ngẫu nhiên cho từng người, một phiên hoàn tất mỗi người.|5be91950-6033-4d22-972a-f9dfa9f63c51|

UUID4 dùng dạng chuẩn chữ thường có gạch nối. Với bất kỳ trường sai, báo tệp, dòng, tên trường và lý do, không ghi giá trị riêng tư. Chặn phát hành M hoặc C sai. Từ chối ghi H sai hoặc gửi trùng. Khi đọc R hoặc H lỗi, cách ly để đối soát như trên. Không cộng bản ghi trùng vào lượt dự kiến.

### Khóa phiên bản và chọn mẫu

Profile mô tả quy mô. Mã phiên bản dataset định danh một bản phát hành bất biến, cấp mới khi đổi ảnh, cách chia hoặc common. Không ghép kết quả nếu khác profile, phiên bản dataset hoặc checksum dù sample_id trùng. Khảo sát chính thức chỉ dùng common lấy từ held-out test của bản cuối đã khóa và duyệt. Hai máy dùng đúng bản đó để so sánh.

Ghi phiên bản hợp đồng 1.0.0, profile, mã bản dữ liệu và SHA-256 của hai CSV đầu vào trong biên bản từng run và đợt khảo sát. Dừng ghép nếu khác bản. Thay schema không tương thích cần duyệt và tăng phiên bản chính. Giữ nguyên header v1.

|profile|root|Nguồn train / validation / test|Tổng ảnh|
|---|---|---|---|
|smoke|data/captchas/smoke/|40 / 5 / 5|150|
|full|data/captchas/|4000 / 500 / 500|15.000|
|fallback|data/captchas/fallback/|400 / 50 / 50|1.500|

Mỗi root chứa manifest.csv, common.csv và images/. Chỉ full dùng đường dẫn chính mặc định. Không trộn các profile dù ID giống nhau. Fallback cần Lũy duyệt. Dùng Python 3.11 random.Random(42).shuffle trên nguồn đã sắp tăng rồi cắt liên tiếp theo bảng. Tạo Random(42) độc lập cho common, gọi sample trên các ID test đã sắp tăng từng mức, k=5 lần lượt Low, Medium, High, giữ thứ tự rút. Smoke dùng hết 15 ảnh test để kiểm giao tiếp, không khảo sát chính thức.

## Chấm điểm và thời gian

Chỉ bỏ khoảng trắng hai đầu rồi chuyển hoa (strip và upper) cho mọi dự đoán và câu trả lời. Không sửa ký tự gần giống, không dùng nhãn để sửa. Câu trả lời người chỉ xử lý trong bộ nhớ.

- status=answered cho chuỗi có nội dung, correct=1 khi khớp toàn chuỗi, còn lại 0 kể cả sai độ dài. status=blank cho chuỗi rỗng sau chuẩn hóa, correct=0. Cả hai đều thuộc mẫu số. prediction của máy có thể trống khi blank.
- status=technical_error cho lỗi xử lý, để trống correct, duration_ms và prediction. Ghi lý do riêng không chứa dữ liệu cá nhân. Không coi thiếu trường bắt buộc hay không có bản ghi là blank. Ghi riêng số thiếu, số loại theo lý do và số rút lui tổng hợp.
- duration_ms hữu hạn ≥ 0 cho lượt hợp lệ, đồng hồ đơn điệu, millisecond. Người từ khi ảnh hiển thị tới lúc gửi. OCR và CNN đo từng ảnh sau giải mã PNG, từ trước tiền xử lý (gồm chuyển tensor nếu có) đến khi có chuỗi dự đoán, loại thời gian huấn luyện, khởi tạo một lần, chấm điểm và ghi CSV. Hai khoảng thời gian đo hai hoạt động khác nhau.

## Hai phạm vi báo cáo

1. Full Test Evaluation — mỗi phương pháp máy đo toàn bộ test, mỗi mẫu một kết quả trong run đã chọn. Xuất evidence/comparison/full_test.csv.
2. Common Human-Machine Evaluation — trước khi xem bất kỳ kết quả nào, sắp ID test từng mức, lấy mẫu không hoàn lại bằng seed 42 theo thứ tự Low, Medium, High, lưu common.csv. Đối chiếu chính xác 15 ID cho mỗi máy bằng cách lọc cùng run trên test, không nhân bản dòng máy theo số người. Ít nhất 10 người cùng giải 15 ảnh, xáo thứ tự riêng, ≥150 lượt hợp lệ. Xuất evidence/comparison/common.csv.

Mỗi bảng nhóm theo method và level. Báo số dự kiến, số hợp lệ n, số đúng, sai, trống, thiếu, lỗi kỹ thuật, loại và lý do, số rút lui phù hợp phạm vi. Accuracy chính = 100 × tổng correct / n. Tỷ lệ lỗi kỹ thuật = 100 × số lượt lỗi kỹ thuật / số lượt dự kiến trong phạm vi (loại phiên rút lui, báo riêng). Báo trung bình và trung vị duration_ms trên n, kể cả lượt sai và trống. Mẫu số 0 ghi CHƯA ĐO. Nếu thêm character accuracy, định nghĩa riêng cách tính và mẫu số. Nêu rõ lượt lặp theo người và ảnh, không suy rộng mẫu nhỏ.

Header tối thiểu cho cả hai bảng tổng hợp — method,level,expected,valid,correct,wrong,blank,missing,technical_errors,excluded,accuracy_pct,error_pct,mean_ms,median_ms. Khóa (method, level) trong từng bảng của lần báo cáo. wrong chỉ đếm answered sai, blank tính riêng. Ghi số rút lui tổng hợp và lý do loại trong biên bản, không nhân theo mức. Tránh đếm đôi lỗi thử lại bằng cách đối soát mỗi vị trí dự kiến với trạng thái cuối, ghi các lần thử lỗi riêng trong log.

Đối soát theo vị trí dự kiến (máy theo mẫu, người theo phiên và mẫu). Một lượt hợp lệ thay thế lỗi thử trước, nếu chỉ có lỗi kỹ thuật thì tính một lỗi. Dòng sai bị cách ly chỉ tính excluded khi xác định được vị trí chưa có kết quả khác. Vị trí không có dòng là missing. Dòng lạ ngoài danh sách ghi riêng. Kiểm expected = valid + technical_errors + excluded + missing và valid = correct + wrong + blank trước khi công bố.

## Phạm vi định danh và chính sách PA1

Schema giữ 1.0.0. Metadata full ghi `generation_policy_version` là `PA1-v1`. Smoke L02 giữ nguyên. Từ Random(42), dùng choices theo alphabet đã khóa, mỗi lần 5 ký tự. Giữ lần xuất hiện đầu tiên của mỗi nhãn. 50 nhãn đầu thuộc smoke, 5.000 nhãn kế tiếp thuộc full theo thứ tự source_id. Không đọc thư mục smoke để sinh full. Kiểm riêng giao nhãn và SHA-256 của pixel RGB giải mã, cả hai phải bằng 0.

Phạm vi của source_id và sample_id là cặp (profile, dataset_version). Khi ghép bảng phải xác nhận cùng cặp này từ metadata của lần chạy trước khi nối theo ID. Không thêm cột CSV. Chia nguồn và lấy Common Set bằng hai luồng riêng như trước. Cùng danh sách ID có thể trỏ tới ảnh khác sau khi thay phiên bản. Không lấy hash common.csv làm định danh bộ ảnh hoặc chọn lại theo kết quả đo.

## Summary PA1 · Độ chính xác khi lưu và trình bày

Quy tắc PA1 áp dụng cho bảng tổng hợp theo schema 1.0.0, độc lập với chính sách sinh ảnh PA1-v1. Giữ nguyên công thức và mẫu số đã quy định ở trên. CSV lưu tỷ lệ theo độ chính xác tính toán, dùng dấu chấm thập phân, không kèm ký hiệu % và không chủ động làm tròn đến hai chữ số. Khi mẫu số bằng 0, ghi CHƯA ĐO.

Ví dụ với correct = 2 và valid = 3, lưu accuracy_pct là `66.66666666666667`. Chỉ khi trình bày trên báo cáo, slide, UI hoặc biểu đồ mới làm tròn đến hai chữ số thập phân và hiển thị `66.67%`. Khi gộp các nhóm cùng phạm vi, cộng số lượng gốc tương ứng rồi tính lại từng tỷ lệ. Không lấy trung bình đơn giản các tỷ lệ đã làm tròn.
