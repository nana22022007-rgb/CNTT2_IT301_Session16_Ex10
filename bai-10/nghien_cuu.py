"""Nghiên cứu mở rộng: báo cáo bán chạy bằng collections.Counter và most_common()."""
from collections import Counter
import random
import timeit

from ban_chay import make_sales, slow_report, sales_report, _merge_sort_rows


def raw_counter_report(sales):
    """Dùng Counter và most_common() trực tiếp (không xử lý lại thứ tự khi bằng số máy)."""
    counts = Counter()
    skipped = []
    for line_num, (model, qty) in enumerate(sales, 1):
        norm_model = model.strip().upper()
        norm_qty = qty.strip()
        if not norm_model:
            skipped.append(f"Bỏ qua dòng {line_num}: mã máy trống")
        elif not norm_qty.isdigit() or int(norm_qty) == 0:
            skipped.append(f"Bỏ qua dòng {line_num}: số lượng '{qty}' không hợp lệ")
        else:
            counts[norm_model] += int(norm_qty)

    report_lines = [
        f"{rank}. {model}: {total_qty} máy"
        for rank, (model, total_qty) in enumerate(counts.most_common(), 1)
    ]
    return report_lines + skipped


def counter_report(sales):
    """Dùng Counter + most_common() và xử lý hòa (cùng số máy thì mã tăng dần) bằng Merge sort."""
    counts = Counter()
    skipped = []
    for line_num, (model, qty) in enumerate(sales, 1):
        norm_model = model.strip().upper()
        norm_qty = qty.strip()
        if not norm_model:
            skipped.append(f"Bỏ qua dòng {line_num}: mã máy trống")
        elif not norm_qty.isdigit() or int(norm_qty) == 0:
            skipped.append(f"Bỏ qua dòng {line_num}: số lượng '{qty}' không hợp lệ")
        else:
            counts[norm_model] += int(norm_qty)

    # most_common() giữ thứ tự xuất hiện đầu tiên khi bằng số lượng, nên cần xếp lại theo (-số_lượng, mã)
    ordered_rows = _merge_sort_rows(counts.most_common())
    report_lines = [
        f"{rank}. {model}: {total_qty} máy"
        for rank, (model, total_qty) in enumerate(ordered_rows, 1)
    ]
    return report_lines + skipped


def main():
    sample = make_sales()
    expected = sales_report(sample)
    raw_out = raw_counter_report(sample)
    fixed_out = counter_report(sample)

    print("=== 1. Kiểm tra thứ tự của most_common() khi cùng số máy ===")
    print("sales_report      :", expected[:4])
    print("raw most_common() :", raw_out[:4])
    print("Khớp trực tiếp?   :", raw_out == expected)
    print("counter_report    :", fixed_out[:4])
    print("Khớp sau xử lý?   :", fixed_out == expected)

    # Kiểm tra ngẫu nhiên trên 100 bộ dữ liệu
    rng = random.Random(2025)
    for _ in range(100):
        data = [
            (rng.choice(["a1", "A1", " b2 ", "C3", "", "d4"]),
             rng.choice(["1", "2", "0", "-1", "x", " 3 "]))
            for _ in range(rng.randint(0, 20))
        ]
        assert counter_report(data) == sales_report(data) == slow_report(data)
    print("Kiểm tra 100 bộ ngẫu nhiên: ĐẠT (khớp hoàn toàn với sales_report và slow_report)")

    print("\n=== 2. Đo thời gian chạy so sánh ===")
    rng_bench = random.Random(10)
    data_2000 = [(f"M{rng_bench.randint(1, 50):02d}", str(rng_bench.randint(1, 10))) for _ in range(2000)]
    old_2k = timeit.timeit(lambda: slow_report(data_2000), number=1) * 1000
    new_2k = timeit.timeit(lambda: sales_report(data_2000), number=1) * 1000
    cnt_2k = timeit.timeit(lambda: counter_report(data_2000), number=1) * 1000
    print(f"n = 2.000 (50 mẫu): slow_report = {old_2k:.2f} ms | sales_report = {new_2k:.2f} ms | counter_report = {cnt_2k:.2f} ms")

    rng_big = random.Random(101)
    data_200k = [(f"M{rng_big.randint(0, 199):03d}", str(rng_big.randint(1, 50))) for _ in range(200000)]
    new_200k = timeit.timeit(lambda: sales_report(data_200k), number=1) * 1000
    cnt_200k = timeit.timeit(lambda: counter_report(data_200k), number=1) * 1000
    print(f"n = 200.000 (200 mẫu): sales_report = {new_200k:.2f} ms | counter_report = {cnt_200k:.2f} ms")


if __name__ == "__main__":
    main()

