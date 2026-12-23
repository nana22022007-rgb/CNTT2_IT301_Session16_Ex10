"""Báo cáo mẫu máy bán chạy của FPT Shop: viết lại hàm cũ chậm, giữ nguyên kết quả."""
import random
import timeit


def make_sales():
    """Có sẵn. Dữ liệu mẫu: các dòng bán (mã mẫu máy, số lượng dạng chữ) theo thứ tự hóa đơn."""
    return [("IP15-128", "2"), ("SS-A55", "1"), ("ip15-128", "1"), ("RN13", "x"), ("SS-A55", "2"),
            ("", "1"), ("OPPO-A3", "3"), ("RN13", "0"), ("RN13", "1")]


def slow_report(sales):
    """Có sẵn. Bản cũ (đúng nhưng chậm): dòng báo cáo theo số máy giảm dần, cùng số theo mã; rồi các dòng bỏ qua."""
    units, skipped = [], []
    for k, (model, qty) in enumerate(sales, 1):
        m, q = model.strip().upper(), qty.strip()
        if not m:
            skipped.append("Bỏ qua dòng %d: mã máy trống" % k)
        elif not q.isdigit() or int(q) == 0:
            skipped.append("Bỏ qua dòng %d: số lượng '%s' không hợp lệ" % (k, qty))
        else:
            units.extend([m] * int(q))  # mỗi máy bán ra là một phần tử
    rows = []
    for m in units:
        if all(r[0] != m for r in rows):
            rows.append([m, units.count(m)])  # đếm lại cả list cho mỗi mẫu máy
    for i in range(len(rows) - 1):  # Bubble sort không có cờ
        for j in range(len(rows) - 1 - i):
            a, b = rows[j], rows[j + 1]
            if (-a[1], a[0]) > (-b[1], b[0]):
                rows[j], rows[j + 1] = b, a
    return ["%d. %s: %d máy" % (k, m, c) for k, (m, c) in enumerate(rows, 1)] + skipped


def _merge_sort_rows(rows):
    """Merge sort danh sách (mã, số_lượng) theo số lượng giảm dần, cùng số theo mã tăng dần."""
    if len(rows) <= 1:
        return list(rows)
    mid = len(rows) // 2
    left = _merge_sort_rows(rows[:mid])
    right = _merge_sort_rows(rows[mid:])

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        left_model, left_qty = left[i]
        right_model, right_qty = right[j]
        if left_qty > right_qty or (left_qty == right_qty and left_model <= right_model):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def sales_report(sales):
    """Bản mới: cùng kết quả với slow_report trên mọi đầu vào, nhanh hơn nhiều."""
    totals = {}
    skipped = []
    for line_num, (model, qty) in enumerate(sales, 1):
        norm_model = model.strip().upper()
        norm_qty = qty.strip()
        if not norm_model:
            skipped.append(f"Bỏ qua dòng {line_num}: mã máy trống")
        elif not norm_qty.isdigit() or int(norm_qty) == 0:
            skipped.append(f"Bỏ qua dòng {line_num}: số lượng '{qty}' không hợp lệ")
        else:
            totals[norm_model] = totals.get(norm_model, 0) + int(norm_qty)

    ordered_rows = _merge_sort_rows(list(totals.items()))
    report_lines = [
        f"{rank}. {model}: {total_qty} máy"
        for rank, (model, total_qty) in enumerate(ordered_rows, 1)
    ]
    return report_lines + skipped


def add_sale(sales, model, qty):
    """Có sẵn. Thêm một dòng bán (chưa kiểm tra, báo cáo sẽ kiểm tra); trả số dòng."""
    sales.append((model, qty))
    return len(sales)


def benchmark(sizes=(500, 1000, 2000)):
    """Mỗi n một dòng (n, ms bản cũ, ms bản mới): n dòng bán ngẫu nhiên của 50 mẫu máy (hạt giống 10)."""
    results = []
    for size in sizes:
        rng = random.Random(10)
        sample_sales = [
            (f"M{rng.randint(1, 50):02d}", str(rng.randint(1, 10)))
            for _ in range(size)
        ]
        old_ms = timeit.timeit(lambda: slow_report(sample_sales), number=1) * 1000
        new_ms = timeit.timeit(lambda: sales_report(sample_sales), number=1) * 1000
        results.append((size, old_ms, new_ms))
    return results
