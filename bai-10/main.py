"""Chương trình menu dòng lệnh báo cáo bán chạy FPT Shop. Chạy: python main.py"""
from ban_chay import make_sales, sales_report, add_sale, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== FPT SHOP - MẪU MÁY BÁN CHẠY =====")
    print("1. Xem báo cáo bán chạy")
    print("2. Thêm dòng bán")
    print("3. Đo bản cũ và bản mới")
    print("4. Thoát")


def main():
    """Vòng lặp menu dùng sales_report (bản mới)."""
    sales = make_sales()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nTạm biệt!")
            break

        if choice == "1":
            if not sales:
                print("Chưa có dòng bán")
            else:
                for line in sales_report(sales):
                    print(line)
        elif choice == "2":
            model = input("Mã mẫu máy: ")
            qty = input("Số lượng: ")
            line_count = add_sale(sales, model, qty)
            print(f"Đã thêm dòng {line_count}")
        elif choice == "3":
            print("n | bản cũ (ms) | bản mới (ms)")
            for n_val, old_ms, new_ms in benchmark():
                print(f"{n_val} | {old_ms:.2f} | {new_ms:.2f}")
        elif choice == "4":
            print("Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")


if __name__ == "__main__":
    main()
