# ĐT23 · CAPTCHA Security Lab

**An toàn Thông tin · 31221010** · [Repository GitHub](https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban)

> Bộ khung chạy được với Python 3.11. Generator hỗ trợ smoke và full. Nhận dạng, khảo sát và thống kê đang ở giai đoạn thiết kế. Chưa có kết quả thực nghiệm.

[Chạy bộ khung](#run) · [Kiểm thử](#tests) · [Phân công](#team) · [Tài liệu](#docs)

## Giới thiệu đề tài

**Xây dựng và thử phá CAPTCHA văn bản** là đồ án ba tuần về khả năng đọc văn bản trên ảnh có nhiễu. Nhóm dùng ảnh tự sinh trong phòng thí nghiệm cục bộ để so sánh người tham gia với Tesseract OCR và một mô hình CNN đơn giản.

## Bài toán nghiên cứu

**CAPTCHA văn bản còn phân biệt được người với máy không?** Ở mỗi mức nhiễu, nhóm sẽ so sánh tỷ lệ đọc đúng toàn bộ chuỗi và thời gian cần để đưa ra câu trả lời. Mức nhiễu cao hơn có thể ảnh hưởng đến cả người dùng, vì vậy cần đo hai chỉ số cùng nhau.

## Mục tiêu

- Tạo ba mức nhiễu có thể kiểm chứng trên ảnh và tái tạo từ cùng cấu hình.
- Đo hai phương pháp máy trên toàn bộ tập kiểm thử.
- So sánh người và máy trên cùng 15 ảnh, công bố mẫu số, lượt thiếu và lỗi kỹ thuật.

## Phạm vi và nguyên tắc an toàn

Chỉ dùng ảnh do nhóm tự sinh trong lab cục bộ. Không thu ảnh công cộng, kết nối hệ thống xác thực thật, tự động truy cập website, vượt xác thực, né cơ chế chống bot hoặc cung cấp dịch vụ giải bên ngoài.

Người tham gia có quyền từ chối và rút lui theo [giao thức khảo sát](docs/SURVEY_PROTOCOL.md). Không ghi thông tin nhận dạng. Chỉ chia sẻ thống kê tổng hợp và minh chứng đã kiểm tra quyền riêng tư.

## Chức năng dự kiến

| Thành phần | Trách nhiệm | Đầu ra dự kiến |
|---|---|---|
| Generator | Tạo ảnh ở ba mức Low, Medium, High | PNG và danh mục mẫu |
| OCR và CNN | Đánh giá cùng tập kiểm thử đã khóa | Kết quả từng phương pháp theo lần đo |
| Giao diện và khảo sát | Xin đồng thuận, hiển thị ảnh, đo thời gian | Lượt giải ẩn danh lưu cục bộ |
| Thống kê | Kiểm tra dữ liệu, tính chỉ số, so sánh theo mức | Hai bảng tổng hợp và biểu đồ |

### Thông số thiết kế

Ảnh PNG 160 × 64 px, nhãn 5 ký tự thuộc `ABCDEFGHJKLMNPQRSTUVWXYZ23456789` (32 ký tự), seed 42. Đầu vào CNN có dạng N × 1 × 64 × 160. Dùng CPU mặc định, GPU tùy chọn. Nhóm sẽ đánh giá lại quy mô theo tài nguyên thực tế.

| Mức | Đường nhiễu | Điểm nhiễu | Train | Validation | Test |
|---|---:|---:|---:|---:|---:|
| Low | 1 | 20 | 4.000 | 500 | 500 |
| Medium | 3 | 80 | 4.000 | 500 | 500 |
| High | 5 | 160 | 4.000 | 500 | 500 |
| **Tổng dự kiến** | | | **12.000** | **1.500** | **1.500** |

Mục tiêu 15.000 ảnh, chia 80/10/10 theo nguồn trước khi tạo biến thể. Các ảnh cùng nguồn nằm trong cùng một tập. Không dùng tập test để chọn tham số.

## Công nghệ sử dụng

| Công việc | Công nghệ dự kiến |
|---|---|
| Chạy bộ khung và kiểm kê | Python 3.11, thư viện chuẩn, packaging để đọc ràng buộc phiên bản |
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

Thời gian người tính từ lúc ảnh hiển thị đến khi gửi. Thời gian máy gồm tiền xử lý đến dự đoán, loại trừ huấn luyện và khởi tạo một lần. Các lượt của cùng người có liên quan với nhau. Không suy rộng từ mẫu nhỏ.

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
    main.py – [Lũy] Hiển thị trạng thái L04A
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

Cài [Python 3.11 x64](https://www.python.org/downloads/windows/) với Python Launcher và Git. Mở PowerShell ở thư mục cha sau khi nhóm đã chia sẻ mã. Nếu đã có bản dự án, bỏ qua hai dòng đầu và mở terminal tại thư mục chứa main.py.

```powershell
git clone https://github.com/Thluy1402/DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban.git
cd DT23_Xay_dung_va_thu_pha_CAPTCHA_van_ban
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

```powershell
.\.venv\Scripts\python.exe -X utf8 main.py
.\.venv\Scripts\python.exe -X utf8 scripts/check_environment.py
.\.venv\Scripts\python.exe -X utf8 scripts/check_submission.py --mode scaffold
```

Lệnh đầu in trạng thái, không cần ảnh. Script môi trường kiểm cả chương trình Tesseract trên PATH, thiếu engine sẽ báo INCOMPLETE dù các gói Python đã đúng. Chế độ scaffold kiểm cấu trúc bản chia sẻ, không quét môi trường ảo.

<a id="tests"></a>

## Hướng dẫn kiểm thử

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pytest --collect-only -q
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
```

[Kế hoạch kiểm thử](docs/TEST_PLAN.md) gồm TC01–TC16. Kết quả ENV01 là 16 ca được thu thập và 16 ca bị bỏ qua do chưa triển khai. Dùng `.\.venv\Scripts\python.exe -X utf8 scripts/check_submission.py --mode final` để rà hồ sơ cuối kỳ. Mã thoát 0 chỉ xác nhận lệnh đã chạy.

## Hướng dẫn làm việc với GitHub

Dùng tài khoản cá nhân, tạo nhánh tính năng từ develop khi nhánh này sẵn sàng. Mở Pull Request vào develop kèm mã nhiệm vụ, tác giả, thay đổi và kết quả kiểm tra. Lũy review các PR của thành viên. Một thành viên phù hợp review PR của Lũy. Chỉ tích hợp vào main sau kiểm thử và nghiệm thu.

Khi gặp lỗi, gửi nhóm trưởng lệnh, phiên bản, tệp liên quan và các bước tái hiện đã loại thông tin riêng. Chủ module đọc, hiểu và kiểm tra lại trước khi xác nhận. Xem [quy trình Git](docs/GIT_WORKFLOW.md) và [chính sách dữ liệu](data/README.md).

## Kế hoạch phát triển

| Tuần | Mốc dự kiến |
|---|---|
| 1 | Chốt hợp đồng ngày 03, bàn giao bộ thử nhỏ ngày 06 |
| 2 | Khóa dữ liệu ngày 09, tích hợp API và hoàn tất các lượt đo ngày 13 |
| 3 | Tổng hợp ngày 16, kiểm thử ngày 17, demo ngày 18, đóng gói ngày 19, dự phòng ngày 20–21 |

Lịch tính theo ngày tương đối. Xem [kế hoạch ba tuần](docs/PROJECT_PLAN.md) và [bảng theo dõi](docs/management/TASK_TRACKER.md).

## Trạng thái dự án

L03 đã sinh và kiểm tra [bộ full 15.000 ảnh](data/README.md) cục bộ. Dùng `python -m src.generator.dataset_builder --profile full --verify` để kiểm tra bộ đã có. L02 đã sinh [150 ảnh smoke](data/README.md) cục bộ. Chạy generator bằng `python -m src.generator.dataset_builder` trong bản sạch. main.py hiển thị trạng thái L04A và lệnh kiểm tra. Full PA1-v1 loại 50 nhãn smoke và đã được Lũy nghiệm thu. [Minh chứng train](evidence/generator/approved/L03/L03-train.png) · [Kiểm thử L03-FINAL](evidence/tests/approved/L03-FINAL-pytest.txt). Chưa dùng để đánh giá chính thức. [Ảnh đối chiếu](evidence/generator/approved/L02-smoke.png) · [Nhật ký pytest](evidence/tests/approved/L02-review.txt). L04A đã kiểm khóa bảng máy bằng dữ liệu tổng hợp, TC05 PASS. main.py hiển thị Common đã triển khai, Integration chưa triển khai. Chưa huấn luyện hay thu thập khảo sát. Đã kiểm tra các phụ thuộc Python trên Windows x64. Đã kiểm tra kết nối Tesseract và ngôn ngữ eng trên Windows x64.

<a id="docs"></a>

## Tài liệu tham khảo và tài liệu liên quan

- [Kiến trúc](docs/ARCHITECTURE.md) · [Hợp đồng dữ liệu](docs/DATA_CONTRACT.md) · [Kế hoạch tích hợp](docs/management/INTEGRATION_PLAN.md)
- [Phân công chi tiết](docs/ASSIGNMENT.md) · [Checklist nộp bài](docs/SUBMISSION_CHECKLIST.md) · [Hướng dẫn cho giảng viên](README.txt)
- [Danh mục tài liệu tham khảo](docs/report/09_references.md) sẽ ghi các nguồn nhóm thực sự sử dụng theo chuẩn IEEE.
