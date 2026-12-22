# Slide phần CNN · Trâm (gửi Quân ghép mục 10 trong Slide_OUTLINE)

## Slide 1 · Mục tiêu và bài toán CNN (A01)
- **Mục tiêu**: Xây dựng mô hình CNN gọn nhẹ huấn luyện và suy luận trên CPU (`batch_size=16, num_workers=0`) để đánh giá khả năng phá CAPTCHA văn bản 5 ký tự trên ba mức nhiễu `Low`, `Medium`, `High`.
- **Chuẩn hóa vào/ra theo hợp đồng 1.0.0**:
  - Đầu vào: Ảnh xám `160 × 64` chuẩn hóa `[0, 1]`, tensor $N \times 1 \times 64 \times 160$, đảo cực tiền cảnh $1 - X$.
  - Đầu ra: Tensor logits $N \times 5 \times 32$ cho 5 vị trí ký tự thuộc bảng 32 ký tự `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`.
- **Minh họa**: [cnn_architecture_tensor.png](cnn_architecture_tensor.png).

## Slide 2 · Kiến trúc CaptchaCNN & Tối ưu hội tụ (A01–A02)
- **Backbone 4 khối tích chập**: `Conv(3×3, pad=1) → GroupNorm(8) → ReLU → MaxPool(2×2)` với kênh `1 → 32 → 64 → 128 → 64`, đưa đặc trưng về `(N, 64, 4, 10)`.
- **5 đầu phân loại vị trí độc lập**: `Flatten (2560) → Dropout(0.2) → 5 × Linear(2560 → 32)`, tổng `576,512` tham số (~`2.20 MiB` fp32).
- **Lý do kỹ thuật**:
  - `GroupNorm(8)` xử lý an toàn cả lô cuối $N = 1$ ở cả `train()` và `eval()`.
  - Tách 5 đầu vị trí độc lập khắc phục nghẽn vị trí của nút cổ chai tuyến tính đơn (`4.8%` → `99.88%` char acc trên validation Full).

## Slide 3 · Kiểm soát rò rỉ dữ liệu & Tài nguyên CPU/RAM (A02–A03)
- **Độc lập chia tập & Toàn vẹn dữ liệu (TC11 + L04A)**: Việc đọc tệp/ảnh `test` ở bước tiền kiểm `dataset_identity("full")` và `validate_manifest` chỉ nhằm xác minh tính toàn vẹn dữ liệu nguồn, khóa đúng một gốc ảnh (`expected_root`) và kiểm không giao `source_id`/pixel; quá trình học chỉ dùng `train` và chọn checkpoint bằng `validation`, tuyệt đối không dùng `test` để học hay tinh chỉnh (cấm `--skip-identity` ở cả CLI lẫn API trực tiếp).
- **Chọn checkpoint theo validation**: Khóa `seed=42`, chọn epoch tối ưu trên `validation` (**Epoch 12**: `val_char_acc = 99.88%`, `val_seq_acc = 99.40%`, `val_loss = 0.009795`).
- **Tài nguyên CPU/RAM** ([cpu_ram_projection.png](cpu_ram_projection.png)):
  - Lazy loading giữ RAM thấp (`498.5 MB` Peak RSS ở `batch_size=16`, dự phòng `batch_size=8` chỉ `421.4 MB`).
  - Tổng thời gian huấn luyện 12 epochs trên Full `12,000` ảnh train: **`13.38 phút` (`802.7 s`) trên CPU**.

## Slide 4 · Kết quả chính thức Full PA1-v1 & So sánh mức nhiễu (A04–A05)
- **Hiệu năng học & kiểm thử** ([full_training_curves.png](full_training_curves.png), [full_test_metrics.png](full_test_metrics.png)):
  - **Full Test (`n = 1,500`)**: **Low `100.00%` (500/500)** · **Medium `99.80%` (499/500)** · **High `99.00%` (495/500)** · Tổng **`99.60%` (1,494/1,500)**, `0` blank, `0` technical_error.
  - **Common 15 ID (`n = 15`)**: **`100.00%` (15/15)** trên cả 3 mức (`5/5` mỗi mức).
  - **Độ trễ suy luận CPU**: Median **`2.43 ms/ảnh`** (mean **`2.49 ms/ảnh`**), ổn định qua 3 mức nhiễu (`2.41 → 2.46 ms`).
- **Kiểm thử & Kiểm chứng Python 3.11**: **`15/15` ca `tests/test_cnn.py` (TC09, TC10, TC11, L04A + regression F5-1/F5-2/identity/checksum/metadata)** đạt **PASS** trên `Python 3.11.0` (`torch==2.12.1+cpu`), `evidence/cnn/results.csv` đạt `read_machine`, và hai run kiểm chứng `full_l03_seed42_py311`, `full_l03_seed42_py311_f5` trùng khớp `1,500/1,500` dự đoán với kết quả gốc.

### Ghi chú thuyết trình
- Kết quả `99.60%` chứng minh nhiễu tuyến tính đơn giản (`1–5` đường cắt thẳng `1 px` và `20–160` điểm rời trên phông chữ cố định không xoay/biến dạng) **không đủ chống lại mô hình CNN** khi kẻ tấn công có tập dữ liệu cùng phân phối để huấn luyện, qua đó trả lời trực tiếp bài toán nghiên cứu của đồ án.
