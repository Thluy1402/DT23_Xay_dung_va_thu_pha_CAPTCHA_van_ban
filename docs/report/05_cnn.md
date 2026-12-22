# CNN

Phụ trách — Trâm · **A01–A05 COMPLETED** (đã hoàn tất toàn bộ mã nguồn, kiểm thử TC09–11, huấn luyện và đánh giá chính thức trên bộ Full PA1-v1 `15.000` ảnh, đối chiếu L04A `dataset_identity`/`read_machine`, biểu đồ và slide)

Nội dung cần viết — lý thuyết, kiến trúc, cài đặt, chia tập, huấn luyện, đánh giá.

Minh chứng cần đính kèm — đối chiếu log, trọng số, công thức, ví dụ tính tay và TC09–11.

Hoàn thành khi đủ nội dung, kiểm tra được minh chứng và đối chiếu log, trọng số, công thức, ví dụ tính tay và TC09–11.

## Bản thảo

### 1. Lý thuyết và bài toán nhận dạng CAPTCHA bằng CNN

Trong hệ thống phòng thí nghiệm cục bộ ĐT23, mỗi ảnh CAPTCHA văn bản có kích thước cố định `160 × 64` pixel chứa một chuỗi gồm đúng `L = 5` ký tự rút từ bảng chữ cái `32` ký tự `ABCDEFGHJKLMNPQRSTUVWXYZ23456789` (loại bỏ các ký tự dễ nhầm `0, 1, I, O`), kèm các đường nhiễu cắt ngang `1 px` và điểm nhiễu theo ba mức `Low (1/20)`, `Medium (3/80)`, `High (5/160)`.

Khác với Tesseract OCR vốn tách vùng ký tự và đối chiếu mẫu theo quy tắc xử lý ảnh cổ điển, mạng nơ-ron tích chập (Convolutional Neural Network — CNN) học trực tiếp các bộ lọc không gian phân cấp (từ nét cạnh, góc chữ ở tầng nông đến cấu trúc chữ cái bất biến trước đường cắt và điểm nhiễu ở tầng sâu) trên toàn bộ ảnh xám đầu vào. Do độ dài chuỗi nhãn cố định (`5` ký tự), bài toán được mô hình hóa thành **5 bài toán phân loại 32 lớp đồng thời** trên cùng bản đồ đặc trưng trích xuất từ backbone CNN:

- Đầu vào chuẩn hóa: tensor $X \in \mathbb{R}^{N \times 1 \times 64 \times 160}$ dạng `torch.float32`, giá trị pixel trong $[0, 1]$.
- Đảo cực tiền cảnh (`invert_foreground = true`): biến đổi $X' = 1 - X$ ngay đầu hàm `forward` để nền trắng (`1.0`) chuyển về `0.0` còn nét chữ và nhiễu đen (`0.0`) trở thành tín hiệu kích hoạt dương `1.0`.
- Đầu ra mô hình: tensor logits $Z \in \mathbb{R}^{N \times 5 \times 32}$, trong đó $Z_{n, p, c}$ là điểm số thô cho mẫu thứ $n$, vị trí ký tự $p \in \{0, 1, 2, 3, 4\}$, lớp ký tự $c \in \{0, \dots, 31\}$.

### 2. Kiến trúc mô hình CaptchaCNN và phương án CPU / dự phòng RAM (A01)

#### 2.1. Thiết kế luồng tensor và lựa chọn kiến trúc 5 đầu vị trí

Trong quá trình thử nghiệm thiết kế ban đầu trên tập giả lập nội bộ (`1.050` ảnh train / `150` ảnh validation), kiến trúc dùng gộp trung bình `AdaptiveAvgPool2d(2, 5)` qua một nút cổ chai tuyến tính chung `1280 → 256 → 160` gặp hiện tượng nghẽn vị trí (độ chính xác ký tự validation chỉ dao động quanh mức ngẫu nhiên `3.2%–4.8%` sau 12 epoch) do làm mờ ranh giới không gian ngang giữa 5 ký tự và gây nhiễu gradient chéo.

Kiến trúc chốt cuối cùng trong `src/cnn/model.py` (`CaptchaCNN`) và `config/cnn.json` loại bỏ nút cổ chai chung, giữ nguyên bản đồ đặc trưng không gian cuối `(N, 64, 4, 10)` và gắn **5 đầu phân loại tuyến tính độc lập** (`ModuleList` gồm 5 lớp `Linear(2560 → 32)`). Đồng thời mô hình dùng `GroupNorm(8, C)` thay cho `BatchNorm2d` để không bao giờ gặp lỗi khi lô cuối có kích thước `N = 1` trong cả chế độ `train()` lẫn `eval()`.

Bảng chi tiết luồng kích thước tensor và số lượng tham số (kiểm chứng trực tiếp qua `src/cnn/model.py`):

| Tầng / Khối | Cấu hình | Tensor đầu ra | Số tham số |
|---|---|---|---:|
| Đầu vào + Đảo cực | Ảnh xám `[0, 1]`, $1 - X$ | $N \times 1 \times 64 \times 160$ | `0` |
| Conv Block 1 | `Conv2d(1→32, 3×3, pad=1, bias=False)` + `GroupNorm(8,32)` + `ReLU` + `MaxPool2d(2,2)` | $N \times 32 \times 32 \times 80$ | `352` |
| Conv Block 2 | `Conv2d(32→64, 3×3, pad=1, bias=False)` + `GroupNorm(8,64)` + `ReLU` + `MaxPool2d(2,2)` | $N \times 64 \times 16 \times 40$ | `18,560` |
| Conv Block 3 | `Conv2d(64→128, 3×3, pad=1, bias=False)` + `GroupNorm(8,128)` + `ReLU` + `MaxPool2d(2,2)` | $N \times 128 \times 8 \times 20$ | `73,984` |
| Conv Block 4 | `Conv2d(128→64, 3×3, pad=1, bias=False)` + `GroupNorm(8,64)` + `ReLU` + `MaxPool2d(2,2)` | $N \times 64 \times 4 \times 10$ | `73,856` |
| Duỗi phẳng & Dropout | `Flatten(1)` + `Dropout(p=0.2)` | $N \times 2560$ | `0` |
| 5 đầu vị trí độc lập | $5 \times \text{Linear}(2560 \rightarrow 32)$ (`stack dim=1`) | $N \times 5 \times 32$ | `409,760` |
| **Tổng cộng** | **CaptchaCNN (`positional_linear_5`)** | **$N \times 5 \times 32$** | **`576,512`** |

Minh họa sơ đồ tensor xem tại [cnn_architecture_tensor.png](../../evidence/cnn/approved/cnn_architecture_tensor.png).

#### 2.2. Phương án chạy CPU và dự phòng RAM

Theo kết quả kiểm kê môi trường `ENV01` của nhóm (4 nhân / 8 luồng, RAM khả dụng khởi điểm ~2.24 GiB), `config/cnn.json` khóa phương án CPU mặc định với `device: "cpu"`, `batch_size: 16`, `num_workers: 0`, `epochs: 12`:

1. **Nạp dữ liệu lười (Lazy loading theo lô)**: `CaptchaDataset` chỉ giữ danh sách `(Path, label_tensor[5], sample_id)` (~2 MB cho 15.000 mẫu), giải mã từng PNG trong `__getitem__` thay vì giữ toàn bộ 15.000 tensor ảnh trong RAM.
2. **Đo thực nghiệm RAM và thời gian CPU**:
   - Đo Peak Working Set (RSS) trên smoke (`GetProcessMemoryInfo`): `batch_size = 16` đạt Peak RSS `498.47 MB` (RSS sau train `415.47 MB`, tăng `216.15 MB` so với tiến trình rỗng); phương án dự phòng `fallback_batch_size = 8` giảm Peak RSS xuống `421.40 MB` (tiết kiệm `77.07 MB`).
   - Huấn luyện thực tế toàn bộ **Full PA1-v1 (`12,000` train / `1,500` validation, `12 epochs`)** với `batch_size = 16, num_workers = 0`: hoàn tất trong **`802.717 s` (~`13.38 phút`)** trên CPU (`~61–66 s/epoch` cho train và `~3.1 s/epoch` cho validation).
3. **Kế hoạch dự phòng**: Nếu chạy trên máy có RAM khả dụng thấp hơn `1.5 GiB`, hạ `batch_size` xuống `8`; nếu thời gian CPU vượt ngưỡng, báo nhóm trưởng theo chính sách `fallback` trong [DATA_CONTRACT.md](../DATA_CONTRACT.md).

Xem biểu đồ tài nguyên tại [cpu_ram_projection.png](../../evidence/cnn/approved/cpu_ram_projection.png).

### 3. Cài đặt module, kiểm soát chia tập và tích hợp L04A (A02–A03)

Gói `src/cnn/` cài đặt đầy đủ chữ ký hợp đồng `1.0.0` trong [ARCHITECTURE.md](../ARCHITECTURE.md) và tích hợp bộ kiểm định chung `src/common/` từ `L04A`:

- `src/cnn/dataset.py`:
  - `load_split(manifest: Path, split: str, *, expected_root: Path | None = None) -> Dataset[tuple[Tensor, Tensor, str]]`: gọi `validate(row, "manifest")` của `src/common/contracts.py`, ràng buộc gốc đọc ảnh với thư mục dữ liệu đã xác minh (`expected_root`, không fallback sang `cwd` và từ chối symlink/junction thoát gốc), kiểm tra tính duy nhất `sample_id` và `(source_id, level)`, chống rò rỉ `source_id` hoặc trùng băm tệp ảnh giữa các split, và giải mã kiểm định PNG `160 × 64` cho split được yêu cầu.
  - `verify_split_integrity(manifest: Path, *, expected_root: Path | None = None)`: kiểm toán toàn diện cho **TC11**, xác minh đủ 3 split, đủ 3 mức nhiễu mỗi nguồn, đúng tỷ lệ `80/10/10` theo từng mức và giải mã ảnh trên cả 3 split (`train`, `validation`, `test`) để kiểm tra không trùng mã băm pixel giữa bất kỳ cặp split nào. Việc đọc và giải mã ảnh `test` trong hàm này (cũng như trong `dataset_identity("full")`) **chỉ phục vụ mục đích xác minh tính toàn vẹn và chống rò rỉ dữ liệu**, tách biệt hoàn toàn với việc sử dụng dữ liệu `test` trong quá trình học.
- `src/cnn/model.py`: `validate_cnn_config(config)` và `build_model(config)` tạo `CaptchaCNN`, kiểm tra chặt kiểu dữ liệu (từ chối `bool`/`float` cho kích thước nguyên, từ chối trạng thái `NOT_IMPLEMENTED` hoặc tensor sai shape).
- `src/cnn/train.py`: `train(manifest, config, checkpoint)` bắt buộc xác minh `dataset_identity("full")` và ràng buộc đúng một gốc ảnh duy nhất (`verified_root`) cho cả `validate_manifest` lẫn `load_split` ở cả CLI lẫn lời gọi trực tiếp (đã loại bỏ `--skip-identity`), kiểm tra không trùng lặp đường dẫn đầu ra/không ghi đè và dọn sạch sản phẩm dở nếu ghi log lỗi, khóa seed (`42`), rồi phân tách rõ hai pha:
  1. *Pha tiền kiểm toàn vẹn trước khi học*: `dataset_identity("full")` và `validate_manifest(..., require_all_splits=True, require_ratio=True)` đọc tệp ảnh và kiểm hàm băm của cả 3 split (bao gồm `test`) **chỉ để xác minh tính toàn vẹn dữ liệu nguồn, checksum và cô lập split**.
  2. *Pha huấn luyện và chọn mô hình*: chỉ gọi `load_split` cho `train` và `validation`; **quá trình học chỉ sử dụng tập `train`, chọn checkpoint tối ưu bằng tập `validation` theo `(val_seq_acc, val_char_acc, -val_loss)`, tuyệt đối không đưa mẫu hay nhãn `test` vào `DataLoader`, lan truyền xuôi/ngược hoặc điều chỉnh mô hình**, rồi lưu nguyên tử checkpoint `weights_only=True`-safe kèm `manifest_sha256`, `dataset_identity`, `model_spec` và lịch sử epoch.
- `src/cnn/evaluator.py`: `evaluate(manifest, config, checkpoint, run_id, output)` bắt buộc kiểm tra sự tồn tại và hợp lệ của `dataset_identity` trong checkpoint đối với đánh giá chính thức (từ chối checkpoint thiếu/sai phiên bản), đối chiếu `manifest_sha256` trong checkpoint với `manifest` đang đánh giá, xác minh `dataset_meta` truyền vào thực sự khớp với file `manifest.csv`/`common.csv` và đúng gốc ảnh `verified_root` mà loader sử dụng, cấm `--skip-identity` ở cả CLI lẫn lời gọi trực tiếp trên tập `full` hoặc đầu ra chính thức, kiểm tra không trùng chéo giữa `output`/`metadata_path`/`error_log` (kể cả `.errors.json` dự phòng) và thu hồi toàn bộ tệp vừa tạo nếu xảy ra lỗi ghi nửa chừng, tiền kiểm toàn bộ ảnh `test` mở được PNG `160 × 64` trước khi đo, tách bước nạp mô hình và giải mã PNG khỏi đồng hồ `perf_counter`, chuẩn hóa dự đoán bằng `normalize()`, ghi nhận lỗi riêng thành `status=technical_error`, kiểm tra CSV đầu ra bằng `read_machine(stream, "CNN", manifest)` và xuất nguyên tử JSON metadata cho từng run (`results.metadata.json` gồm `run_id`, `dataset_identity`, `checkpoint_sha256`, `config`, `environment` và `results_csv_sha256`) để Quân đối chiếu.

### 4. Huấn luyện, chọn checkpoint và kết quả thực nghiệm trên Full PA1-v1 (A03–A05)

Toàn bộ quá trình huấn luyện và đo lường chính thức được thực hiện trên bộ dữ liệu **Full PA1-v1** đã được Lũy khóa và kiểm chứng tại `L03`/`L04A`:
- `dataset_version`: `full-bf488be714c2bb22696d85802644af1c1688f2d41bff5dca41fd498efbc5f24a`
- `data/captchas/manifest.csv` SHA-256: `a0c41c3365af7d1325e94f4402b986c44d9503b12f5ccb24bdbc35273d393998` (`12,000` train / `1,500` val / `1,500` test, `5,000` nguồn độc lập)
- `data/captchas/common.csv` SHA-256: `1909db0a8f2883676a5084c0fd02c029065f85f14bf37a60681666eac35563ae` (`15` ID test chung, `5` mỗi mức)

#### 4.1. Diễn biến huấn luyện (`run_id = full_l03_seed42`, `seed = 42`, `12 epochs`)
- Epoch 1: `train_loss = 2.0898`, `train_char_acc = 40.66%`, `train_seq_acc = 14.38%` | `val_loss = 0.3002`, `val_char_acc = 91.13%`, `val_seq_acc = 64.47%`.
- Epoch 3: `train_seq_acc = 97.40%` | `val_char_acc = 98.56%`, `val_seq_acc = 93.87%` (`val_loss = 0.0558`).
- Epoch 6: `val_char_acc = 99.36%`, `val_seq_acc = 97.20%` (`val_loss = 0.0295`).
- Epoch 9: `val_char_acc = 99.45%`, `val_seq_acc = 97.73%` (`val_loss = 0.0250`).
- **Epoch 12 (được chọn theo validation)**: `train_loss = 0.005351`, `train_char_acc = 99.84%`, `train_seq_acc = 99.23%` | **`val_loss = 0.009795`, `val_char_acc = 99.88%`, `val_seq_acc = 99.40%`**.
- Trọng số lưu cục bộ tại `models/cnn_best.pt` (SHA-256 `713cc2587b3eacca601615e73b1845d64d27116540b3bf59ae4ee2020f82e509`, `2,315,965` bytes); log đầy đủ tại `evidence/cnn/runs/full_l03_seed42/train_log.json` (SHA-256 `d67f63317c7e12dea9fe83628da9c94fa81371803180c848f61744426088d465`). *(Phân tách rõ giữa tiền kiểm toàn vẹn và quá trình học: quá trình học chỉ dùng split `train` và chọn checkpoint dùng split `validation`; việc đọc tệp/băm/ảnh `test` ở bước tiền kiểm `dataset_identity("full")` và cổng `validate_manifest` trước khi học chỉ phục vụ xác minh tính toàn vẹn dữ liệu nguồn, không dùng dữ liệu `test` để học, trích chọn đặc trưng hay điều chỉnh mô hình.)*
- Xem biểu đồ quá trình học tại [full_training_curves.png](../../evidence/cnn/approved/full_training_curves.png).

#### 4.2. Kết quả đánh giá trên tập Test (`evidence/cnn/results.csv`, SHA-256 `22d5546c9ccc1ca81d0c6d74fff9fef24873b277af3e5f629ad53684a58465f7`)

Tệp kết quả gốc `run_id = full_l03_seed42` đã được giữ nguyên không ghi đè (SHA-256 `22d5546c9ccc1ca81d0c6d74fff9fef24873b277af3e5f629ad53684a58465f7`), qua kiểm định `read_machine(stream, "CNN", manifest)` với `1,500/1,500` dòng hợp lệ (`status=answered`, `blank=0`, `missing=0`, `technical_errors=0`), kèm metadata đối chiếu cục bộ tại `evidence/cnn/runs/full_l03_seed42/results.metadata.json` (`9106218be85115d8103fa5579a768e4620423774d5a1035a71b05b9376f60a9e`).

Trên môi trường chuẩn `Python 3.11.0` + `torch==2.12.1+cpu` theo `requirements.txt`, nhóm đã giữ nguyên `models/cnn_best.pt` và chạy hai lượt đánh giá kiểm chứng độc lập vào thư mục riêng:
- `run_id = full_l03_seed42_py311`: `evidence/cnn/runs/full_l03_seed42_py311/results.csv` (SHA-256 `e9cae6aeddba9b5c922289f8e8da7c0865d26f451e166cba659b958abc710506`), metadata `442d506cf30d29e479a16775678b08c938790d13a2f780530d3907f36ff8defe` (`1,494/1,500` = `99.60%`, `Common 15 ID` = `15/15` = `100.00%`, `0` sai khác dự đoán so với `full_l03_seed42`).
- `run_id = full_l03_seed42_py311_f5` (chạy sau khi hoàn thiện ràng buộc gốc ảnh `F5-1` và kiểm soát va chạm/thu hồi ghi `F5-2`): `evidence/cnn/runs/full_l03_seed42_py311_f5/results.csv` (SHA-256 `04b42b78a6a48661b01dbf2e23b1e18b6adadc7fdff0bbd991de562f6b684b4c`), `results.metadata.json` (`92a23be72ca9bc89d951f719456182c3329e0a426055f2573cb4c9e1ff23d91a`), `errors.json` (`37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570`, `[]`) — tiếp tục xác nhận `0/1,500` sai khác dự đoán (`99.60%` Full Test, `15/15` Common 15 ID, mean/median suy luận CPU `2.646 ms` / `2.565 ms`).

1. **Full Test Evaluation (`n = 1,500`, 500 ảnh/mức)**:

| Mức | expected | valid | correct | wrong | blank | missing | technical_errors | Accuracy toàn chuỗi | Char Accuracy | Mean (ms) | Median (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Low | 500 | 500 | 500 | 0 | 0 | 0 | 0 | `100.00%` | `100.00%` | `2.46` | `2.41` |
| Medium | 500 | 500 | 499 | 1 | 0 | 0 | 0 | `99.80%` | `99.96%` | `2.49` | `2.43` |
| High | 500 | 500 | 495 | 5 | 0 | 0 | 0 | `99.00%` | `99.80%` | `2.52` | `2.46` |
| **Tổng cộng** | **1,500** | **1,500** | **1,494** | **6** | **0** | **0** | **0** | **`99.60%`** | **`99.92%`** | **`2.49`** | **`2.43`** |

2. **Common 15-ID Subset (`n = 15`, lọc từ cùng `run_id = full_l03_seed42` theo `common.csv`)**:

| Mức | expected | valid | correct | wrong | blank | missing | technical_errors | Accuracy toàn chuỗi | Char Accuracy | Mean (ms) | Median (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Low | 5 | 5 | 5 | 0 | 0 | 0 | 0 | `100.00%` | `100.00%` | `2.58` | `2.54` |
| Medium | 5 | 5 | 5 | 0 | 0 | 0 | 0 | `100.00%` | `100.00%` | `2.51` | `2.47` |
| High | 5 | 5 | 5 | 0 | 0 | 0 | 0 | `100.00%` | `100.00%` | `2.66` | `2.42` |
| **Tổng cộng** | **15** | **15** | **15** | **0** | **0** | **0** | **0** | **`100.00%`** | **`100.00%`** | **`2.59`** | **`2.47`** |

*(Ghi chú PA1: Các bảng lưu CSV giữ nguyên độ chính xác tính toán như `99.8`, `99.6`, chỉ làm tròn 2 chữ số thập phân khi trình bày. Xem biểu đồ đối chiếu tại [full_test_metrics.png](../../evidence/cnn/approved/full_test_metrics.png) và biên bản tổng hợp tại [A01-A05-full-summary.txt](../../evidence/cnn/approved/A01-A05-full-summary.txt).)*

#### 4.3. Nhận xét và đánh giá bảo mật (Low → High)
- Khi nhiễu tăng từ `Low` (`1` đường / `20` điểm) lên `High` (`5` đường / `160` điểm), độ chính xác của CNN giảm từ `100.00%` xuống `99.00%` (`-1.00 điểm phần trăm`), chỉ sai `6/1,500` ảnh test, và độ trễ trung vị tăng không đáng kể (`+0.05 ms`).
- Điều này cho thấy các nhiễu tuyến tính đơn giản trên phông chữ cố định (`Aileron Regular 30 px`, không xoay/uốn sóng/chồng lấn chữ) không đủ cản trở mô hình học sâu khi mô hình tiếp cận được tập huấn luyện cùng phân phối (`12,000` ảnh).

### 5. Đối chiếu kiểm thử TC09–TC11

Đã hoàn thiện `15` ca kiểm thử tự động trong `tests/test_cnn.py` (không còn `skip` hay `NotImplementedError`), chạy `15/15 PASSED` trên môi trường chuẩn `Python 3.11.0` + `torch==2.12.1+cpu` và lưu log đã rà riêng tư tại [A02-A04-cnn-tests.txt](../../evidence/tests/approved/A02-A04-cnn-tests.txt):

| Mã ca | Nhiệm vụ | Hàm kiểm thử trong `tests/test_cnn.py` | Kết quả thực tế |
|---|---|---|---|
| **TC09** | Kích thước CNN | `test_tc09`, `test_tc09_alphabet_encoding_and_validation` | **PASS** (`2` ca) — Kiểm tensor `[1,64,160]` float32 `[0,1]`, nhãn `[5]` int64 `0..31`, lô cuối `N=1` và đủ 32 ký tự |
| **TC10** | Đầu ra CNN, Evaluator, Identity & Ghi an toàn | `test_tc10`, `test_tc10_evaluator_and_incompatible_checkpoints`, `test_tc10_missing_or_corrupt_test_image_stops_before_eval`, `test_tc10_dataset_identity_cross_check_and_read_machine`, `test_regression_rejects_missing_or_corrupt_checkpoint_identity`, `test_regression_rejects_mismatched_checksum_and_incompatible_dataset`, `test_tc10_writes_evaluation_run_metadata_and_checksums`, `test_regression_output_collisions_and_rollback_on_write_error` | **PASS** (`8` ca) — Kiểm logits `N×5×32` ở `N=16, 4, 1` (`train()` & `eval()`), từ chối checkpoint thiếu/sai `dataset_identity`, sai/thiếu `manifest_sha256` hoặc truyền sai `dataset_meta`, kiểm tra va chạm đầu ra và thu hồi tệp nếu lỗi ghi, xác minh `read_machine` và xuất metadata JSON kèm checksum mỗi run |
| **TC11** | Tách tập, Gắn gốc ảnh & Khóa xác minh Full | `test_tc11`, `test_tc11_adversarial_manifest_and_common_cases`, `test_tc11_train_never_accesses_test_and_is_reproducible`, `test_regression_forbids_skip_identity_on_official_full_cli_and_api`, `test_regression_binds_loader_image_root_to_verified_dataset` | **PASS** (`5` ca) — Phát hiện giao `source_id`, trùng pixel ảnh giữa split, phá tỷ lệ `80/10/10`, sai `common.csv`, đường dẫn thoát `data/captchas/`, tách bạch kiểm tra toàn vẹn đầu vào với việc không dùng `test` khi học/chọn mô hình, tái lập `seed=42`, chặn `--skip-identity` ở CLI/API trên tập `full`, và ràng buộc gốc đọc ảnh của loader với dataset đã xác minh (từ chối hai gốc dữ liệu khác nhau dù trùng checksum) |

### Công thức

1. **Kích thước đầu ra tầng tích chập 2D và MaxPool2D**:
   Với ảnh đầu vào $(H_{in}, W_{in})$, bộ lọc kích thước $k = 3$, phần đệm $p = 1$, bước trượt $s = 1$:
   $$H_{conv} = \left\lfloor \frac{H_{in} + 2p - k}{s} \right\rfloor + 1 = H_{in}, \quad W_{conv} = W_{in}$$
   Sau `MaxPool2d(kernel_size=2, stride=2)`:
   $$H_{out} = \left\lfloor \frac{H_{conv}}{2} \right\rfloor, \quad W_{out} = \left\lfloor \frac{W_{conv}}{2} \right\rfloor$$

2. **Chuẩn hóa nhóm (`GroupNorm`) cho lô kích thước bất kỳ ($N \ge 1$)**:
   Chia $C$ kênh thành $G = 8$ nhóm (mỗi nhóm $C/G$ kênh). Với mỗi mẫu $n$ và nhóm $g$, chuẩn hóa trên tập phần tử $S_{n,g}$ gồm $(C/G) \times H \times W$ phần tử:
   $$\hat{x}_i = \frac{x_i - \mu_{n,g}}{\sqrt{\sigma_{n,g}^2 + \epsilon}}, \quad y_i = \gamma_c \hat{x}_i + \beta_c$$
   Do thống kê tính độc lập trên từng mẫu $n$, mô hình hoạt động ổn định ngay cả khi lô cuối có $N = 1$.

3. **Hàm mất mát Cross-Entropy đa vị trí ($L = 5$, $K = 32$)**:
   Với mỗi mẫu $n$ và nhãn thật $y_{n,p} \in \{0, \dots, 31\}$ ở vị trí $p \in \{0, \dots, 4\}$:
   $$P_{n,p,c} = \frac{\exp(Z_{n,p,c})}{\sum_{j=0}^{31} \exp(Z_{n,p,j})}$$
   $$\mathcal{L} = -\frac{1}{N \cdot L} \sum_{n=1}^{N} \sum_{p=0}^{L-1} \log P_{n, p, y_{n,p}}$$

4. **Số lượng tham số và bộ nhớ trọng số (`fp32`)**:
   - Khối tích chập không bias (`bias=False`) kèm `GroupNorm`: $\text{Params}_{conv} = (C_{in} \cdot C_{out} \cdot k^2) + 2 C_{out}$.
   - Mỗi đầu vị trí `Linear(D, K)`: $\text{Params}_{head} = D \cdot K + K$.
   - Dung lượng trọng số `float32`: $\text{Size}_{\text{MiB}} = \frac{4 \times \text{TotalParams}}{1024^2}$.

5. **Chỉ số đánh giá theo hợp đồng `DATA_CONTRACT.md`**:
   - $\text{Accuracy}_{\text{seq}}(\%) = \frac{100}{n} \sum_{i=1}^{n} \mathbb{I}[\hat{y}_i = y_i]$ (với $n$ gồm `answered` và `blank`).
   - $\text{Mean}_{\text{ms}} = \frac{1}{n} \sum_{i=1}^{n} t_i$, $\text{Median}_{\text{ms}}$ là trung vị sau khi sắp tăng $t_i$.

### Ví dụ tính tay

1. **Tính tay kích thước tensor và tổng tham số mô hình `CaptchaCNN`**:
   - Đầu vào $(64, 160)$ qua 4 khối `Conv(3×3, pad=1)` + `MaxPool(2,2)`:
     - Khối 1 (`1→32`): $(64, 160) \xrightarrow{\text{Pool2}} (32, 80)$; tham số $= 1\cdot 32\cdot 9 + 2\cdot 32 = 288 + 64 = 352$.
     - Khối 2 (`32→64`): $(32, 80) \xrightarrow{\text{Pool2}} (16, 40)$; tham số $= 32\cdot 64\cdot 9 + 2\cdot 64 = 18{,}432 + 128 = 18{,}560$.
     - Khối 3 (`64→128`): $(16, 40) \xrightarrow{\text{Pool2}} (8, 20)$; tham số $= 64\cdot 128\cdot 9 + 2\cdot 128 = 73{,}728 + 256 = 73{,}984$.
     - Khối 4 (`128→64`): $(8, 20) \xrightarrow{\text{Pool2}} (4, 10)$; tham số $= 128\cdot 64\cdot 9 + 2\cdot 64 = 73{,}728 + 128 = 73{,}856$.
   - Duỗi phẳng: $D = 64 \times 4 \times 10 = 2{,}560$.
   - 5 đầu vị trí (`Linear(2560 → 32)`): mỗi đầu có $2{,}560 \times 32 + 32 = 81{,}952$ tham số $\Rightarrow 5 \times 81{,}952 = 409{,}760$ tham số.
   - Tổng tham số $= 352 + 18{,}560 + 73{,}984 + 73{,}856 + 409{,}760 = 576{,}512$ tham số (khớp chính xác với `parameter_count = 576512` trong `train_log.json`).
   - Dung lượng trọng số `fp32`: $576{,}512 \times 4 = 2{,}306{,}048\text{ bytes} \approx 2.1992\text{ MiB}$.

2. **Tính tay độ chính xác Full Test (`full_l03_seed42`, `n = 1,500`)**:
   - Mức `Low`: $500/500$ đúng $\Rightarrow \text{Accuracy} = \frac{100 \times 500}{500} = 100.00\%$.
   - Mức `Medium`: $499/500$ đúng ($1$ sai) $\Rightarrow \text{Accuracy} = \frac{100 \times 499}{500} = 99.80\%$.
   - Mức `High`: $495/500$ đúng ($5$ sai) $\Rightarrow \text{Accuracy} = \frac{100 \times 495}{500} = 99.00\%$.
   - Cộng gộp toàn tập theo quy tắc PA1: $\text{correct} = 500 + 499 + 495 = 1{,}494$, $\text{valid} = 500 + 500 + 500 = 1{,}500$:
     $$\text{Accuracy}_{\text{Full}} = \frac{100 \times 1{,}494}{1{,}500} = 99.60\%$$
   - Chênh lệch `High` so với `Low`: $99.00\% - 100.00\% = -1.00$ điểm phần trăm.

3. **Tính tay độ trễ `Common` mức `Low` (`5` mẫu trong `common.csv`, `evidence/cnn/results.csv`)**:
   - 5 giá trị `duration_ms` thực đo của nhóm `Low` trong `common.csv`: `2.540`, `2.324`, `3.115`, `2.397`, `2.545` ms.
   - Tổng thời gian: $2.540 + 2.324 + 3.115 + 2.397 + 2.545 = 12.921\text{ ms}$.
   - Trung bình: $\text{Mean}_{\text{ms}} = 12.921 / 5 = 2.5842 \approx 2.58\text{ ms}$.
   - Sắp tăng: `[2.324, 2.397, 2.540, 2.545, 3.115]` $\Rightarrow$ Trung vị ở vị trí thứ 3 là `2.540 ms` (`2.54 ms` khi làm tròn 2 chữ số).
