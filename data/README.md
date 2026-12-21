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
