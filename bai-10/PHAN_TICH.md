# Phân tích và thiết kế: báo cáo bán chạy FPT Shop

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem báo cáo bán chạy | Chọn `1` (`str`) | Danh sách mẫu máy theo số lượng giảm dần, cùng số theo mã tăng dần (`<stt>. <MÃ>: <sl> máy`), tiếp theo là các dòng bị bỏ qua (không sửa `sales` gốc) | - Danh sách trống: `Chưa có dòng bán`<br>- Mã máy trống/toàn khoảng trắng: `Bỏ qua dòng <k>: mã máy trống`<br>- Số lượng không nguyên dương (`0`, `-1`, `x`, `2.5`): `Bỏ qua dòng <k>: số lượng '<sl>' không hợp lệ` |
| 2. Thêm dòng bán | Chọn `2` (`str`), `Mã mẫu máy` (`str`), `Số lượng` (`str`) | Thêm trực tiếp cặp `(mã, số_lượng)` vào cuối danh sách và in `Đã thêm dòng <k>` | Không báo lỗi lúc thêm (kể cả `2.5`, `x`, mã trống); báo cáo sẽ tự lọc và in cảnh báo bỏ qua khi xem |
| 3. Đo bản cũ và bản mới | Chọn `3` (`str`) | Bảng so sánh thời gian (ms) giữa `slow_report` và `sales_report` với `n = 500, 1000, 2000` dòng (50 mẫu máy, hạt giống 10) | Không có dữ liệu nhập thêm |
| 4. Thoát & chọn sai menu | Chọn `4` (`str`) hoặc chuỗi khác (`9`, chữ, rỗng) | Chọn `4`: `Tạm biệt!` và kết thúc chương trình | Chọn ngoài `1–4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` (chương trình không dừng/crash) |

## 2. Luồng chương trình

1. Khởi tạo danh sách `sales = make_sales()` gồm 9 dòng hóa đơn mẫu (có cả dòng viết thường `ip15-128` và các dòng lỗi như `x`, mã trống, `0`).
2. Vào vòng lặp menu (`while True`): gọi `show_menu()` và đọc lựa chọn `1–4`.
3. Điều phối từng chức năng:
   - `1`: Nếu `sales` rỗng thì in `Chưa có dòng bán`; ngược lại gọi `sales_report(sales)` và in từng dòng kết quả.
   - `2`: Đọc `Mã mẫu máy` và `Số lượng`, gọi `add_sale(sales, model, qty)` và in `Đã thêm dòng <k>`.
   - `3`: Gọi `benchmark()` và in bảng `n | bản cũ (ms) | bản mới (ms)`.
   - `4`: In `Tạm biệt!` và thoát vòng lặp.
   - Lựa chọn khác: In thông báo không hợp lệ và quay lại menu.

## 3. Vì sao slow_report chậm

Gọi `n` là số dòng bán, `U` là tổng số máy bán ra (tổng các số lượng hợp lệ), `m` là số mẫu máy khác nhau:

1. **Bung từng máy vào danh sách `units`**: `units.extend([m] * int(q))` tạo ra list dài `U` phần tử — tốn thời gian và **bộ nhớ phụ O(U)** (nếu 1 dòng bán 100.000 máy sẽ phình bộ nhớ ngay).
2. **Phần chậm nhất — đếm lại cả list `units`**:
   - Vòng `for m in units` duyệt qua toàn bộ `U` phần tử; với mỗi phần tử lại kiểm tra `all(r[0] != m for r in rows)` tốn **O(m)** → tổng **O(U × m)**.
   - Mỗi lần gặp mẫu mới, `units.count(m)` lại quét toàn bộ `U` phần tử → `m` lần gọi tốn thêm **O(U × m)**.
3. **Sắp xếp bằng Bubble sort không có cờ**: tốn **O(m²)** phép so sánh trên `m` mẫu máy.
4. **Tổng độ phức tạp của `slow_report`**: thời gian **O(n + U × m + m²)**, bộ nhớ phụ **O(U + m + n)**.

## 4. Thiết kế sales_report và vì sao cùng kết quả

- **Cấu trúc dữ liệu**: Dùng `dict` (`totals`) ánh xạ `mã_mẫu_máy -> tổng_số_lượng` và list `skipped` lưu các dòng bị bỏ qua.
- **Thuật toán**:
  1. Duyệt `sales` đúng một lượt (`O(n)`): chuẩn hóa `model.strip().upper()`, `qty.strip()`, kiểm tra mã trống và số nguyên dương; nếu hợp lệ thì cộng dồn `totals[norm_model] = totals.get(norm_model, 0) + int(norm_qty)` (không tạo list `units`).
  2. Chuyển `totals.items()` thành danh sách `m` phần tử và sắp xếp bằng **Merge sort** tự viết (`_merge_sort_rows`) theo tiêu chí số lượng giảm dần, cùng số thì mã tăng dần.
- **Độ phức tạp**: thời gian **O(n + m log m)**, bộ nhớ phụ **O(m + s)** (với `s ≤ n` là số dòng lỗi) — không phụ thuộc vào tổng số lượng `U`.
- **Lý do chọn Merge sort cho `m` mẫu máy**: Đảm bảo độ phức tạp **O(m log m)** ngay cả trong trường hợp xấu nhất (tốt hơn Insertion/Selection sort `O(m²)` khi `m` lớn), dễ kiểm soát tiêu chí sắp xếp kép và không dùng `sort()`/`sorted()`.
- **Vì sao chắc chắn cùng kết quả với `slow_report`**:
  - Dùng đúng cùng quy tắc chuẩn hóa (`.strip().upper()`), cùng thứ tự kiểm tra (mã trống trước, rồi `isdigit()` và `int == 0`), cùng chuỗi định dạng bỏ qua (giữ nguyên chuỗi `qty` gốc và số dòng đếm từ 1).
  - Phép cộng dồn bằng `dict` cho tổng số lượng mỗi mẫu giống hệt `units.count(m)`.
  - Tiêu chí sắp xếp `(số lượng giảm dần, mã tăng dần)` là thứ tự toàn phần duy nhất (vì mỗi mã xuất hiện tối đa 1 lần), nên kết quả đầu ra luôn trùng khớp tuyệt đối và không làm thay đổi `sales` gốc.

## 5. Bảng số đo trên máy của bạn

| n | bản cũ (ms) | bản mới (ms) |
|---:|---:|---:|
| 500 | 6.29 | 0.30 |
| 1000 | 11.80 | 0.39 |
| 2000 | 24.79 | 1.15 |

- Đo bổ sung `sales_report` trên **200.000 dòng / 200 mẫu máy**: **67.69 ms** (dưới ngưỡng 2.000 ms gần 30 lần).
- Phiên bản Python, máy đo: **Python 3.14.6 (64-bit), Windows**.

## 6. Nghiên cứu mở rộng: collections.Counter

- **Tóm tắt `collections.Counter` và `most_common()`**: `Counter` là lớp con của `dict` chuyên dùng để đếm tần suất/cộng dồn số lượng (`counts[key] += qty` không cần kiểm tra khóa tồn tại trước). Phương thức `most_common()` trả về danh sách các cặp `(key, count)` sắp xếp theo `count` giảm dần.
- **Trả lời câu hỏi về thứ tự khi bằng số máy**: **`most_common()` KHÔNG tự cho đúng thứ tự "cùng số thì theo mã tăng dần"**. Từ Python 3.7+, `Counter` giữ thứ tự chèn (insertion order) và `most_common()` sắp xếp ổn định (stable), nên các mẫu có cùng số máy sẽ đứng theo **thứ tự xuất hiện đầu tiên trong dữ liệu**.
  - Minh họa trên `make_sales()` trong [nghien_cuu.py](file:///d:/IT203/Session16/bai-10/nghien_cuu.py):
    - `sales_report`: `['1. IP15-128: 3 máy', '2. OPPO-A3: 3 máy', '3. SS-A55: 3 máy', '4. RN13: 1 máy']`
    - `raw most_common()`: `['1. IP15-128: 3 máy', '2. SS-A55: 3 máy', '3. OPPO-A3: 3 máy', '4. RN13: 1 máy']` (`SS-A55` đứng trước `OPPO-A3` vì xuất hiện ở dòng 2 trước dòng 7).
  - **Cách xử lý**: Sau khi gọi `counts.most_common()`, sắp xếp lại danh sách kết quả theo `(-số_lượng, mã)` (trong `nghien_cuu.py` dùng `_merge_sort_rows`), cho kết quả khớp 100% với `sales_report` và `slow_report` trên dữ liệu mẫu lẫn 100 bộ ngẫu nhiên.
- **Kết quả đo từ `python nghien_cuu.py`**:
  - `n = 2.000` (50 mẫu): `slow_report = 27.22 ms` | `sales_report = 0.69 ms` | `counter_report = 0.79 ms`
  - `n = 200.000` (200 mẫu): `sales_report = 67.69 ms` | `counter_report = 90.52 ms` (`dict` thuần nhanh hơn `Counter` một chút do ít overhead tra cứu phương thức lớp con).

Nguồn đã đọc:
- Python Documentation — `collections.Counter` và `Counter.most_common()`: https://docs.python.org/3/library/collections.html#collections.Counter
