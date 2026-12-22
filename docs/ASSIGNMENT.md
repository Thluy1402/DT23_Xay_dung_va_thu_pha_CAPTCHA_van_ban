# Phân công

|Thành viên|Vai trò|Nhánh|Dự kiến|Hướng dẫn|
|---|---|---|---|---|
|Lũy|Nhóm trưởng, kiến trúc, generator và tích hợp|feature/luy-generator|25%|[Sổ tay Lũy](tasks/Luy.md)|
|Trung|OCR Developer|feature/trung-ocr|25%|[Sổ tay Trung](tasks/Trung.md)|
|Trâm|AI Developer|feature/tram-cnn|25%|[Sổ tay Trâm](tasks/Tram.md)|
|Quân|UI Developer & Research Analyst|feature/quan-survey-evaluation|25%|[Sổ tay Quân](tasks/Quan.md)|

Mỗi người dự kiến 25%. Xác nhận tỷ lệ thật cuối kỳ. Chủ tệp là người được giao, tác giả thực tế ghi riêng.

Xem trạng thái và hạn chính thức trong [TASK_TRACKER](management/TASK_TRACKER.md).

|Mã|Phụ trách|Hạn|Phụ thuộc|Đầu vào|Các bước|Tệp chính|Đầu ra|Nghiệm thu|
|---|---|---|---|---|---|---|---|---|
|INIT01|Lũy|Ngày 01|-|Yêu cầu ĐT23|Dựng khung, đối chiếu cây và chạy main|README.md, docs/, scripts/|Khung và hướng dẫn|Lũy nghiệm thu sau kiểm tra cú pháp và phân công|
|L01|Lũy|Ngày 03|INIT01|Yêu cầu ba mức|Duyệt schema, khóa, seed, tài nguyên và quy mô cùng nhóm|config/captcha.json, src/common/, docs/DATA_CONTRACT.md|Hợp đồng v1|Bốn người xác nhận header, khóa, hai phạm vi và ms trong PR|
|L02|Lũy|Ngày 06|L01|Cấu hình đã duyệt|Sinh ba mức và bàn giao bộ smoke riêng ngày 06|src/generator/, tests/test_generator.py, data/captchas/|Generator và smoke|TC01–04 đạt, 50 nguồn × 3, ba bên đọc được|
|L03|Lũy|Ngày 09|L02|Ảnh lab|Khóa manifest, common.csv, phiên bản và checksum trước đo|src/generator/dataset_builder.py, data/captchas/|Ảnh, manifest và 15 ID|TC05 đạt, không giao nguồn, đủ 5 ID test mỗi mức|
|L04|Lũy|Ngày 13|L03,T02,A02,Q02|API đã review|Nối API đã duyệt bằng smoke, kiểm đường dẫn và import|main.py, requirements.txt, tests/test_integration.py|Bản develop thử|Đọc đúng schema, không chạy khi import. Đo đầy đủ tại L05|
|L05|Lũy|Ngày 17|L04,T03,A04,Q04|Ba bảng đo|Chạy TC16, so log và trả lỗi cho chủ module|tests/test_integration.py, evidence/tests/|Biên bản tích hợp|Có kết quả thật TC01–16 và xử lý lỗi chặn|
|L06|Lũy|Ngày 19|L05,T04,A05,Q05|Bản đã duyệt|Ghép chương đã duyệt, kiểm Git, giải nén và chạy lại|docs/report/ (tổng hợp), README.txt, scripts/check_submission.py|NhomXX_DT23.zip|Đủ checklist, XX đúng số nhóm|
|T01|Trung|Ngày 04|INIT01|Máy Windows|Cài riêng Tesseract, kiểm PATH và ghi phiên bản cùng giới hạn OCR|docs/report/02_theory_threat_model.md, config/ocr.json|Ghi chú môi trường|tesseract --version chạy được trong terminal IDE|
|T02|Trung|Ngày 08|T01,L01,L02|API ảnh và smoke|Định nghĩa đầu vào nội bộ, xử lý thiếu ảnh và ảnh hỏng|src/ocr/recognizer.py, tests/test_ocr.py|Hàm recognize|TC07–08 đạt, không ghi kết quả khi lỗi|
|T03|Trung|Ngày 12|T02,L03|Manifest test|Đo từng ảnh theo hợp đồng, kiểm tra số dòng từng mức|src/ocr/evaluator.py, evidence/ocr/results.csv|CSV OCR|TC06 đạt, mỗi ID có kết quả hoặc log lỗi|
|T04|Trung|Ngày 16|T03|Log OCR|Kiểm minh chứng, đối chiếu công thức với Quân, gửi nguồn IEEE, slide và demo OCR|docs/report/04_ocr.md, evidence/ocr/|Chương OCR, slide và biên bản đối chiếu|TC06–08 đạt, CSV truy được, gửi kiểm tra chéo cho Q04|
|A01|Trâm|Ngày 05|INIT01,L01|Alphabet và kích thước|Vẽ tensor, lên phương án CPU và dự phòng RAM cùng Lũy|config/cnn.json, docs/report/05_cnn.md|Thiết kế CNN|Đầu ra có đủ vị trí và lớp ký tự|
|A02|Trâm|Ngày 08|A01,L02|Thiết kế và smoke|Tách bộ đọc theo split, kiểm shape lô và đầu ra mô hình|src/cnn/dataset.py, src/cnn/model.py, tests/test_cnn.py|Loader và model|TC09–10 đạt|
|A03|Trâm|Ngày 12|A02,L03|Train và validation|Kiểm tra giao tập trước khi học, lưu seed, log và trọng số đã chọn|src/cnn/train.py, models/, evidence/cnn/|Checkpoint nội bộ|TC11 đạt, chọn theo validation, chưa dùng test để chỉnh|
|A04|Trâm|Ngày 13|A03|Checkpoint cố định|Đọc lại trọng số, đo test ba mức và xuất bảng|src/cnn/evaluator.py, evidence/cnn/results.csv|CSV CNN|ID khớp test, ghi rõ lỗi thiếu và ms|
|A05|Trâm|Ngày 16|A04|Log và CSV|Đối chiếu log, gửi biểu đồ, minh chứng, chương và slide CNN|docs/report/05_cnn.md, evidence/cnn/|Báo cáo, slide và biểu đồ CNN|Đối chiếu được cấu hình, biểu đồ và TC09–11|
|Q01|Quân|Ngày 05|INIT01,L01|Quy tắc ẩn danh|Vẽ màn hình đồng ý, giải ảnh, dừng và kết thúc|docs/SURVEY_PROTOCOL.md, config/survey.json|Kịch bản khảo sát|Đủ 5 ảnh mỗi mức, từ chối không ghi|
|Q02|Quân|Ngày 08|Q01,L02|Kịch bản và smoke|Tạo phiên, đo lúc hiển thị, chặn gửi lặp và lọc trường lưu|src/ui/, src/survey/, tests/test_survey.py|Ứng dụng cục bộ|TC12–14 đạt trước khi mời người|
|Q03|Quân|Ngày 13|Q02,L03|Ảnh test|Xin đồng ý, tổ chức từng phiên và kiểm đếm lượt hợp lệ|data/survey/results.csv|CSV ẩn danh|Ít nhất 10 người và 150 lượt, đủ mỗi mức|
|Q04|Quân|Ngày 16|Q03,T03,A04|Ba CSV|Tách Full và Common, đối chiếu công thức với Trung, vẽ biểu đồ|src/evaluation/, tests/test_metrics.py, evidence/comparison/|Hai CSV tổng hợp và biểu đồ|TC15 đạt, đủ 6 nhóm full và 9 nhóm chung, báo lượt thiếu|
|Q05|Quân|Ngày 18|Q04,L05,A05,T04|Kết quả và slide từng người|Ghép slide của nhóm, hoàn thiện kết luận và tập demo chung|docs/report/06_testing_results.md, docs/report/07_evaluation.md, docs/presentation/, docs/DEMO_SCRIPT.md|Slide và video|Số liệu có nguồn, video tối đa 5 phút|

### Lũy

- [ ] INIT01 · Dựng khung, đối chiếu cây và chạy main → Khung và hướng dẫn
- [ ] L01 · Duyệt schema, khóa, seed, tài nguyên và quy mô cùng nhóm → Hợp đồng v1
- [ ] L02 · Sinh ba mức và bàn giao bộ smoke riêng ngày 06 → Generator và smoke
- [ ] L03 · Khóa manifest, common.csv, phiên bản và checksum trước đo → Ảnh, manifest và 15 ID
- [ ] L04 · Nối API đã duyệt bằng smoke, kiểm đường dẫn và import → Bản develop thử
- [ ] L05 · Chạy TC16, so log và trả lỗi cho chủ module → Biên bản tích hợp
- [ ] L06 · Ghép chương đã duyệt, kiểm Git, giải nén và chạy lại → NhomXX_DT23.zip

### Trung

- [ ] T01 · Cài riêng Tesseract, kiểm PATH và ghi phiên bản cùng giới hạn OCR → Ghi chú môi trường
- [ ] T02 · Định nghĩa đầu vào nội bộ, xử lý thiếu ảnh và ảnh hỏng → Hàm recognize
- [ ] T03 · Đo từng ảnh theo hợp đồng, kiểm tra số dòng từng mức → CSV OCR
- [ ] T04 · Kiểm minh chứng, đối chiếu công thức với Quân, gửi nguồn IEEE, slide và demo OCR → Chương OCR, slide và biên bản đối chiếu

### Trâm

- [ ] A01 · Vẽ tensor, lên phương án CPU và dự phòng RAM cùng Lũy → Thiết kế CNN
- [ ] A02 · Tách bộ đọc theo split, kiểm shape lô và đầu ra mô hình → Loader và model
- [ ] A03 · Kiểm tra giao tập trước khi học, lưu seed, log và trọng số đã chọn → Checkpoint nội bộ
- [ ] A04 · Đọc lại trọng số, đo test ba mức và xuất bảng → CSV CNN
- [ ] A05 · Đối chiếu log, gửi biểu đồ, minh chứng, chương và slide CNN → Báo cáo, slide và biểu đồ CNN

### Quân

- [ ] Q01 · Vẽ màn hình đồng ý, giải ảnh, dừng và kết thúc → Kịch bản khảo sát
- [ ] Q02 · Tạo phiên, đo lúc hiển thị, chặn gửi lặp và lọc trường lưu → Ứng dụng cục bộ
- [ ] Q03 · Xin đồng ý, tổ chức từng phiên và kiểm đếm lượt hợp lệ → CSV ẩn danh
- [ ] Q04 · Tách Full và Common, đối chiếu công thức với Trung, vẽ biểu đồ → Hai CSV tổng hợp và biểu đồ
- [ ] Q05 · Ghép slide của nhóm, hoàn thiện kết luận và tập demo chung → Slide và video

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
    main.py – [Lũy] Hiển thị trạng thái INIT01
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
