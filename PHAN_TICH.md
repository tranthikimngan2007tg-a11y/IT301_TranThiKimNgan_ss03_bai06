# Phân tích và thiết kế: sổ quỹ Circle K

## 1. Phân tích Input/Output

Tiền được lưu dưới dạng số nguyên đồng; quỹ đầu ca là 2.000.000đ. CLI định dạng khi in bằng dấu chấm phân cách hàng nghìn và hậu tố `đ`. Mỗi lần xem hoặc báo cáo chỉ in kết quả; các hàm nghiệp vụ không đọc/ghi trực tiếp giao diện.

| Chức năng | Input / luồng hợp lệ | Output hợp lệ | Bẫy dữ liệu và xử lý |
|---|---|---|---|
| 1 — xem toàn bộ | Chọn `1` ở menu phụ | In từng giao dịch theo thứ tự sổ, kèm số dư sau giao dịch; tính số dư bằng một lượt duyệt O(n). Sổ rỗng thì không có dòng giao dịch. | Lựa chọn menu phụ khác `1`/`2`: `Lựa chọn không hợp lệ.` |
| 1 — xem gần nhất | Chọn `2`, nhập `k` | In tối đa k giao dịch cuối sổ, mới nhất trước. `k` lớn hơn số giao dịch thì in toàn bộ sổ theo chiều ngược. | `k` rỗng, chữ, số thập phân, 0 hoặc âm: `Lỗi: Số giao dịch phải là số nguyên dương`. |
| 2 — ghi giao dịch | Nhập loại `THU`/`CHI` (không phân biệt hoa thường), sau đó số tiền nguyên dương | Sinh mã kế tiếp; thêm giao dịch cuối sổ; in `Đã ghi <mã>. Số dư: <tiền>`. | Loại sai: `Lỗi: Loại giao dịch phải là THU hoặc CHI`. Số tiền không phải số nguyên dương (gồm 0, số âm, số thập phân hoặc chữ): `Lỗi: Số tiền phải là số nguyên dương`. |
| 2 — kiểm tra quỹ | Nhập giao dịch `CHI` | Chi bằng đúng số dư được chấp nhận và làm số dư về 0. | Chi lớn hơn số dư: `Lỗi: Không đủ tiền trong quỹ: số dư <tiền>`; không thêm giao dịch và giữ nguyên sổ. |
| 3 — tổng hợp | Chọn `1` ở menu báo cáo | In tổng thu, tổng chi và số dư hiện tại. | Lựa chọn menu phụ khác `1`/`2`: `Lựa chọn không hợp lệ.` |
| 3 — top chi | Chọn `2` ở menu báo cáo | In tối đa 3 khoản chi lớn nhất; khoản bằng tiền giữ thứ tự ban đầu; không sắp xếp trực tiếp sổ. | Không có giao dịch `CHI`: `Chưa có khoản chi nào.` |
| 4 — đo hiệu năng | Chọn `4` ở menu chính | Tạo sổ giả lập cỡ 20.000, 40.000, 80.000; đo số dư cuối bằng `timeit`, lấy `sys.getsizeof` của list ngoài cùng; in thời gian và tỷ lệ so với cỡ ngay trước. | Menu chính không phải số từ 1 đến 5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 5 — chốt ca | Chọn `5` | `Chốt ca với số dư <tiền>. Tạm biệt!` | EOF hoặc Ctrl+C cũng được xử lý như kết thúc tương tác, không để chương trình hiện traceback. |

### Mã giả luồng chương trình

```text
book <- bản sao sổ mẫu
lặp:
    in menu chính
    đọc lựa chọn
    nếu EOF/Ctrl+C: in số dư cuối và kết thúc
    nếu lựa chọn = 1:
        đọc menu phụ
        nếu xem toàn bộ: tính running_balances một lượt rồi in các dòng tương ứng
        nếu xem gần nhất: kiểm tra k > 0 rồi in lát cắt cuối theo thứ tự đảo
        nếu sai: in lỗi menu phụ
    nếu lựa chọn = 2:
        đọc loại và số tiền
        gọi add_tx; in kết quả hoặc thông báo ValueError
    nếu lựa chọn = 3:
        đọc menu phụ
        nếu tổng hợp: in totals
        nếu top chi: in top_expenses(3), hoặc thông báo nếu rỗng
        nếu sai: in lỗi menu phụ
    nếu lựa chọn = 4: chạy benchmark cho ba kích cỡ và in bảng
    nếu lựa chọn = 5: in số dư cuối và kết thúc
    nếu lựa chọn khác: in lỗi menu chính
```

## 2. So sánh tính số dư từng dòng

Giả sử mỗi giao dịch cần một phép cộng/trừ để cập nhật số dư. Cách tính lại từ đầu tính các tiền tố độ dài 1, 2, ..., n nên thực hiện `1 + 2 + ... + n = n(n+1)/2` phép cập nhật giao dịch, cộng thêm tối đa n phép cộng với số dư đầu ca nếu triển khai từng dòng riêng. Cách một lượt duyệt khởi tạo số dư một lần rồi cập nhật mỗi giao dịch đúng một lần.

| Cách | Số phép cập nhật giao dịch (n=40.000) | Big-O | Ước tính cho 40.000 giao dịch |
|---|---:|---|---|
| Cộng lại từ đầu cho mỗi dòng | `n(n+1)/2` = 800.020.000 | O(n²) | Lấy mốc tham khảo 1,5 ms cho 40.000 lần cập nhật trong một lượt, tỷ lệ số cập nhật cho thấy cách này có thể vào khoảng 30 giây. Đây chỉ là ngoại suy minh họa; thời gian thực phụ thuộc máy và chi phí vòng lặp. |
| Một lượt duyệt | `n` = 40.000 | O(n) | Cỡ vài mili giây trên máy tính thông thường; bắt buộc dưới 1 giây theo yêu cầu. |

Cách cộng lại từ đầu chỉ nêu để so sánh, không dùng trong chương trình. `running_balances` lưu kết quả từng dòng sau khi cập nhật, nên có thêm O(n) bộ nhớ cho danh sách số dư.

## 3. Đo hiệu năng

Phiên bản Python, máy đo: **điền phiên bản và cấu hình máy của bạn**.

| n | Tính số dư (ms) | `getsizeof` list sổ (byte) |
|---:|---:|---:|
| 20.000 | ______ | ______ |
| 40.000 | ______ | ______ |
| 80.000 | ______ | ______ |

Để điền bảng, chạy `python main.py`, chọn chức năng `4`. Thời gian trong chương trình là trung bình mỗi lần gọi `balance` trong phép đo `timeit` (mặc định lặp 10 lần để giảm nhiễu), hiển thị bằng mili giây. Hệ số tăng thời gian và kích thước được tính so với hàng liền trước; số liệu thời gian có thể dao động nhưng với thuật toán O(n), khi n gấp đôi thời gian thường xấp xỉ gấp đôi. Kích thước list thường cũng gần gấp đôi, nhưng có thể lệch do cơ chế cấp phát dư dung lượng của list trong Python.

`sys.getsizeof(book)` chỉ trả kích thước trực tiếp của list ngoài cùng (cấu trúc chứa các tham chiếu và phần dung lượng dự trữ). Nó **không** cộng kích thước của các list giao dịch con, chuỗi mã/loại, hay các đối tượng số nguyên mà chúng tham chiếu. Vì vậy đây không phải tổng dung lượng bộ nhớ của toàn bộ sổ.
