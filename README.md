# ĐT23 · CAPTCHA Security Lab

**An toàn Thông tin · 31221010** · [Repository GitHub](https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban)

> Bản tích hợp trên `develop` chạy với Python 3.11. Dùng [hướng dẫn lấy đúng phiên bản](#setup) để tái lập. Xem [bảng và biểu đồ sơ bộ](evidence/tests/approved/L04B/README.md) ngay trong repo.

[Chạy demo](#run) · [Kiểm thử](#tests) · [Phân công](#team) · [Tài liệu](#docs)

## Giới thiệu đề tài

**Xây dựng và thử phá CAPTCHA văn bản** là đồ án ba tuần về khả năng đọc văn bản trên ảnh có nhiễu. Nhóm dùng ảnh tự sinh trong phòng thí nghiệm cục bộ để so sánh người tham gia với Tesseract OCR và một mô hình CNN đơn giản.

## Bài toán nghiên cứu

**CAPTCHA văn bản còn phân biệt được người với máy không?** Ở mỗi mức nhiễu, nhóm so sánh tỷ lệ đọc đúng toàn bộ chuỗi và thời gian cần để đưa ra câu trả lời. Mức nhiễu cao hơn có thể ảnh hưởng đến cả người dùng, vì vậy cần đo hai chỉ số cùng nhau.

## Mục tiêu

- Tạo ba mức nhiễu có thể kiểm chứng trên ảnh và tái tạo từ cùng cấu hình.
- Đo hai phương pháp máy trên toàn bộ tập kiểm thử.
- So sánh người và máy trên cùng 15 ảnh, công bố mẫu số, lượt thiếu và lỗi kỹ thuật.

## Phạm vi và nguyên tắc an toàn

Chỉ dùng ảnh do nhóm tự sinh trong lab cục bộ. Không thu ảnh công cộng, kết nối hệ thống xác thực thật, tự động truy cập website, vượt xác thực, né cơ chế chống bot hoặc cung cấp dịch vụ giải bên ngoài.

Người tham gia có quyền từ chối và rút lui theo [giao thức khảo sát](docs/SURVEY_PROTOCOL.md). Không ghi thông tin nhận dạng. Chỉ chia sẻ thống kê tổng hợp và minh chứng đã kiểm tra quyền riêng tư.

## Chức năng

| Thành phần | Trách nhiệm | Đầu ra |
|---|---|---|
| Generator | Tạo ảnh ở ba mức Low, Medium, High | PNG và danh mục mẫu |
| OCR và CNN | Đánh giá cùng tập kiểm thử đã khóa | Kết quả từng phương pháp theo lần đo |
| Giao diện và khảo sát | Xin đồng thuận, hiển thị ảnh, đo thời gian | Lượt giải ẩn danh lưu cục bộ |
| Thống kê | Kiểm tra dữ liệu, tính chỉ số, so sánh theo mức | Hai bảng tổng hợp và biểu đồ |

### Thông số thiết kế

Ảnh PNG 160 × 64 px, nhãn 5 ký tự thuộc `ABCDEFGHJKLMNPQRSTUVWXYZ23456789` (32 ký tự), seed 42. Đầu vào CNN có dạng N × 1 × 64 × 160. Dùng CPU mặc định, GPU tùy chọn.

| Mức | Đường nhiễu | Điểm nhiễu | Train | Validation | Test |
|---|---:|---:|---:|---:|---:|
| Low | 1 | 20 | 4.000 | 500 | 500 |
| Medium | 3 | 80 | 4.000 | 500 | 500 |
| High | 5 | 160 | 4.000 | 500 | 500 |
| **Tổng** | | | **12.000** | **1.500** | **1.500** |

Bộ full có 15.000 ảnh, chia 80/10/10 theo nguồn trước khi tạo biến thể. Các ảnh cùng nguồn nằm trong cùng một tập. Không dùng tập test để chọn tham số.

## Công nghệ sử dụng

| Công việc | Công nghệ |
|---|---|
| Chạy demo và kiểm kê | Python 3.11, thư viện chuẩn, packaging để đọc ràng buộc phiên bản |
| Ảnh và nhận dạng | Pillow, Tesseract OCR, pytesseract, PyTorch |
| Giao diện và phân tích | Streamlit, NumPy, Pandas, Matplotlib |
| Kiểm thử và cộng tác | pytest, Git, GitHub, Markdown |

## Kiến trúc hệ thống

```mermaid
flowchart LR
    C[Cấu hình và quy tắc chung] --> G[Sinh ảnh]
    G --> D[Ảnh và manifest]
    D --> M[OCR và CNN]
    D --> S[15 ảnh test chung]
    S --> U[Khảo sát cục bộ]
    M --> F[Đánh giá toàn tập test]
    M --> L[Lọc theo 15 ID chung]
    S --> L
    L --> H[So sánh người và máy]
    U --> H
```

## Quy trình hoạt động

1. Khóa phiên bản dữ liệu và lưu phân chia trong một `manifest.csv`. Chọn trước 5 ảnh test mỗi mức bằng seed 42, lưu ID vào `common.csv`.
2. Đánh giá OCR và CNN trên toàn bộ test. Lọc đúng 15 ID từ cùng lần đo để so sánh với người.
3. Mời ít nhất 10 người, mỗi người giải cùng 15 ảnh theo thứ tự xáo riêng. Mục tiêu tối thiểu 150 lượt hợp lệ.
4. Tính riêng từng bảng theo phương pháp và mức. Câu sai hoặc trống vẫn thuộc mẫu số. Báo tỷ lệ đúng toàn chuỗi, trung bình và trung vị thời gian (ms), số lượt thiếu và tỷ lệ lỗi kỹ thuật.

Thời gian người tính từ khi máy chủ gửi ảnh cho giao diện đến khi nhận biểu mẫu, có thể gồm độ trễ mạng. Thời gian máy gồm tiền xử lý đến dự đoán, loại trừ huấn luyện và khởi tạo một lần. Các lượt của cùng người có liên quan với nhau. Không suy rộng từ mẫu nhỏ.

## Cấu trúc thư mục chi tiết

Cây dưới đây mô tả bản chia sẻ dự kiến. Tên trong ngoặc vuông chỉ người phụ trách. Các tệp `.gitkeep` giữ thư mục trống cho sản phẩm sẽ tạo sau.

```text
DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban/
    .gitignore – [Lũy] Loại môi trường và dữ liệu riêng
    README.md – [Lũy] Điều phối dự án
    README.txt – [Lũy] Hướng dẫn nộp bài
    config/
        captcha.json – [Lũy] Cấu hình captcha
        cnn.json – [Trâm] Cấu hình cnn
        ocr.json – [Trung] Cấu hình ocr
        survey.json – [Quân] Cấu hình survey
    data/
        README.md – [Lũy] Quản lý dữ liệu
        captchas/
            .gitkeep – [Lũy] Giữ thư mục data/captchas
        survey/
            .gitkeep – [Quân] Giữ thư mục data/survey
    docs/
        AI_USAGE.md – [Lũy] Khai báo hỗ trợ trong hồ sơ học phần
        ARCHITECTURE.md – [Lũy] Kiến trúc dự kiến
        ASSIGNMENT.md – [Lũy] Phân công chi tiết
        CONTRIBUTION_CONFIRMATION.md – [Lũy] Xác nhận đóng góp
        DATA_CONTRACT.md – [Lũy] Hợp đồng dữ liệu
        DEMO_SCRIPT.md – [Quân] Kịch bản thuyết trình
        GIT_WORKFLOW.md – [Lũy] Git và Pull Request
        PEER_REVIEW_TEMPLATE.md – [Lũy] Phiếu đánh giá riêng
        PROJECT_PLAN.md – [Lũy] Kế hoạch ba tuần
        SUBMISSION_CHECKLIST.md – [Lũy] Checklist nộp bài
        SURVEY_PROTOCOL.md – [Quân] Quy trình khảo sát
        TEST_PLAN.md – [Lũy] Kế hoạch kiểm thử
        management/
            CHANGELOG.md – [Lũy] Lịch sử thay đổi
            INTEGRATION_PLAN.md – [Lũy] Kế hoạch tích hợp
            REVIEW_LOG.md – [Lũy] Nhật ký review
            TASK_TRACKER.md – [Lũy] Theo dõi nhiệm vụ
        presentation/
            SLIDE_OUTLINE.md – [Quân] Dàn ý slide
        report/
            00_cover.md – [Lũy] Bìa
            01_introduction.md – [Lũy] Giới thiệu
            02_theory_threat_model.md – [Trung] Lý thuyết và mối đe dọa
            03_design.md – [Lũy] Thiết kế và cài đặt
            04_ocr.md – [Trung] Cài đặt OCR
            05_cnn.md – [Trâm] CNN
            06_testing_results.md – [Quân] Thử nghiệm
            07_evaluation.md – [Quân] Đánh giá
            08_contribution.md – [Lũy] Đóng góp
            09_references.md – [Lũy] Tài liệu tham khảo
        tasks/
            Luy.md – [Lũy] Hướng dẫn Lũy
            Quan.md – [Lũy] Hướng dẫn Quân
            Tram.md – [Lũy] Hướng dẫn Trâm
            Trung.md – [Lũy] Hướng dẫn Trung
        worklogs/
            Luy.md – [Lũy] Nhật ký Lũy
            Quan.md – [Quân] Nhật ký Quân
            Tram.md – [Trâm] Nhật ký Trâm
            Trung.md – [Trung] Nhật ký Trung
    evidence/
        README.md – [Lũy] Quy tắc minh chứng
        cnn/
            .gitkeep – [Trâm] Giữ thư mục evidence/cnn
        comparison/
            .gitkeep – [Quân] Giữ thư mục evidence/comparison
        generator/
            .gitkeep – [Lũy] Giữ thư mục evidence/generator
        ocr/
            .gitkeep – [Trung] Giữ thư mục evidence/ocr
        screenshots/
            .gitkeep – [Quân] Giữ thư mục evidence/screenshots
        tests/
            .gitkeep – [Lũy] Giữ thư mục evidence/tests
    main.py – [Lũy] Trạng thái và lệnh so sánh sơ bộ
    models/
        .gitkeep – [Trâm] Giữ thư mục models
    requirements.txt – [Lũy] Phiên bản Python trực tiếp và gián tiếp
    scripts/
        check_environment.py – [Lũy] Kiểm kê môi trường
        check_submission.py – [Lũy] Kiểm kê hồ sơ
    src/
        __init__.py – [Lũy] Khai báo gói src
        cnn/
            __init__.py – [Trâm] Khai báo gói cnn
            dataset.py – [Trâm] Nạp tập độc lập
            evaluator.py – [Trâm] Đo CNN
            model.py – [Trâm] Định nghĩa CNN
            train.py – [Trâm] Huấn luyện cục bộ
        common/
            __init__.py – [Lũy] Khai báo gói common
            contracts.py – [Lũy] Kiểm tra bản ghi
            utils.py – [Lũy] Kiểm tra đường dẫn nội bộ
        evaluation/
            __init__.py – [Quân] Khai báo gói evaluation
            charts.py – [Quân] Vẽ biểu đồ
            comparison.py – [Quân] So sánh ba phương pháp
            locked.py – [Lũy] Đối chiếu bộ bàn giao
            ocr_bundle.py – [Lũy] Xác minh bộ OCR
            metrics.py – [Quân] Tính chỉ số
        generator/
            __init__.py – [Lũy] Khai báo gói generator
            captcha_generator.py – [Lũy] Sinh ảnh gốc
            dataset_builder.py – [Lũy] Lập danh mục ảnh
            noise.py – [Lũy] Áp dụng mức nhiễu
        ocr/
            __init__.py – [Trung] Khai báo gói ocr
            evaluator.py – [Trung] Đo OCR
            recognizer.py – [Trung] Thực nghiệm OCR nội bộ
        survey/
            __init__.py – [Quân] Khai báo gói survey
            storage.py – [Quân] Lưu ẩn danh
            survey_manager.py – [Quân] Quản lý lượt giải
        ui/
            __init__.py – [Quân] Khai báo gói ui
            app.py – [Quân] Hiển thị khảo sát
            pages/
                __init__.py – [Quân] Khai báo gói ui/pages
    tests/
        test_cnn.py – [Trâm] Kiểm thử cnn
        test_dataset.py – [Lũy] Kiểm tra dữ liệu và công bố an toàn
        test_generator.py – [Lũy] Kiểm thử generator
        test_integration.py – [Lũy] Kiểm thử integration
        test_metrics.py – [Quân] Kiểm thử metrics
        test_ocr_bundle.py – [Lũy] Hồi quy reader OCR
        test_ocr.py – [Trung] Kiểm thử ocr
        test_survey.py – [Quân] Kiểm thử survey
```

<a id="team"></a>

## Phân công thành viên

| Thành viên | Vai trò và bàn giao | Dự kiến |
|---|---|---:|
| [Lũy](docs/tasks/Luy.md) | Nhóm trưởng, kiến trúc, sinh ảnh, dữ liệu, review, tích hợp và đóng gói | 25% |
| [Trung](docs/tasks/Trung.md) | OCR, kiểm tra minh chứng, đối chiếu thống kê, tài liệu tham khảo | 25% |
| [Trâm](docs/tasks/Tram.md) | CNN, phương án CPU, đánh giá, biểu đồ và slide CNN | 25% |
| [Quân](docs/tasks/Quan.md) | Streamlit, khảo sát, thống kê, tổng hợp slide và demo | 25% |

Mỗi thành viên viết phần báo cáo và slide của mình, cùng hỗ trợ khảo sát, kiểm thử và demo. Tỷ lệ thực tế được xác nhận cuối kỳ theo đóng góp có minh chứng.

<a id="setup"></a>

## Hướng dẫn cài đặt

**Bản tích hợp** nằm trên `develop`. Nhánh mặc định `main` ở `cee2f3f` khi kiểm tra và dự kiến nhận bản phát hành cuối sau nghiệm thu. Clone mặc định có thể lấy mã cũ. Để tái lập đúng phiên bản đã kiểm tra, dùng một thư mục cha mới trong PowerShell với Git và [Python 3.11 x64](https://www.python.org/downloads/windows/) có Python Launcher. Dừng nếu một lệnh lỗi. Lưu hướng dẫn này trước khi chuyển về commit cũ vì README tại mốc đó chưa có các bước dưới đây.

```powershell
git clone --branch develop https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban.git
Set-Location DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban
git switch --detach ad55033c266ddc67b7915a71efb68cf98a75abfe
git rev-parse HEAD
```

HEAD phải khớp đủ 40 ký tự trong lệnh trên. Đây là bản chỉ dùng để tái lập. Muốn xem đầu nhánh develop hiện tại, bỏ bước switch trong bản clone mới và ghi lại SHA thực tế. Với gói giải nén đã xác minh, bỏ khối Git. Luôn chạy tại thư mục chứa main.py. Không chuyển nhánh trong thư mục đang có công việc chưa lưu.

### Python 3.11 trên Windows

```powershell
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -X utf8 -m pip --version
```

Chỉ tạo môi trường khi chưa có .venv. Trong VS Code, cài tiện ích Python, nhấn Ctrl+Shift+P → Python: Select Interpreter → Enter interpreter path, chọn `.venv\Scripts\python.exe` của bản dự án này. Các lệnh bên dưới gọi trực tiếp interpreter, không cần kích hoạt hay đổi Execution Policy.

### Cài phụ thuộc Python

Bộ phiên bản dành cho Windows x64 và Python 3.11. Bước cài torch chỉ lấy wheel CPU, bước tiếp theo cài đủ các phụ thuộc đã khóa, bao gồm cả phụ thuộc gián tiếp của torch. Dùng [kho CPU chính thức của PyTorch](https://pytorch.org/get-started/previous-versions/) cho torch. Các gói trực tiếp còn lại dùng PyPI. Chạy từng lệnh và dừng nếu có lỗi.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pip --isolated install --index-url https://pypi.org/simple pip==26.3.1
.\.venv\Scripts\python.exe -X utf8 -m pip --isolated install --index-url https://download.pytorch.org/whl/cpu --no-deps torch==2.12.1+cpu
.\.venv\Scripts\python.exe -X utf8 -m pip --isolated install --index-url https://pypi.org/simple -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 -m pip check
```

### Engine OCR trên Windows

pytesseract là thư viện Python. Engine Tesseract cần được cài riêng một lần trên mỗi máy. [Tài liệu Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html) dẫn đến [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki), từ đó đến [danh sách bộ cài Windows](https://github.com/stweil/tesseract/wiki).

1. Tải [bộ cài Windows x64 5.5.6.20261219](https://github.com/tesseract-ocr/tesseract/releases/download/5.5.6/tesseract-ocr-w64-setup-5.5.6.20261219.exe) từ GitHub Releases chính thức. Tại thư mục tải về, dùng PowerShell kiểm tra tệp.

```powershell
$f = Get-Item .\tesseract-ocr-w64-setup-5.5.6.20261219.exe
$f.VersionInfo.ProductVersion
(Get-FileHash $f.FullName -Algorithm SHA256).Hash
```

2. Phiên bản phải là 5.5.6.20261219 và SHA-256 phải khớp `094084a2c183be3b2d834ae5e15a942ebb85695ea164b1364e50d650c931d7e8`. Bản này không có chữ ký Authenticode. Nếu nguồn, phiên bản hoặc mã băm khác, dừng và báo nhóm trưởng.
3. Nếu đã có engine, kiểm tra trước khi cài lại. Trên máy mới, chọn cài cho người dùng hiện tại (Current User), thư mục riêng mới `%LOCALAPPDATA%\Programs\Tesseract-OCR`, giữ dữ liệu tiếng Anh. Nếu trình cài yêu cầu nâng quyền, dừng và báo nhóm trưởng. Không sửa PATH hệ thống hoặc tắt bảo vệ Windows.
4. Quay về thư mục dự án. Chạy hai dòng đầu mỗi lần mở terminal PowerShell mới. Nếu cài tại vị trí khác, đặt $ocr thành thư mục thực tế chứa tesseract.exe. Biến này chỉ có hiệu lực trong phiên hiện tại.

```powershell
$ocr = Join-Path $env:LOCALAPPDATA 'Programs\Tesseract-OCR'
$env:Path = "$ocr;$env:Path"
where.exe tesseract
tesseract --version
tesseract --list-langs
.\.venv\Scripts\python.exe -X utf8 -c "import pytesseract as t; print(t.get_tesseract_version(), t.get_languages()); assert 'eng' in t.get_languages()"
```

Kỳ vọng phiên bản 5.5.6.20261219 và danh sách có eng. Nếu thiếu eng, kiểm tra tệp tessdata\eng.traineddata trong thư mục cài và thành phần English. Nếu không tìm thấy chương trình, kiểm tra lại $ocr và chạy trong cùng terminal. Nếu thiếu gói, kiểm tra đường dẫn pip ở trên và cài lại đúng môi trường. Nếu báo thiếu torch có hậu tố +cpu, chạy bước kho CPU trước. Dùng -X utf8 khi đường dẫn tiếng Việt gây lỗi mã hóa. Khi gặp lỗi chứng chỉ, kiểm tra kết nối và chứng chỉ với quản trị viên, giữ kiểm tra TLS bật.

<a id="run"></a>

## Hướng dẫn chạy

### Chọn cách trình diễn

|Mục đích|Cần chuẩn bị|
|---|---|
|Xem kết quả đã lưu|Mở [bảng và biểu đồ L04B](evidence/tests/approved/L04B/README.md) ngay trong repo. Không cần Python hay dữ liệu riêng.|
|Xem trạng thái và trợ giúp|Python 3.11. main.py là CLI. Giao diện khảo sát dùng lệnh Streamlit riêng.|
|Thử khảo sát cục bộ|Các gói Python và bộ smoke 150 ảnh. Chỉ dùng dữ liệu thử.|
|Tạo lại bảng so sánh|Bộ full 15.000 ảnh đã xác minh và bốn tệp bàn giao đúng SHA. Không huấn luyện hay gọi Tesseract để đọc lại kết quả.|
|Thực thi nhận dạng OCR|Cần engine Tesseract và eng bên cạnh pytesseract. Không cần chạy lại thực nghiệm để demo.|

Chạy sau khi tạo .venv. Biến $py dùng lại trong các phần bên dưới. Đặt lại biến mỗi khi mở PowerShell mới, kể cả terminal chạy suite.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -X utf8 main.py
& $py -X utf8 main.py --help
```

### Dữ liệu ngoài Git

Git không chứa bộ ảnh đầy đủ, checkpoint hoặc khảo sát thô. Nếu được cấp dữ liệu, giữ nguyên cây thư mục theo [hướng dẫn dữ liệu](data/README.md). Mỗi bộ gồm images/, manifest.csv, common.csv và metadata.json. Smoke ở data/captchas/smoke/, full ở data/captchas/. Đường dẫn ảnh tính từ gốc dự án.

Chọn đúng một profile. **Chỉ sinh khi chưa có bộ tương ứng** trong bản làm việc riêng. Nếu đã có dữ liệu, bỏ qua khối sinh và chỉ xác minh. Không chạy đồng thời, ghi đè hoặc tự xóa khóa.

```powershell
# Sinh smoke để thử giao diện
& $py -X utf8 -m src.generator.dataset_builder --profile smoke
```

```powershell
# Sinh full khi cần tái lập bảng so sánh
& $py -X utf8 -m src.generator.dataset_builder --profile full
```

Xác minh riêng bộ đang có. Đối chiếu toàn bộ phiên bản theo data/README.md, smoke bắt đầu bằng smoke-07ef1688 và full PA1-v1 bằng full-bf488be7. Nếu lệch, giữ nguyên bộ lỗi, dừng ghép, kiểm tra phiên bản mã, Pillow, FreeType, phông và cấu hình. Không sửa checksum.

```powershell
& $py -X utf8 -m src.generator.dataset_builder --profile smoke --verify
```

```powershell
& $py -X utf8 -m src.generator.dataset_builder --profile full --verify
```

### Demo Streamlit với smoke

Mở terminal riêng ở gốc bản thử không có thông tin kết nối dịch vụ, biến triển khai hay dữ liệu khảo sát thật. Chọn cổng trống nếu 8501 đang bận.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m streamlit run src/ui/app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
```

Mở http://127.0.0.1:8501, chọn **Chạy thử** và **Khảo sát**. Kiểm tra đồng ý hoặc từ chối, trả lời 15 ảnh rồi xác nhận, sau đó xem **Thống kê**. Có thể rút lui trước xác nhận. Dữ liệu thử ghi dưới data/survey/smoke/. Dừng bằng Ctrl+C. Không mở khảo sát thật để demo. Khi thiếu ảnh, dùng các biểu đồ đã duyệt bên trên.

### So sánh từ hiện vật đã khóa

Chỉ dành cho người có quyền truy cập. Theo bố trí mặc định, đặt DT23_HANDOFF cạnh thư mục dự án, ngoài Git. Giữ nguyên tên và byte của các tệp sau.

```text
DT23_HANDOFF/
  Trung_OCR/results_v3.csv
  Trung_OCR/results_v3.metadata.json
  Tram_CNN/L05_cnn_handoff.zip
  Quan_Survey/Human-FINAL-v2.zip
```

ZIP CNN đã chứa checkpoint cnn_best.pt, cấu hình và kết quả run full_l03_seed42_py311_f5. ZIP Human chứa bản xuất và sổ phiên. Không giải nén vào repo. So SHA-256 theo tên tệp trong [audit](evidence/tests/approved/L04B/audit.json). Nếu thiếu hoặc sai, dừng và xin đúng bộ được cấp. Không dùng dữ liệu thay thế. Sau khi xác minh full, chạy với thư mục đầu ra mới.

```powershell
& $py -X utf8 main.py --handoff ../DT23_HANDOFF --output evidence/comparison/preliminary
```

Nếu đặt nơi khác, thay đối số --handoff bằng thư mục gốc thực tế. Đầu ra gồm full_test.csv và common.csv, hai PNG cùng tên và report.json. Chỉ công bố bản tổng hợp đã rà soát. Không đưa report.json nội bộ, tệp bàn giao, thông tin mời hay đáp án lên Git.

<a id="tests"></a>

## Hướng dẫn kiểm thử

Sau khi cài các gói, các lệnh sau dùng được trên clone chưa có ảnh và tệp bàn giao. Kiểm tra môi trường báo INCOMPLETE nếu thiếu Tesseract trên PATH.

```powershell
& $py -X utf8 scripts/check_environment.py
& $py -X utf8 scripts/check_submission.py --mode scaffold
& $py -X utf8 -m pytest --collect-only -q
& $py -X utf8 -m pytest tests/test_ocr_bundle.py tests/test_metrics.py -q
```

**Chạy suite có dữ liệu** trong terminal riêng sau khi chuẩn bị cả hai profile, Tesseract và bộ bàn giao trên. TC06 đọc bản sao nguyên byte của results_v3.csv và results_v3.metadata.json lần lượt tại evidence/ocr/results.csv và evidence/ocr/results.metadata.json. Nếu tệp đích đã có, kiểm SHA trước và dừng khi khác. Không ghi đè. Hai biến môi trường dưới đây chỉ dùng trong phiên kiểm thử. DT23_FULL_TEST=1 bật roundtrip tạm thời, cần thêm thời gian và dung lượng.

```powershell
$py = '.\.venv\Scripts\python.exe'
$env:DT23_HANDOFF = (Resolve-Path ../DT23_HANDOFF).Path
$env:DT23_FULL_TEST = '1'
& $py -X utf8 -m pytest -q -rs --tb=short -p no:cacheprovider
```

Theo [kế hoạch kiểm thử](docs/TEST_PLAN.md), TC16 chính thức cần DT23_COORDINATOR_RECORD trỏ tới hồ sơ đối soát riêng đã kiểm chứng theo [giao thức](docs/SURVEY_PROTOCOL.md). Khi chưa có, giữ SKIPPED, không tạo ánh xạ từ UUID. [Log L04B](evidence/tests/approved/L04B/full.txt) ghi 241 đạt, 0 lỗi, 2 bỏ qua (symlink Windows và TC16). Kết quả phụ thuộc nền tảng và hiện vật.

```powershell
& $py -X utf8 scripts/check_submission.py --mode final
```

Mã thoát 0 chỉ xác nhận đã kiểm kê. Kiểm riêng sản phẩm và đường dẫn trong [checklist](docs/SUBMISSION_CHECKLIST.md). Thư mục preliminary không tự đáp ứng các đường dẫn cố định của bộ nộp.

## Hướng dẫn làm việc với GitHub

Dùng tài khoản cá nhân, tạo nhánh tính năng từ develop sau khi đồng bộ. Mở Pull Request vào develop kèm mã nhiệm vụ, tác giả, thay đổi và kết quả kiểm tra. Lũy review các PR của thành viên. Một thành viên phù hợp review PR của Lũy. Chỉ tích hợp vào main sau kiểm thử và nghiệm thu.

Khi gặp lỗi, gửi nhóm trưởng lệnh, phiên bản, tệp liên quan và các bước tái hiện đã loại thông tin riêng. Chủ module đọc, hiểu và kiểm tra lại trước khi xác nhận. Xem [quy trình Git](docs/GIT_WORKFLOW.md) và [chính sách dữ liệu](data/README.md).

## Kế hoạch phát triển

| Tuần | Mốc dự kiến |
|---|---|
| 1 | Chốt hợp đồng ngày 03, bàn giao bộ thử nhỏ ngày 06 |
| 2 | Khóa dữ liệu ngày 09, tích hợp API và hoàn tất các lượt đo ngày 13 |
| 3 | Tổng hợp ngày 16, kiểm thử ngày 17, demo ngày 18, đóng gói ngày 19, dự phòng ngày 20–21 |

Lịch tính theo ngày tương đối. Xem [kế hoạch ba tuần](docs/PROJECT_PLAN.md) và [bảng theo dõi](docs/management/TASK_TRACKER.md).

## Trạng thái dự án

Bản tích hợp đã có Generator, OCR, CNN, khảo sát và thống kê. [Kết quả sơ bộ](evidence/tests/approved/L04B/README.md) trên Common gồm Human 159/165, OCR 1/15 và CNN 15/15. Full Test gồm OCR 286/1.500 và CNN 1.494/1.500. Không nhân số dự đoán máy theo số phiên.

Có 11 phiên, 165 lượt hợp lệ. Điều phối viên xác nhận 11 người khác nhau. Đối soát độc lập còn chờ, TC16 chưa đạt nghiệm thu chính thức. Xem [minh chứng train](evidence/generator/approved/L03/L03-train.png) và [mẫu smoke](evidence/generator/approved/L02-smoke.png).

### Hồ sơ học phần và demo

Theo “Danh mục 30 đề tài báo cáo cuối kỳ – An toàn Thông tin (31221010)”, ĐT23 trang 9–10 và quy định trang 12–15, nhóm nộp NhomXX_DT23.zip với số nhóm thật. Cần mã nguồn, cấu hình, kiểm thử, dữ liệu mẫu, minh chứng, hướng dẫn và các sản phẩm sau.

- BaoCao.pdf 10–20 trang không tính phụ lục, Slide.pdf hoặc Slide.pptx. Ghi nguồn theo IEEE hoặc APA, khai báo AI và đóng góp có xác nhận.
- Nộp video_demo.mp4 tối đa 5 phút. Nếu tệp quá lớn, ghi đường dẫn có quyền xem trong README.txt. Khi thuyết trình, demo trực tiếp chức năng chính và một kịch bản tấn công–phòng thủ trong lab. Chỉ dùng video thay demo khi môi trường gặp lỗi.
- Kèm mã sinh ảnh, OCR, CNN, bảng tỷ lệ theo mức, thời gian so sánh người và máy cùng dữ liệu khảo sát đã đồng ý và ẩn danh. Đề yêu cầu ít nhất 10 người. Bảng đối soát riêng của nhóm không thuộc bản công khai.

Dữ liệu mẫu và tệp được phép giao cho giảng viên cần chuẩn bị riêng. Không đưa định danh cá nhân, sổ phiên, khóa, mật khẩu hay dữ liệu thô lên GitHub. Bản clone không phải gói nộp hoàn chỉnh.

<a id="docs"></a>

## Tài liệu tham khảo và tài liệu liên quan

- [Kiến trúc](docs/ARCHITECTURE.md) · [Hợp đồng dữ liệu](docs/DATA_CONTRACT.md) · [Kế hoạch tích hợp](docs/management/INTEGRATION_PLAN.md)
- [Phân công chi tiết](docs/ASSIGNMENT.md) · [Checklist nộp bài](docs/SUBMISSION_CHECKLIST.md) · [Hướng dẫn cho giảng viên](README.txt)
- [Danh mục tài liệu tham khảo](docs/report/09_references.md) sẽ ghi các nguồn nhóm thực sự sử dụng theo chuẩn IEEE.
