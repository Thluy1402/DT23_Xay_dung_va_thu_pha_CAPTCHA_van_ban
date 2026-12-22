# Kiến trúc L01 · hợp đồng 1.0.0

Các mũi tên biểu diễn dữ liệu trong lab. main.py hiện chỉ in trạng thái. L03 giữ ba API generator, hỗ trợ smoke và full cùng kiểm tra dữ liệu. L04A triển khai Common. Các API chuyên môn khác vẫn là khung trên nhánh này. Không chạy nghiệp vụ khi import.

```mermaid
flowchart LR
 G[Generator và Noise] --> D[Dataset PNG và manifest]
 D --> T[Test đã khóa]
 D --> V[Train và validation]
 V --> W[Trọng số đã chọn]
 T --> O[OCR]
 T --> N[CNN]
 W --> N
 T --> C[Common set 15 ID]
 C --> S[Khảo sát tự nguyện]
 C --> E[Evaluation]
 S --> E
 O --> E
 N --> E
 E --> F[Full Test chỉ máy]
 E --> H[Common người và máy]
 F --> P[Charts]
 H --> P
 P --> U[UI và báo cáo]
```

## Ma trận giao diện

Đường dẫn tính từ src/. Cột người dùng chỉ nơi nhận kết quả, có thể qua CSV. Lỗi là hành vi dự kiến khi triển khai. Mọi thao tác tệp có thể ném OSError. Từ chối sai schema bằng ValueError trước khi ghi. Dừng nếu đầu ra mới đã tồn tại, ngoại trừ kho phiên cập nhật có kiểm tra khóa.

|Module và chủ nhiệm|Chữ ký|Người dùng|Điều kiện đầu vào và kết quả|Lỗi|Kiểm thử|
|---|---|---|---|---|---|
|common/contracts.py · Lũy|`validate(record: Row, schema: str) -> Row`|Mọi bộ đọc|Kiểm một dòng theo tên schema, trả dòng hợp lệ. Bộ đọc kiểm khóa liên dòng.|ValueError|TC05, TC14|
|common/utils.py · Lũy|`resolve_image(relative_path: str) -> Path`|OCR, CNN, survey|Giải đường dẫn tương đối tới PNG lab tồn tại trong gốc cho phép.|ValueError, FileNotFoundError|TC05, TC07|
|generator/captcha_generator.py · Lũy|`generate(label: str, config: Config, seed: int) -> Image`|dataset_builder|Từ nhãn hợp lệ và cấu hình tạo nền 160×64 trong bộ nhớ.|ValueError|TC01, TC02, TC03, TC04|
|generator/dataset_builder.py · Lũy|`verify_dataset(config: Config, profile: str) -> dict`|L03 và các bên nhận|Kiểm bộ đã hoàn tất, trả metadata khi hợp lệ.|ValueError, OSError|TC05|
|generator/noise.py · Lũy|`apply_noise(image: Image, level: str, config: Config, seed: int) -> Image`|dataset_builder|Từ nền và mức hợp lệ tạo bản nhiễu mới, giữ nguyên nền.|ValueError|TC01, TC02, TC03|
|generator/dataset_builder.py · Lũy|`build_dataset(config: Config, profile: str, root: Path) -> tuple[Path, Path]`|Lũy → OCR, CNN, survey|Dùng thư mục chưa có sản phẩm và profile đã duyệt, ghi PNG rồi trả manifest và common cùng phiên bản.|ValueError, FileExistsError|TC05, TC11|
|ocr/recognizer.py · Trung|`recognize(image: Image, config: Config) -> str`|ocr.evaluator|Nhận ảnh lab đã giải mã và engine sẵn sàng, trả chuỗi thô kể cả rỗng.|RuntimeError|TC06|
|ocr/evaluator.py · Trung|`evaluate(manifest: Path, config: Config, run_id: str, output: Path) -> Path`|comparison|Đọc test đã khóa, nạp ảnh trước đo, trả CSV OCR theo run.|FileNotFoundError, OSError, technical_error|TC06, TC07, TC08, TC16|
|cnn/dataset.py · Trâm|`load_split(manifest: Path, split: str) -> Dataset[tuple[Tensor, Tensor, str]]`|train, cnn.evaluator|Từ một split sạch trả tập các bộ ảnh, nhãn và sample_id.|ValueError, OSError|TC09, TC11|
|cnn/model.py · Trâm|`build_model(config: Config) -> Module`|train, cnn.evaluator|Với cấu hình v1 trả mô hình nhận N×1×64×160 và xuất logits N×5×32.|ValueError|TC09, TC10|
|cnn/train.py · Trâm|`train(manifest: Path, config: Config, checkpoint: Path) -> Path`|cnn.evaluator|Sau kiểm giao nguồn, học trên train và chọn theo validation, trả đường dẫn trọng số cố định.|ValueError, RuntimeError|TC10, TC11|
|cnn/evaluator.py · Trâm|`evaluate(manifest: Path, config: Config, checkpoint: Path, run_id: str, output: Path) -> Path`|comparison|Nạp trọng số tương thích và test khóa, trả CSV CNN theo run.|RuntimeError, technical_error|TC10, TC16|
|survey/survey_manager.py · Quân|`submit(trial: Row, answer: str, manifest: Path, common: Path) -> Row`|UI → storage|Với phiên đồng thuận và lượt thuộc common, chấm trong bộ nhớ và trả dòng Human cho máy chủ.|ValueError|TC12, TC13, TC14|
|survey/storage.py · Quân|`save(record: Row, output: Path) -> str`|UI|Kiểm dòng Human và khóa trên đĩa, ghi đúng một lần rồi trả trial_id.|ValueError, OSError|TC12, TC14|
|survey/storage.py · Quân|`withdraw(session_id: str, output: Path) -> None`|UI|Với phiên đang mở, xóa mọi dòng và bản sao của phiên trước khi xác nhận.|OSError|TC14|
|evaluation/metrics.py · Quân|`summarize(records: list[Row], method: str, level: str, expected: int, excluded: int) -> Row`|comparison|Nhận một nhóm đã đối soát và số đếm không âm, trả một dòng tổng hợp kể cả nhóm rỗng.|ValueError|TC15|
|evaluation/comparison.py · Quân|`compare(manifest: Path, common: Path, human: Path, ocr: Path, cnn: Path, sessions: dict[str, str], root: Path) -> tuple[Path, Path]`|charts, báo cáo|Ghép các bản cùng phiên bản với danh sách phiên, trả full_test.csv và common.csv tổng hợp theo thứ tự.|ValueError, OSError|TC15, TC16|
|evaluation/charts.py · Quân|`plot(summary: Path, output: Path) -> Path`|UI, báo cáo|Đọc một bảng tổng hợp, trả PNG có đơn vị và chú thích nhóm thiếu.|ValueError, OSError|TC16|
|ui/app.py · Quân|`render() -> None`|Streamlit|Đọc cấu hình lab, hiển thị luồng đồng thuận hoặc báo cáo tổng hợp, giữ nhãn ở máy chủ.|Thông báo lỗi và dừng lượt|TC12, TC13, TC14, TC16|

## Cách nối các giao diện

- Config là dict[str, object] đọc từ JSON tương ứng. Row là dict[str, str] theo [hợp đồng](DATA_CONTRACT.md), kể cả số đã tuần tự hóa. schema nhận manifest, common, machine hoặc human. Path là pathlib.Path cục bộ. Image là PIL.Image.Image. Không đọc URL.
- Builder chia nguồn trước, gọi generate một lần mỗi nguồn rồi apply_noise ba lần. Với nguồn thứ i đánh số từ 1, seed nền bằng 42 + 4i và ba seed nhiễu lần lượt bằng seed nền cộng 1, 2, 3. Ghi phông, phiên bản và checksum theo [quy tắc dữ liệu](../data/README.md).
- Dataset và Module thuộc torch.utils.data và torch.nn. Mỗi phần tử có ảnh torch.Tensor float32 [1,64,160] trong [0,1], đích int64 [5] theo chỉ số alphabet 0–31 và ID chuỗi. Ghép lô giữ trục N kể cả lô cuối. Chỉ chuyển ảnh cho forward. Đánh giá thời gian từng ảnh từ sau giải mã PNG, gồm chuyển tensor. Tách nạp trọng số khỏi đồng hồ.
- Hai evaluator nhận đường dẫn CSV đích riêng từng run. Thiếu ảnh hoặc PNG hỏng khi kiểm đầu vào thì dừng và báo lỗi tệp. Lỗi xử lý riêng từng ảnh sau kiểm tra sinh technical_error và log lý do. Máy chỉ đối chiếu nhãn sau dự đoán.
- UI dùng đường dẫn chuẩn của hợp đồng. Chỉ sau đồng thuận mới tạo phiên và xáo 15 ID. trial phía máy chủ gồm session_id, participant_id, trial_id, sample_id và duration_ms đo từ hiển thị đến gửi. submit tra level và nhãn ở máy chủ. UI gọi save trước khi chuyển ảnh. Lỗi kỹ thuật dùng dòng Human trống điểm và thời gian. Khi rút lui gọi withdraw, xóa bộ nhớ phiên, báo nếu chưa xóa được. Không trả dòng chấm cho trình duyệt.
- sessions ánh xạ session_id sang participant_id ẩn danh của mọi phiên dự kiến sau khi loại phiên rút lui, kể cả phiên thiếu toàn bộ lượt. Quân giữ cục bộ theo [giao thức](SURVEY_PROTOCOL.md). compare kiểm khóa, dựng danh sách dự kiến, gọi summarize cho từng nhóm, ghi vào evidence/comparison/. plot nhận riêng từng bảng. UI chỉ mở báo cáo ở chế độ tổng hợp sau khảo sát.

## Bàn giao

1. Lũy quản lý schema và API tại L01. Bàn giao smoke ngày 06 tại L02 để Trung, Trâm và Quân kiểm giao tiếp trước ngày 09. Không trộn smoke với số liệu.
2. L03 khóa manifest và 15 ID chung. Mọi bên kiểm đúng phiên bản và từng khóa theo hợp đồng. sample_id được lặp giữa các run, phương pháp và người, không từ chối ID lặp hợp lệ. Trả PR kèm lý do nếu sai khóa ngoại, đơn vị hoặc khóa duy nhất của bảng.
3. L04 kiểm API bằng smoke. Trung giao T03, Trâm A04, Quân Q03. Quân tính riêng Full Test Evaluation và Common Human-Machine Evaluation, Trung đối chiếu tại Q04/T04.
4. L05 kiểm biên bản, hai bảng, TC01–16 và lỗi chặn. Lũy điều phối nhập main sau review, kiểm thử và nghiệm thu. Chủ module xác nhận trước khi tích hợp.

[Hợp đồng](DATA_CONTRACT.md)

Xem [các việc song song](management/INTEGRATION_PLAN.md).

## L03-FINAL

Builder áp dụng [PA1-v1](DATA_CONTRACT.md) trước bước render. Validator kiểm cấu trúc và đường dẫn, dựng lại RGB từ nhãn và seed cho từng mức, kiểm trùng pixel, metadata và đối chiếu phiên bản tham chiếu cố định. Tham chiếu dùng trình tự nhãn, split, chọn ID và tuần tự hóa riêng nhưng cùng bộ render L02. Sai khác thư viện có thể làm kiểm tra thất bại. Việc này không chứng minh bộ render đúng tuyệt đối.

Khóa tạo độc quyền lưu PID, thời điểm UTC và profile. Publish di chuyển từng thành phần, metadata cuối cùng. Nếu hoàn tác lỗi, giữ khóa và ghi dấu .full.recovery. Mất điện có thể để lại khóa dù không có dấu phụ. Không đọc khi có một trong hai. Xem [phục hồi](../data/README.md).

### L04A · Cách dùng Common

Chạy từ gốc dự án. Trong src/common/utils.py, gọi `dataset_identity(profile)` một lần mỗi đợt, lưu năm trường định danh cùng log. Hàm gọi verify_dataset của L03 để kiểm cả provenance và pixel. Khác CRLF/LF có thể làm thay đổi băm mã nguồn. Không sửa metadata để bỏ qua lỗi. Gọi `require_same_dataset(left, right)` trước khi ghép. Từ chối bản lịch sử và fallback. Chỉ gọi resolve_image với đường dẫn lấy từ manifest đã xác minh, vì riêng đường dẫn không chứng minh phiên bản.

Trong src/common/contracts.py, validate kiểm từng dòng dạng chuỗi và trả bản sao. `normalize(value)` chỉ strip rồi upper trước khi ghi. `validate_table(rows, schema, manifest, common)` kiểm các dòng hiện có, khóa, split và điểm máy. Không dùng để chứng minh đủ số dòng hoặc đúng thứ tự CSV. Dataset kiểm đầy đủ qua dataset_identity.

- Trung và Trâm dùng `read_machine(stream, method, manifest)` với stream CSV UTF-8 newline rỗng, một method và một run mỗi tệp. Dùng validate_table cho tập nhiều run đã kiểm định danh. Khi lỗi, ghi tên tệp và lý do, cách ly dữ liệu, không tự bỏ dòng. Không đưa nhãn vào recognizer.
- Quân chỉ chuyển bảng đã loại phiên rút lui theo giao thức. Dùng schema human và cấp cả manifest, common. Chấm trong bộ nhớ. Không lưu câu trả lời. Kiểm danh sách phiên và các vị trí thiếu riêng. Lỗi kỹ thuật có thể thử lại với trial_id mới. Không tạo dòng missing hay withdrawn.
- `validate_summary(rows)` kiểm header tối thiểu theo trường, khóa, tổng số và tỷ lệ trước khi làm tròn. Không tính metrics hay suy ra phiên đã hoàn tất. Giá trị không có mẫu số ghi CHƯA ĐO.

Bảng tham chiếu và báo cáo không được rỗng. validate_table kiểm các dòng được cung cấp, không xác nhận đủ số mẫu. Dùng dataset_identity để xác nhận bộ phát hành đầy đủ. Với kết quả máy hoặc Human rỗng, đối chiếu danh sách dự kiến để đếm missing. Không suy ra người tham gia đã xác nhận hoàn tất từ số dòng Human. Theo [Summary PA1](DATA_CONTRACT.md), validate_summary kiểm tỷ lệ theo độ chính xác tính toán trước khi ghi CSV. Chỉ làm tròn hai chữ số khi trình bày.
