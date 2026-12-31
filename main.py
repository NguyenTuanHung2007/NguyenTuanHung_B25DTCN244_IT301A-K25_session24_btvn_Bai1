"""Chương trình menu dòng lệnh theo dõi điện tiêu thụ EVN. Chạy: python main.py"""
from dien_nang import make_usage, check_int, build_prefix, usage_between, compare_previous, peak_period, periods_over


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== EVN - ĐIỆN TIÊU THỤ THEO NGÀY =====")
    print("1. Xem chỉ số từng ngày")
    print("2. Tổng điện trong khoảng ngày")
    print("3. So với kỳ liền trước")
    print("4. Kỳ dùng nhiều điện nhất")
    print("5. Các kỳ vượt ngưỡng")
    print("6. Thoát")


def ask_range(days):
    """Có sẵn. Hỏi ngày đầu, ngày cuối; trả (first, last)."""
    first = check_int(input("Từ ngày: "), 1, days, "Ngày")
    return first, check_int(input("Đến ngày: "), 1, days, "Ngày")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>". Mảng cộng dồn dựng MỘT lần."""
    usage = make_usage()
    days = len(usage)
    prefix = build_prefix(usage)
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
            if choice == "1":
                # Xem chỉ số từng ngày
                for i, x in enumerate(usage, 1):
                    print("Ngày %d: %d kWh" % (i, x))
                print("Có %d ngày, tổng %d kWh" % (days, prefix[days]))
            elif choice == "2":
                # Tổng điện trong khoảng ngày
                first, last = ask_range(days)
                print("Ngày %d đến %d: %d kWh" % (first, last, usage_between(prefix, first, last)))
            elif choice == "3":
                # So với kỳ liền trước
                first, last = ask_range(days)
                total, prev, diff = compare_previous(prefix, first, last)
                if prev is None:
                    print("Ngày %d đến %d: %d kWh, chưa đủ dữ liệu kỳ trước" % (first, last, total))
                else:
                    print("Ngày %d đến %d: %d kWh, kỳ trước %d kWh, chênh %s%d kWh"
                          % (first, last, total, prev, "+" if diff >= 0 else "-", abs(diff)))
            elif choice == "4":
                # Kỳ dùng nhiều điện nhất
                k = check_int(input("Số ngày của kỳ: "), 1, days, "Số ngày")
                start, total = peak_period(prefix, k)
                print("Kỳ %d ngày dùng nhiều nhất: ngày %d đến %d, %d kWh"
                      % (k, start, start + k - 1, total))
            elif choice == "5":
                # Các kỳ vượt ngưỡng
                k = check_int(input("Số ngày của kỳ: "), 1, days, "Số ngày")
                limit = check_int(input("Ngưỡng (kWh): "), 0, 1000000, "Ngưỡng")
                starts = periods_over(prefix, k, limit)
                if starts:
                    print("Có %d kỳ %d ngày vượt %d kWh, bắt đầu từ ngày: %s"
                          % (len(starts), k, limit, ", ".join(str(s) for s in starts)))
                else:
                    print("Không có kỳ %d ngày nào vượt %d kWh" % (k, limit))
            elif choice == "6":
                # Thoát
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print("Lỗi: %s" % error)


if __name__ == "__main__":
    main()
