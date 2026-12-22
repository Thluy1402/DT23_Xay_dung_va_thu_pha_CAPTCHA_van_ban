# Nhật ký Trâm

## Tuần 1

- Công việc và người thực hiện — Trâm xác minh môi trường kiểm thử cục bộ (`Python 3.13.14`, `torch 2.16.0+cpu`, `pillow 13.0.0`, `numpy 2.4.6`, `pytest 9.2.0`; ghi nhận lệch mục tiêu `Python 3.11` / `torch==2.12.1+cpu` của `requirements.txt`), đối chiếu hợp đồng `DATA_CONTRACT.md` v1.0.0, `ARCHITECTURE.md` và `smoke` L02 (`manifest.csv` SHA-256 `c0b33ba2...`). Hoàn thành A01: thiết kế luồng tensor `N×1×64×160 → N×5×32`, chốt cấu hình `config/cnn.json` (`device=cpu`, `batch_size=16`, `num_workers=0`, dự phòng `fallback_batch_size=8`) và vẽ sơ đồ kiến trúc `cnn_architecture_tensor.png`.
- Tệp và PR — Nhánh `feature/tram-cnn` trên nền `develop`, cập nhật `config/cnn.json`, `evidence/cnn/approved/cnn_architecture_tensor.png`.
- Kết quả — Kiến trúc `CaptchaCNN` (`576,512` tham số, ~`2.20 MiB` fp32) dùng 4 khối `Conv2d + GroupNorm(8) + ReLU + MaxPool2d(2)` và 5 đầu vị trí độc lập, bảo đảm tương thích lô `N=1` ở cả `train()` và `eval()`.
- Khó khăn — Khi thử nghiệm nút cổ chai tuyến tính đơn `256` chiều trên 1.050 mẫu giả lập, độ chính xác validation bị nghẽn ở `4.8%`; đã chuyển sang 5 đầu tuyến tính theo vị trí kết hợp đảo cực `1 - x`, giúp validation tăng lên `47.5%` ký tự (`61.2%` với BN) sau 12–13 epoch.
- Kế hoạch tiếp — Triển khai A02 (`dataset.py`, `model.py`) và kiểm thử TC09–TC10.

## Tuần 2

- Công việc và người thực hiện — Trâm hoàn thiện A02 (`src/cnn/dataset.py`, `src/cnn/model.py`, `src/cnn/__init__.py`), A03 (`src/cnn/train.py`) và A04 (`src/cnn/evaluator.py`), kèm 9 ca kiểm thử tự động trong `tests/test_cnn.py` cho TC09–TC11 và tích hợp `L04A` (`validate`, `normalize`, `read_machine`, `dataset_identity`, `require_same_dataset`). Chạy dựng và xác minh bộ dữ liệu Full PA1-v1 (`L03`), sau đó huấn luyện (`12 epochs`, `seed=42`) và đo chính thức trên tập test `1,500` ảnh (`run_id=full_l03_seed42`).
- Tệp và PR — `src/cnn/dataset.py`, `src/cnn/model.py`, `src/cnn/train.py`, `src/cnn/evaluator.py`, `src/cnn/__init__.py`, `tests/test_cnn.py`, `models/cnn_best.pt` (cục bộ), `evidence/cnn/results.csv` (cục bộ), `evidence/cnn/runs/full_l03_seed42/` (cục bộ), `evidence/tests/TC09..TC11/` (cục bộ) và `evidence/tests/approved/A02-A04-cnn-tests.txt`.
- Kết quả — `pytest -v tests/test_cnn.py` đạt `9/9 PASSED`; `train()` chọn Epoch 12 theo validation (`val_char_acc = 99.88%`, `val_seq_acc = 99.40%`, `val_loss = 0.009795`, tổng thời gian CPU `802.717 s`); `evaluate()` trên Full Test (`1,500` ảnh) đạt **Low `100.00%` (500/500)**, **Medium `99.80%` (499/500)**, **High `99.00%` (495/500)**, tổng **`99.60%` (1,494/1,500)**, median suy luận CPU `2.43 ms/ảnh`, và trên `Common 15 ID` đạt `100.00% (15/15)`.
- Khó khăn — Khi chạy kiểm thử Windows có thể phát sinh khóa tệp tạm trong `tmp_path` nếu gọi `build_dataset` lặp lại quá nhanh; đã tối ưu fixture dùng chung theo module kèm sao chép riêng cho từng ca kiểm thử.
- Kế hoạch tiếp — Hoàn thiện báo cáo `05_cnn.md`, biểu đồ chính thức và slide gửi Quân cho A05.

## Tuần 3

- Công việc và người thực hiện — Trâm hoàn thành A05: đồng bộ nhánh `feature/tram-cnn` lên `develop` mới nhất (`9a6e398`), đối chiếu log huấn luyện `full_l03_seed42`, kiểm định `evidence/cnn/results.csv` qua `read_machine`, xuất 4 biểu đồ chính thức (`cnn_architecture_tensor.png`, `full_training_curves.png`, `full_test_metrics.png`, `cpu_ram_projection.png`), hoàn thiện chương `docs/report/05_cnn.md` và soạn `evidence/cnn/approved/slide_cnn.md` gửi Quân ghép slide chung.
- Tệp và PR — `config/cnn.json`, `src/cnn/*`, `tests/test_cnn.py`, `docs/report/05_cnn.md`, `docs/worklogs/Tram.md`, `evidence/cnn/approved/`, `evidence/tests/approved/A02-A04-cnn-tests.txt`; commit trên nhánh `feature/tram-cnn` và push để Lũy review PR vào `develop`.
- Kết quả — Hoàn thành đủ mã nguồn, kiểm thử TC09–11 (`9/9 PASSED`), trọng số `models/cnn_best.pt`, bảng đo chính thức `evidence/cnn/results.csv` (`1,500` dòng hợp lệ), minh chứng đã rà riêng tư, báo cáo và slide phần CNN.
- Khó khăn — Chênh lệch nhỏ ở môi trường `.venv` kiểm thử (`Python 3.13.14`, `torch 2.16.0+cpu` thay vì `Python 3.11`, `torch==2.12.1+cpu` trong `requirements.txt`); đã ghi nhận minh bạch trong nhật ký và báo cáo để nhóm trưởng kiểm tra khi tích hợp L05/L06.
- Kế hoạch tiếp — Phối hợp với Quân (Q04/Q05) và Lũy (L04/L05) chạy kiểm thử tích hợp `TC16` ngay khi `OCR` (`T03`) và `Khảo sát` (`Q03`) hoàn tất.
