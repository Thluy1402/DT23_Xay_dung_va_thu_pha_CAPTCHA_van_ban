# Kiến trúc dự kiến

```mermaid
flowchart LR
 C[common + config] --> G[generator]
 M[main] --> G
 G --> D[PNG + manifest]
 D --> O[OCR]
 D --> N[CNN]
 D --> U[Streamlit]
 U --> S[survey]
 O --> E[evaluation]
 N --> E
 S --> E
 E --> R[Bảng và biểu đồ]
```

Luồng dữ liệu dự kiến

```mermaid
flowchart TD
 A[Ảnh lab] --> B[Chia theo source_id]
 B --> C[Train và validation]
 C --> D[Trọng số cố định]
 B --> T[Test]
 T --> H[CSV người]
 T --> O[CSV OCR]
 T --> N[CSV CNN]
 D --> N
 H --> J[Đối chiếu ID và mức]
 O --> J
 N --> J
 J --> K[Tỷ lệ đúng và ms]
```

1. Lũy quản lý schema và API tại L01. Bàn giao smoke ngày 06 tại L02 để Trung, Trâm và Quân kiểm giao tiếp trước ngày 09. Không trộn smoke với số liệu.
2. L03 khóa manifest và 15 ID chung. Mọi bên kiểm đúng phiên bản và từng khóa theo hợp đồng. sample_id được lặp giữa các run, phương pháp và người, không từ chối ID lặp hợp lệ. Trả PR kèm lý do nếu sai khóa ngoại, đơn vị hoặc khóa duy nhất của bảng.
3. L04 kiểm API bằng smoke. Trung giao T03, Trâm A04, Quân Q03. Quân tính riêng Full Test Evaluation và Common Human-Machine Evaluation, Trung đối chiếu tại Q04/T04.
4. L05 kiểm biên bản, hai bảng, TC01–16 và lỗi chặn. Lũy điều phối nhập main sau review, kiểm thử và nghiệm thu. Chủ module xác nhận trước khi tích hợp.

[Hợp đồng](DATA_CONTRACT.md)
