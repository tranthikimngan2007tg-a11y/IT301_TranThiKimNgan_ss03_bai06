"""Nghiệp vụ sổ quỹ tiền mặt trong ca của cửa hàng tiện lợi Circle K Lê Lợi.

Mỗi giao dịch là một list: [mã giao dịch, loại "THU" hoặc "CHI", số tiền (đồng)]. Sổ xếp theo thời gian.
"""
import sys
import timeit

OPENING = 2000000          # tiền quỹ đầu ca
SAMPLE_BOOK = [
    ["GD001", "THU", 450000], ["GD002", "CHI", 120000], ["GD003", "THU", 980000],
    ["GD004", "CHI", 300000], ["GD005", "THU", 215000], ["GD006", "CHI", 75000],
]


def make_book():
    """Có sẵn. Trả về bản sao sổ quỹ mẫu."""
    return [tx[:] for tx in SAMPLE_BOOK]


def make_big_book(n):
    """Có sẵn. Sổ quỹ giả lập n giao dịch dùng để đo hiệu năng."""
    return [[f"GD{k + 1:03d}", "THU" if k % 3 else "CHI", 1000 + k % 7 * 500] for k in range(n)]


def money(amount):
    """Có sẵn. 3150000 -> "3.150.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def balance(book):
    """Số dư cuối = OPENING + tổng THU - tổng CHI."""
    current_balance = OPENING
    for _, kind, amount in book:
        if kind == "THU":
            current_balance += amount
        elif kind == "CHI":
            current_balance -= amount
    return current_balance


def running_balances(book):
    """List số dư ngay sau từng giao dịch, theo thứ tự sổ. Phải làm trong một lượt duyệt (O(n)),
    không tính lại từ đầu cho mỗi dòng."""
    current_balance = OPENING
    balances = []
    for _, kind, amount in book:
        if kind == "THU":
            current_balance += amount
        elif kind == "CHI":
            current_balance -= amount
        balances.append(current_balance)
    return balances


def next_code(book):
    """Mã giao dịch tiếp theo: "GD" + số thứ tự (ít nhất 3 chữ số), số thứ tự = số giao dịch hiện có + 1."""
    return f"GD{len(book) + 1:03d}"


def add_tx(book, kind_text, amount_text):
    """Ghi giao dịch vào cuối sổ, trả về giao dịch mới. Lỗi (sổ giữ nguyên):
    "Loại giao dịch phải là THU hoặc CHI", "Số tiền phải là số nguyên dương",
    "Không đủ tiền trong quỹ: số dư <tiền>" (khi CHI lớn hơn số dư)."""
    if not isinstance(kind_text, str):
        raise ValueError("Loại giao dịch phải là THU hoặc CHI")
    kind = kind_text.strip().upper()
    if kind not in ("THU", "CHI"):
        raise ValueError("Loại giao dịch phải là THU hoặc CHI")

    if type(amount_text) is int:
        amount = amount_text
    elif isinstance(amount_text, str):
        amount_string = amount_text.strip()
        digits = amount_string[1:] if amount_string.startswith("+") else amount_string
        if not digits or not digits.isascii() or not digits.isdigit():
            raise ValueError("Số tiền phải là số nguyên dương")
        try:
            amount = int(amount_string)
        except ValueError:
            raise ValueError("Số tiền phải là số nguyên dương") from None
    else:
        raise ValueError("Số tiền phải là số nguyên dương")

    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    if kind == "CHI":
        current_balance = balance(book)
        if amount > current_balance:
            raise ValueError(
                f"Không đủ tiền trong quỹ: số dư {money(current_balance)}"
            )

    transaction = [next_code(book), kind, amount]
    book.append(transaction)
    return transaction


def totals(book):
    """(tổng THU, tổng CHI, số dư cuối)."""
    total_income = 0
    total_expenses = 0
    for _, kind, amount in book:
        if kind == "THU":
            total_income += amount
        elif kind == "CHI":
            total_expenses += amount
    return total_income, total_expenses, OPENING + total_income - total_expenses


def top_expenses(book, k):
    """k khoản CHI lớn nhất, lớn trước; bằng nhau giữ thứ tự trong sổ; không làm đổi book."""
    if type(k) is not int or k <= 0:
        raise ValueError("Số giao dịch phải là số nguyên dương")

    expenses = [transaction for transaction in book if transaction[1] == "CHI"]
    # sorted() ổn định nên các khoản chi bằng nhau vẫn theo thứ tự trong sổ.
    expenses.sort(key=lambda transaction: transaction[2], reverse=True)
    return expenses[:k]


def benchmark(sizes, number=10):
    """Với từng n trong sizes, trên make_big_book(n): đo bằng timeit thời gian một lần balance (ms)
    và lấy sys.getsizeof của list sổ (byte). Trả về list bộ (n, ms, byte)."""
    if type(number) is not int or number <= 0:
        raise ValueError("number phải là số nguyên dương")

    results = []
    for size in sizes:
        book = make_big_book(size)
        elapsed_seconds = timeit.timeit(lambda: balance(book), number=number)
        milliseconds_per_call = elapsed_seconds * 1000 / number
        results.append((size, milliseconds_per_call, sys.getsizeof(book)))
    return results
