# Dữ liệu lab và tái hiện

Theo [hợp đồng](../docs/DATA_CONTRACT.md), chỉ dùng ảnh tự sinh cục bộ. Không lấy dữ liệu từ website. Không lưu thông tin nhận dạng. [Quyền riêng tư](../docs/SURVEY_PROTOCOL.md) áp dụng cả cho bản sao.

1. Lũy chốt mã phiên bản, commit generator, lệnh thực tế, Python, Pillow, tệp phông và cấu hình kèm seed, thứ tự nguồn, thuật toán chia và chọn mẫu. Chưa có lệnh sinh thực tế ở INIT03.
2. Lưu manifest.csv và common.csv sau rà soát, kèm SHA-256 của chúng và danh sách đường dẫn ảnh cùng SHA-256 từng ảnh theo thứ tự cố định. Ghi các thông tin này vào biên bản phiên bản. Mọi thay đổi tạo phiên bản mới.
3. Dựng lại trong thư mục sạch bằng đúng phiên bản, tài nguyên và lệnh đã ghi. Đối chiếu mã băm, số lượng từng split/mức và giao nguồn. Dừng nếu lệch. Giữ trọng số và kết quả khảo sát gốc trong kho cục bộ hạn chế quyền theo thời hạn đã thông báo. Không tái tạo khảo sát bằng dữ liệu giả.

Git chỉ nhận mã, cấu hình, script, tài liệu, metadata và manifest đã duyệt, mẫu an toàn trong data/captchas/approved/, thống kê ẩn danh và minh chứng đã kiểm tra trong thư mục approved của từng nhóm evidence. Không đưa dữ liệu thô, dataset lớn, trọng số chưa duyệt, bí mật, tệp cá nhân hoặc bản sao lưu lên GitHub. .gitignore không phát hiện bí mật nhúng trong nội dung. Kiểm tra từng diff trước khi stage và trước khi commit. Hồ sơ nộp chọn riêng theo [checklist](../docs/SUBMISSION_CHECKLIST.md).

## L02 · Dựng lại smoke

Từ gốc bản mã L02 trên Windows, dùng Python 3.11, Pillow 13.0.0 như [hướng dẫn](../README.md#setup). Chạy trong bản làm việc sạch chưa có data/captchas/smoke/. Nếu đã có thư mục, giữ nguyên và dùng bản sao mã riêng không kèm dữ liệu. Nếu ghi lỗi, builder không công bố smoke, giữ nguyên dữ liệu có sẵn. Khi bị ngắt đột ngột có thể còn thư mục .l02-* bên cạnh smoke. Không dùng bộ dở, không tự xóa hay ghi đè. Kiểm tra dung lượng và quyền ghi trước khi dựng lại trong bản sạch.

```powershell
.\.venv\Scripts\python.exe -X utf8 -m src.generator.dataset_builder
.\.venv\Scripts\python.exe -X utf8 -m pytest -q tests/test_generator.py
```

L02 chỉ nhận smoke. Gọi build_dataset với Path("data/captchas/smoke") từ gốc. Dùng ba Random(42) độc lập để chia nguồn, sinh nhãn bằng choices theo ID tăng dần và chọn common theo [hợp đồng](../docs/DATA_CONTRACT.md). Bỏ nhãn trùng. Nền RGB trắng, chữ đen căn giữa, seed nền 42 + 4i được kiểm tra nhưng không thêm biến dạng. Ba biến thể dùng seed nền cộng 1, 2, 3. Đường đen rộng 1 px nối hai cạnh trái và phải với tung độ ngẫu nhiên, điểm đen trong khung. Đếm thao tác kể cả khi chồng nhau.

Dùng Aileron Regular 30 px nhúng trong Pillow, không cần tệp phông hệ thống. Thiếu FreeType hoặc sai phông thì dừng, không thay phông. Đối chiếu font_sha256, cấu hình, phiên bản và băm mã nguồn trong metadata.json. Dùng bản có đủ thay đổi L02, riêng e57fcc9 chưa chứa generator hoạt động. dataset_version lấy từ SHA-256 của bảng băm 150 PNG và hai CSV theo tên tệp. Bản đã kiểm tra là smoke-07ef1688697a5e4fa9529d27fc73491e8ac1eaef38a6f0cd1e6e1f4cd0cd76d2. Dừng bàn giao nếu khác.

Trung kiểm tra đọc ảnh theo image_path từ gốc. Trâm nhóm theo source_id và kiểm 40/5/5 nguồn. Quân nối common.csv với manifest.csv theo sample_id để kiểm 15 ảnh test, 5 mỗi mức. Đọc ID và label dạng chuỗi. Mỗi người báo phiên bản, số dòng, lỗi và checksum cho Lũy. Chỉ kiểm giao tiếp, không dùng smoke để báo cáo chính thức hay mời người. Thư mục smoke và evidence/generator/L02-smoke.png được Git bỏ qua.

### Đối chiếu khi bàn giao

Cài đúng phiên bản theo [README](../README.md#setup). Đối chiếu git rev-parse HEAD với bản Lũy giao. Chạy hai lệnh ở trên và kiểm tra từ gốc bằng PowerShell.

```powershell
$root = 'data/captchas/smoke'
$m = Get-Content "$root/metadata.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$m.dataset_version
Get-FileHash "$root/manifest.csv","$root/common.csv" -Algorithm SHA256
$items = @($m.sha256.PSObject.Properties)
if ($items.Count -ne 152) { throw 'Expected 152 files' }
foreach ($item in $items) {
    if ($item.Name -cnotmatch '^(manifest\.csv|common\.csv|images/S[0-9]{5}_(Low|Medium|High)\.png)$') { throw 'Invalid path' }
    $actual = Get-FileHash -LiteralPath (Join-Path $root $item.Name) -Algorithm SHA256 -ErrorAction Stop
    if ($actual.Hash -ne $item.Value) { throw "Checksum mismatch $($item.Name)" }
}
```

- manifest.csv — `c0b33ba298a5b2910a947f37b49e7c3a05b8e82bff3168bee8399161bd925b98`
- common.csv — `79201b733b592290e36c2c26db78db4359b6995233d89363cfe58096a94b12ae`

Nếu lệch, giữ riêng bản đó, dừng ghép và gửi Lũy SHA Git, tên tệp tương đối, băm kỳ vọng và thực tế, dataset_version, seed, Python, Pillow, FreeType, font_sha256 và config_sha256. Lọc thông tin cá nhân. Kiểm phiên bản và dựng lại trong bản sạch. generator_sha256 theo byte mã nguồn nên có thể đổi sau review hoặc khi đổi kiểu xuống dòng. Đối chiếu mã riêng với đúng revision. Không sửa checksum để hợp thức hóa sai khác.

## L03 · Full theo hợp đồng v1.0.0 · PA1-v1

**Dataset chính thức đã nghiệm thu là full PA1-v1.** Xác minh trên máy Trung, Trâm và Quân vẫn PENDING.

Trước khi sinh, làm đủ mục Hướng dẫn cài đặt và Hướng dẫn chạy trong [README gốc](../README.md) theo ENV01. Dùng Python 3.11 x64, tạo .venv, cài pip đã khóa, wheel torch 2.12.1+cpu từ chỉ mục CPU với --no-deps, sau đó cài requirements.txt từ PyPI và chạy pip check. Cài riêng Tesseract theo tài khoản hiện tại, kiểm phiên bản và eng, chạy scripts/check_environment.py trong cùng phiên PowerShell. Dừng nếu môi trường chưa đạt.

Đối chiếu [checksum](../evidence/generator/approved/L03/checksums.json), [thống kê](../evidence/generator/approved/L03/statistics.json), [giao giữa hai profile](../evidence/generator/approved/L03/overlap.json) và [tái tạo](../evidence/generator/approved/L03/reproduction.json).

Bản tham chiếu dùng CRLF cho các tệp Python trong src/generator. Kiểm bằng `git ls-files --eol src/generator`. Checkout LF có thể làm khác generator_sha256 và metadata dù PNG và CSV giống nhau. Khi lệch, dừng và gửi Lũy kết quả kiểm tra, không sửa checksum hoặc tự đổi cấu hình Git.

Không cần thư mục smoke để sinh full. Giữ bản cũ ở vùng lịch sử riêng. Nếu đã có full trước PA1, dùng workspace sạch khác.

Từ gốc đúng bản mã L03, dùng Python 3.11.0, Pillow 13.0.0, FreeType 2.14.3, Aileron Regular 30 px nhúng và cấu hình gốc. Lưu SHA Git thực tế khi nhận mã và đối chiếu generator_sha256. Bản tạo đầu tiên dùng nền 95bb4ec cùng mã generator L03-FINAL đã nghiệm thu. Không đưa ảnh, manifest, common, metadata hoặc đáp án lên GitHub.

```powershell
$py = '.\.venv\Scripts\python.exe'
& $py -X utf8 -m src.generator.dataset_builder --profile full
& $py -X utf8 -m src.generator.dataset_builder --profile full --verify
Get-FileHash data/captchas/manifest.csv,data/captchas/common.csv,data/captchas/metadata.json -Algorithm SHA256
```

Chạy dòng sinh một lần nếu chưa có sản phẩm full. Nếu đã có, chỉ chạy kiểm tra. Thiếu --profile thì mặc định smoke. Fallback chưa bật. Không chạy đồng thời hai lần cùng profile. Thư mục tạm nằm trong data/captchas/. Khóa .full.lock hoặc .smoke.lock tồn tại nghĩa là đang tạo hoặc đã bị gián đoạn. Chờ tiến trình kết thúc. Nếu khóa còn hoặc có thành phần dở, ngừng dùng, giữ nguyên hiện trạng và báo Lũy. Không tự xóa hay thay thư mục cha. Có thể dùng bản làm việc sạch khác.

Full xuất images/, manifest.csv, common.csv rồi metadata.json ngay dưới data/captchas/. Chỉ dùng khi không còn khóa, lệnh --verify thành công và phiên bản cùng checksum trùng tham chiếu. Đọc CSV UTF-8, giữ ID và label dạng chuỗi. image_path tính từ gốc dự án. Mỗi ảnh được kiểm riêng. Phiên bản là tiền tố full- và SHA-256 của JSON bảng băm 15.002 tệp, khóa sắp tăng theo cách tuần tự hóa của builder.

- Dataset version — `full-bf488be714c2bb22696d85802644af1c1688f2d41bff5dca41fd498efbc5f24a`
- manifest.csv — `a0c41c3365af7d1325e94f4402b986c44d9503b12f5ccb24bdbc35273d393998`
- common.csv — `1909db0a8f2883676a5084c0fd02c029065f85f14bf37a60681666eac35563ae`

|Người nhận|Kiểm tra trước khi sử dụng|
|---|---|
|Trung|Lọc split bằng test, 1.500 dòng, 500 mỗi mức. Khóa tham số OCR trước đo. Chỉ chuyển ảnh cho recognizer.|
|Trâm|Đối chiếu checksum trước khi học. Lọc theo split có sẵn thành 12.000 train, 1.500 validation, 1.500 test. Học trên train và chọn bằng validation. Không trộn smoke hoặc dùng test để điều chỉnh.|
|Quân|Nối common.csv với manifest.csv theo sample_id, đúng 15 ID duy nhất thuộc test và 5 mỗi mức. Giữ cố định danh sách, chỉ thay thứ tự trình bày theo phiên. Giữ nhãn phía máy chủ. Chưa thu thập khảo sát.|

PA1-v1 dành 50 nhãn phân biệt đầu cho smoke. Khi kiểm tra, giao nhãn và giao pixel RGB phải cùng bằng 0. Xác nhận profile và dataset_version trước khi dùng ID. common.csv giữ nguyên hash dù các ảnh đã đổi. Không dùng smoke để học bổ sung, chọn mô hình hoặc tinh chỉnh tham số theo ảnh test. Không chọn lại Common Set theo dự đoán. Khi sai lệch, gửi SHA, phiên bản thư viện, băm kỳ vọng và thực tế qua kênh riêng, không kèm đáp án.

### Kiểm tra và phục hồi

- Bản L03 hiện tại có 15.002 tệp dữ liệu (15.000 PNG và hai CSV) cộng 1 metadata, tổng 15.003 tệp. Không tính smoke hay .gitkeep. SHA-256 metadata gốc là `9b68c39b6700b4b4bfb069895e5179323389e8874f68fe04e3028a21ef5bb2d8`.
- Luôn so dataset_version và checksum với bản tham chiếu được Lũy duyệt riêng. --verify kiểm cấu trúc, pixel dựng lại, trùng lặp, metadata và phiên bản tham chiếu. Không suy ra ảnh khớp nhãn chỉ từ checksum nội bộ.
- Khi có khóa JSON (PID, started_at UTC, profile), dấu .full.recovery hoặc thiếu một thành phần, dừng mọi người đọc và ghi. Xác định tiến trình qua terminal khởi chạy, PID, dòng lệnh và thư mục làm việc. Không suy khóa đã cũ chỉ dựa vào thời gian. Không xóa khóa tự động.
- Nếu không chắc tiến trình đã dừng, giữ nguyên và báo Lũy. Sau khi xác nhận dừng, lập danh mục, sao lưu và băm riêng các thành phần liên quan, kể cả khóa, thư mục tạm và log. Không di chuyển thư mục cha, smoke, fallback hoặc dữ liệu khác.
- Nếu đủ bốn thành phần, đối chiếu trên bản sao cách ly không kèm khóa, đúng cấu trúc và phiên bản mã. Chỉ cho sử dụng lại sau khi --verify, phiên bản và checksum khớp, có phê duyệt xử lý khóa. Nếu thiếu hoặc lệch, cách ly bản dở và chờ duyệt khôi phục từ bản sao tốt hoặc sinh trong workspace mới. Không ghép các lần sinh dở. Không có khóa cũng chưa đủ để kết luận hợp lệ.
