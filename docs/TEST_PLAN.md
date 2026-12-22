# Kế hoạch kiểm thử

Unit kiểm tra riêng từng hàm. Integration kiểm tra giao tiếp. Arrange chuẩn bị, Act thực thi, Assert đối chiếu. Lưu lệnh, phiên bản và log theo ID.

|ID|Mục tiêu|Phụ trách|Loại|Điều kiện|Arrange|Act|Assert|Thực tế|Trạng thái|Minh chứng dự kiến|
|---|---|---|---|---|---|---|---|---|---|---|
|TC01|Sinh Low|Lũy|Unit|Generator sẵn sàng|Low 1/20 đường/điểm, cùng nguồn và seed 42|Sinh hai lần, giải mã và so nền, đối chiếu cả ba mức theo mục A|Đạt đủ A, gồm pixel, tham số, nhãn và tái lập|L02 · test_generator.py|PASS|evidence/tests/approved/L02-review.txt|
|TC02|Sinh Medium|Lũy|Unit|Generator sẵn sàng|Medium 3/80 đường/điểm, cùng nguồn và seed 42|Sinh hai lần, giải mã và so nền, đối chiếu cả ba mức theo mục A|Đạt đủ A, gồm pixel, tham số, nhãn và tái lập|L02 · test_generator.py|PASS|evidence/tests/approved/L02-review.txt|
|TC03|Sinh High|Lũy|Unit|Generator sẵn sàng|High 5/160 đường/điểm, cùng nguồn và seed 42|Sinh hai lần, giải mã và so nền, đối chiếu cả ba mức theo mục A|Đạt đủ A, gồm pixel, tham số, nhãn và tái lập|L02 · test_generator.py|PASS|evidence/tests/approved/L02-review.txt|
|TC04|Cấu hình lỗi|Lũy|Unit|Generator sẵn sàng|length = 0|gọi generator|từ chối trước khi ghi|L02 · test_generator.py|PASS|evidence/tests/approved/L02-review.txt|
|TC05|Ảnh và nhãn|Lũy|Integration|Generator sẵn sàng|manifest|duyệt và mở từng ảnh|ID và khóa ngoại đúng theo B, đối chiếu nhãn với nguồn trước khi biến đổi|L04A kiểm smoke, full và khóa máy tổng hợp theo B|PASS|evidence/tests/L04A/|
|TC06|OCR mẫu đã biết|Trung|Integration|Tesseract và ảnh lab|ảnh test có nhãn|đo rồi đối chiếu|So độc lập với nhãn, kiểm đúng cả chuỗi rỗng và lỗi theo C|CHƯA ĐO|NOT RUN|evidence/tests/TC06/|
|TC07|OCR thiếu ảnh|Trung|Unit|Tesseract và ảnh lab|đường dẫn không tồn tại|nạp ảnh|báo FileNotFoundError|CHƯA ĐO|NOT RUN|evidence/tests/TC07/|
|TC08|OCR ảnh lỗi|Trung|Unit|Tesseract và ảnh lab|PNG hỏng|giải mã|báo lỗi định dạng, không ghi dự đoán|CHƯA ĐO|NOT RUN|evidence/tests/TC08/|
|TC09|Kích thước CNN|Trâm|Unit|CNN và tập riêng|lô N ảnh|đọc tensor|shape N×1×64×160, nhãn N×5 `int64` (`0..31`), lô cuối giữ trục N (`test_cnn.py`: `2` ca)|PASS|evidence/tests/approved/A02-A04-cnn-tests.txt|
|TC10|Đầu ra CNN|Trâm|Unit|CNN và tập riêng|lô hợp lệ|chạy forward|shape N×5×32 (`train`/`eval`, `N=16,4,1`), kiểm metadata run, va chạm/thu hồi ghi và từ chối checkpoint thiếu/sai `dataset_identity` hoặc `manifest_sha256` (`8` ca)|PASS|evidence/tests/approved/A02-A04-cnn-tests.txt|
|TC11|Tách tập|Trâm|Integration|CNN và tập riêng|manifest.csv nhóm theo split|so từng cặp tập, source_id và dấu vết ảnh|0 giao nguồn/pixel, đúng tỷ lệ 80/10/10, tách bạch tiền kiểm toàn vẹn ảnh `test` với việc không dùng `test` khi học/chọn, khóa gốc ảnh loader và chặn `--skip-identity` ở CLI/API (`5` ca)|PASS|evidence/tests/approved/A02-A04-cnn-tests.txt|
|TC12|Trả lời đúng|Quân|Unit|Phiên lab có đồng ý|đáp án trùng|gửi một lần|đúng, chỉ một dòng|CHƯA ĐO|NOT RUN|evidence/tests/TC12/|
|TC13|Sai hoặc rỗng|Quân|Unit|Phiên lab có đồng ý|chuỗi sai rồi chuỗi rỗng trên hai lượt|gửi từng lượt|cả hai sai, không bỏ lượt|CHƯA ĐO|NOT RUN|evidence/tests/TC13/|
|TC14|Ẩn danh|Quân|Integration|Lab cách ly, chưa mời người|CSV khảo sát|kiểm trường và các nhánh D|đạt toàn bộ D|CHƯA ĐO|NOT RUN|evidence/tests/TC14/|
|TC15|Thống kê|Quân|Unit|Bảng đã kiểm tay|nhóm lượt đã kiểm tay và nhóm trống|tính theo mức|đúng công thức C, nhóm rỗng CHƯA ĐO|CHƯA ĐO|NOT RUN|evidence/tests/TC15/|
|TC16|Trước và sau phòng thủ|Cả nhóm|Integration|Đủ ba bảng|manifest, common.csv và ba bảng đã khóa|đối chiếu hai phạm vi và đối chứng E|đạt E, báo chênh lệch không áp đặt chiều|CHƯA ĐO|NOT RUN|evidence/tests/TC16/|

## Điều kiện bắt buộc trong từng ca

Áp dụng [hợp đồng dữ liệu](DATA_CONTRACT.md). Mỗi nhánh dưới đây kế thừa ID, chủ nhiệm, trạng thái và nơi lưu minh chứng của ca cha. Ghi kết quả riêng từng nhánh khi thực hiện, chỉ đạt khi tất cả nhánh đạt.

### A · TC01–03

Kiểm PNG 160×64 mở được và nhãn dài 5 thuộc alphabet 32 ký tự duy nhất. Đối chiếu số thao tác vẽ thực tế trong khung với cấu hình Low 1/20, Medium 3/80, High 5/160 đường/điểm. So pixel giải mã với ảnh nền và giữa ba mức cho cùng nguồn. Ảnh phải thay đổi và khác nhau từng cặp. Lặp seed 42 cùng môi trường phải tái lập pixel và nhãn. Thử sao chép một cấu hình sang cả ba tên, kiểm tra phải phát hiện và từ chối. Không dùng độ chính xác để suy ra mức.

### B · TC05 và TC11

Kiểm sample_id duy nhất, source_id lặp cùng split là hợp lệ. Đối chiếu common.csv với test. Thử khóa rỗng, khóa ngoại lạ, sai mức, ảnh ngoài gốc và nguồn qua hai split, từng trường hợp phải được báo lỗi. Với TC05 kiểm khóa (run_id,method,sample_id) trên bảng máy theo schema, cho phép khác run hoặc method, từ chối trùng bộ ba. Kiểm lại khi tích hợp TC16.

### C · TC06 và TC15

Thử đúng, sai, sai độ dài, khoảng trắng, chữ thường và blank. Chỉ strip và upper, sai và blank vẫn thuộc mẫu số. Đối chiếu số lượt dự kiến với dòng thiếu, technical_error và dữ liệu bị loại. Báo riêng số lượng, lý do và tỷ lệ lỗi, không biến lỗi thành blank. TC15 kiểm nhóm chẵn, lẻ, rỗng, tính tay accuracy, trung bình, trung vị. Kiểm đồng hồ với khoảng chuẩn 1 giây phải ra 1000 ms, loại giá trị âm hoặc không hữu hạn.

### D · TC14 và TC12

TC14 kiểm từ chối không tạo dữ liệu, rút lui xóa phiên và bản sao, rà CSV, log và ảnh chụp không có PII. Thử ID thiếu, sample_id ngoài danh sách chung, level sai và duration_ms âm phải bị chặn. TC12 kiểm gửi hai lần khi tải lại kể cả trial_id mới, chỉ một lượt hợp lệ cho cùng phiên, người và mẫu. Cho phép người khác cùng mẫu và một người nhiều mẫu, cấm trùng trial_id.

### E · TC16

Kiểm riêng Full Test Evaluation trên toàn test và Common Human-Machine Evaluation trên đúng 15 ID đã khóa trước dự đoán, 5 mỗi mức. So tập ID từng phương pháp với danh sách, không nhân bản dòng máy. Đối soát ≥10 người hoàn tất, ≥150 lượt hợp lệ, giờ đo, mẫu số và lượt loại. Thử thiếu hoặc thừa một ID phải báo chênh lệch.

Đối chứng máy dùng Low trước và High sau trên các cặp cùng source_id của test. Giữ nhãn, ảnh nền, kích thước, seed, thiết bị, phiên bản, cấu hình xử lý và mô hình cố định, chỉ thay cấu hình nhiễu. Báo cả Medium. Trên tập chung so mô tả theo mức cho cả ba phương pháp, không gọi là ghép cặp theo nguồn nếu khác nguồn. Báo chênh lệch điểm phần trăm và ms, không giả định High kém hơn.

### F · Kiểm giao diện 1.0.0 khi triển khai

Đối chiếu từng hàm với [ma trận API](ARCHITECTURE.md). L03 kiểm dữ liệu, path, header, nguồn, split, common, ảnh và metadata. L04A bổ sung kiểm khóa bảng máy theo B.

- TC05 kiểm đủ 150 ảnh smoke, 40/5/5 nguồn, 15 ID test. Từ chối tráo checksum giữa profile, sai định dạng ID và trùng cặp nguồn/mức.
- TC06–08 phân biệt lỗi trước đo với lỗi engine sau nạp. TC09–11 kiểm lô cuối N=1, chỉ số 0–31, checkpoint không tương thích và không truy cập test khi học.
- TC12–14 thử gửi lại sau khởi động lại, kiểm từ chối UUID sai và xóa phiên khi rút lui.
- TC15 kiểm phiên mất toàn bộ 15 lượt, lỗi rồi thử lại, hai đẳng thức đối soát và mẫu số 0. TC16 kiểm đủ 6 và 9 nhóm, biểu đồ ghi ms và %, UI không hiển thị đáp án.


### Review L02

TC01–03 kiểm thao tác vẽ thật và pixel. TC04 kiểm kiểu, biên và cấu hình. Các ca tích hợp test_smoke_guard, test_tc05_smoke, test_smoke_interrupted_write và test_smoke_reproducible dùng thư mục tạm. TC05 tổng thể vẫn PARTIAL. Bản nhật ký đã duyệt tại evidence/tests/approved/L02-review.txt.

### L03 · TC05 PARTIAL

Chạy nhanh bằng python -m pytest -q. Để chạy cả test_full_roundtrip, đặt $env:DT23_FULL_TEST='1' trong PowerShell rồi chạy lại toàn bộ. Test chậm tạo bộ độc lập trong thư mục tạm. Không chạy trên bộ chính thức. Kiểm lỗi CSV, khóa độc quyền, PNG, nhãn, split, common, metadata, ghi dở, rollback và bảo toàn các profile khác. Xác minh full thực tế bằng [quy trình bàn giao](../data/README.md). Lưu log tại evidence/tests/L03-pytest.txt và evidence/generator/L03/. TC06–16 chưa được xác nhận bởi L03.

### Review phương pháp L03

Đặt DT23_FULL_TEST=0 nếu chỉ kiểm hồi quy nhanh. Test đơn vị kiểm logic từng hàm, ví dụ nhãn và thao tác vẽ. test_full_plan kết hợp kiểm quy tắc chia với kiểm đầu vào. Các ca dùng hệ thống tệp, khóa, tiến trình con, ghi lỗi, xác minh hoặc rollback là kiểm thử tích hợp. test_lock_between_processes kiểm lần chiếm khóa thứ hai, test_interrupted_publisher mô phỏng tiến trình dừng sau khi tạo thư mục ảnh và test_rehashed_wrong_split kiểm split sai dù đã cập nhật checksum. TC05 vẫn PARTIAL. Xem evidence/tests/L03-review-pytest.txt.

### L03-FINAL · PA1-v1

Chạy PowerShell từ gốc với `$env:DT23_FULL_TEST='1'` rồi `python -m pytest -v`. Unit test test_pa1_without_smoke so hai lần sinh nhãn với 5.050 nhãn phân biệt tính riêng. Integration test test_full_roundtrip kiểm sự tách biệt nhãn và pixel khi đã có smoke. Chạy thêm CLI full trong hai workspace chưa có smoke và so 15.002 tệp dữ liệu cùng 1 metadata từng byte. test_rehashed_swap phải từ chối ảnh tráo dù đã băm lại. test_double_failure phải giữ khóa có chủ và cảnh báo khi publish và rollback cùng lỗi. TC05 PARTIAL đến khi kiểm khóa bảng kết quả máy.

Minh chứng riêng tại evidence/generator/L03-FINAL/ và evidence/tests/L03-FINAL-pytest.txt. Log L03 trước đó chỉ dùng cho lịch sử.

### L04A · TC05 PASS

Các trạng thái PARTIAL phía trên là lịch sử L02–L03. Đối chiếu mục B bằng test_tc05 và tests/test_common.py. Unit test kiểm dòng, chuẩn hóa, UUID4, thời gian, khóa, liên kết bảng và định danh. Integration test đọc CSV, kiểm PNG và chuyển hướng trong thư mục tạm. Kiểm smoke với nguồn tái tạo, kiểm full hiện có bằng validator L03 và đối chiếu khóa ngoại Common Set. Kiểm trùng bộ ba, nhận cùng ID ở run hoặc method khác. Không dùng fixture làm kết quả đo.

Chạy `python -m pytest tests/test_common.py tests/test_generator.py tests/test_dataset.py -v`. Lưu log tại evidence/tests/L04A/. TC06–16 vẫn chưa được nghiệm thu. Khi tích hợp TC16, đối chiếu lại bảng máy thực tế với manifest và danh sách lượt dự kiến.

### L04A-REVIEW · Hồi quy

Từ chối manifest, Common Set và báo cáo tổng hợp rỗng. Khi đã có bảng tham chiếu hợp lệ, cho phép không có dòng kết quả để đối soát lượt thiếu. Kiểm summary với mẫu số 0, sai tổng, ngoài miền và tỷ lệ sai. Kiểm tra định danh thiếu từng trường kể cả khi hai bản giống nhau. TC05 PASS, vẫn phải kiểm dữ liệu đo thật ở TC16. Log riêng tại evidence/tests/L04A/review-*.txt.

### L04A-GIT · Summary PA1

Với 2 câu đúng trên 3 lượt hợp lệ, test_summary_pa1 kiểm giá trị CSV 66.66666666666667 và từ chối tỷ lệ đã làm tròn 66.67 hoặc có ký hiệu %. Khi hiển thị dùng 66.67%. Xem [hợp đồng](DATA_CONTRACT.md).

Trong evidence/tests/approved/L04A/, cases.json ghi danh sách ban đầu (99 đạt, 13 bỏ qua). [review-quick.txt](../evidence/tests/approved/L04A/review-quick.txt) và [review.json](../evidence/tests/approved/L04A/review.json) thuộc lần review trước khi thêm test Summary PA1. TC05 dùng khóa tổng hợp, cần kiểm lại bảng đo thật ở TC16.

### A02–A05 · TC09–TC11 PASS

Trâm đã hoàn thiện bộ kiểm thử `tests/test_cnn.py` (`15` ca PASS trên Python `3.11.0`, `torch==2.12.1+cpu`), gồm: TC09 (`test_tc09`, `test_tc09_alphabet_encoding_and_validation`), TC10 & hardening (`test_tc10`, `test_tc10_evaluator_and_incompatible_checkpoints`, `test_tc10_missing_or_corrupt_test_image_stops_before_eval`, `test_tc10_dataset_identity_cross_check_and_read_machine`, `test_regression_rejects_missing_or_corrupt_checkpoint_identity`, `test_regression_rejects_mismatched_checksum_and_incompatible_dataset`, `test_tc10_writes_evaluation_run_metadata_and_checksums`, `test_regression_output_collisions_and_rollback_on_write_error`) và TC11 (`test_tc11`, `test_tc11_adversarial_manifest_and_common_cases`, `test_tc11_train_never_accesses_test_and_is_reproducible`, `test_regression_forbids_skip_identity_on_official_full_cli_and_api`, `test_regression_binds_loader_image_root_to_verified_dataset`). Nhật ký đã lọc đường dẫn cá nhân lưu tại [A02-A04-cnn-tests.txt](../evidence/tests/approved/A02-A04-cnn-tests.txt).
