"""Chương trình menu dòng lệnh sổ quỹ Circle K. Chạy: python main.py"""
from so_quy import (
    add_tx,
    balance,
    benchmark,
    make_book,
    money,
    running_balances,
    top_expenses,
    totals,
)

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== CIRCLE K LÊ LỢI - SỔ QUỸ TRONG CA =====")
    print("1. Xem sổ quỹ")
    print("2. Ghi giao dịch")
    print("3. Báo cáo")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def format_tx(tx):
    """Một dòng giao dịch: "GD001 | THU | 450.000đ"."""
    return f"{tx[0]} | {tx[1]} | {money(tx[2])}"


def view_menu(book):
    """Chức năng 1, menu phụ: 1 toàn bộ kèm số dư sau mỗi giao dịch; 2 k giao dịch gần nhất (mới nhất trước)."""
    print("1. Toàn bộ kèm số dư  2. k giao dịch gần nhất")
    choice = input("Chọn cách xem: ").strip()
    if choice == "1":
        balances = running_balances(book)
        for transaction, current_balance in zip(book, balances):
            print(f"{format_tx(transaction)} | số dư {money(current_balance)}")
    elif choice == "2":
        count_text = input("Số giao dịch: ")
        count = _positive_integer(count_text)
        if count is None:
            print("Lỗi: Số giao dịch phải là số nguyên dương")
            return
        for transaction in reversed(book[-count:]):
            print(format_tx(transaction))
    else:
        print("Lựa chọn không hợp lệ.")


def add_menu(book):
    """Chức năng 2: hỏi loại và số tiền; in mã mới và số dư hoặc "Lỗi: <thông báo>"."""
    kind_text = input("Loại (THU/CHI): ")
    amount_text = input("Số tiền (đồng): ")
    try:
        transaction = add_tx(book, kind_text, amount_text)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã ghi {transaction[0]}. Số dư: {money(balance(book))}")


def report_menu(book):
    """Chức năng 3, menu phụ: 1 tổng thu, tổng chi, số dư; 2 top 3 khoản chi lớn nhất."""
    print("1. Tổng thu, tổng chi, số dư  2. Top 3 khoản chi lớn nhất")
    choice = input("Chọn báo cáo: ").strip()
    if choice == "1":
        total_income, total_expenses, current_balance = totals(book)
        print(
            f"Tổng thu: {money(total_income)} | Tổng chi: {money(total_expenses)}"
            f" | Số dư: {money(current_balance)}"
        )
    elif choice == "2":
        expenses = top_expenses(book, 3)
        if not expenses:
            print("Chưa có khoản chi nào.")
            return
        for index, transaction in enumerate(expenses, start=1):
            print(f"{index}. {format_tx(transaction)}")
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian tính số dư và kích thước list sổ với n = 20.000, 40.000, 80.000."""
    results = benchmark(SIZES)
    print("n | tính số dư (ms) | getsizeof list sổ (byte)")
    previous_time = None
    previous_size = None
    for size, elapsed_ms, list_size in results:
        time_text = f"{elapsed_ms:.3f}"
        bytes_text = str(list_size)
        if previous_time is not None and previous_size is not None:
            time_text += f" (x{elapsed_ms / previous_time:.1f})"
            bytes_text += f" (x{list_size / previous_size:.1f})"
        print(f"{size} | {time_text} | {bytes_text}")
        previous_time = elapsed_ms
        previous_size = list_size


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    book = make_book()
    try:
        while True:
            show_menu()
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                view_menu(book)
            elif choice == "2":
                add_menu(book)
            elif choice == "3":
                report_menu(book)
            elif choice == "4":
                benchmark_menu()
            elif choice == "5":
                print(f"Chốt ca với số dư {money(balance(book))}. Tạm biệt!")
                return
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
    except (EOFError, KeyboardInterrupt):
        # Kết thúc luồng tương tác bình thường nếu người dùng đóng stdin hoặc nhấn Ctrl+C.
        print(f"\nChốt ca với số dư {money(balance(book))}. Tạm biệt!")


def _positive_integer(value):
    """Đổi chuỗi nhập thành số nguyên dương; trả None nếu chuỗi không hợp lệ."""
    if not isinstance(value, str):
        return None
    integer_text = value.strip()
    digits = integer_text[1:] if integer_text.startswith("+") else integer_text
    if not digits or not digits.isascii() or not digits.isdigit():
        return None
    try:
        number = int(integer_text)
    except ValueError:
        return None
    return number if number > 0 else None


if __name__ == "__main__":
    main()
