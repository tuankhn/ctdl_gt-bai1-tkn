# Phân tích và thiết kế: hàng đợi thanh toán MoMo

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng đợi | Không có (`choice = "1"`) | Danh sách từng dòng `<mã> \| <số điện thoại> \| <số tiền>` và dòng `Đang chờ: <số lượng> yêu cầu` | Hàng đợi rỗng: chỉ in `Đang chờ: 0 yêu cầu` |
| 2. Gửi yêu cầu | `phone_text` (`str`), `amount_text` (`str`) | `Đã nhận <mã>: <số tiền>.` (thêm vào cuối `deque`, mã `YCxxxxx` tăng dần) | - SĐT không đủ 10 chữ số hoặc không bắt đầu bằng `0`: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`<br>- Số tiền không phải số nguyên hoặc ngoài `[1.000, 50.000.000]`: `Lỗi: Số tiền phải là số nguyên từ 1.000 đến 50.000.000` |
| 3. Xử lý yêu cầu | `k_text` (`str`) | Tối đa `k` dòng `Đã xử lý <mã>: <số tiền>` theo đúng thứ tự FIFO (lấy bằng `popleft`) | - `k` không phải số nguyên dương (`<= 0`, chữ, rỗng): `Lỗi: Số yêu cầu phải là số nguyên dương`<br>- Hàng đợi trống: `Lỗi: Không có yêu cầu đang chờ`<br>- `k > len(requests)`: xử lý hết số yêu cầu hiện có, không lỗi |
| 4. Đo ba cách cài hàng đợi | Không có (`choice = "4"`) | Bảng thời gian lấy hết `n` phần tử (`20000`, `40000`, `80000`) cho `list.pop(0)`, `LinkedQueue`, `deque` (ms) và dung lượng `list`, `deque` ở `80000` phần tử | Dựng sẵn 3 cấu trúc ngoài vùng tính giờ để không lẫn chi phí khởi tạo vào phép đo lấy hết |
| 5. Thoát | Không có (`choice = "5"`) | `MoMo cảm ơn bạn!` và kết thúc vòng lặp | Nhập lựa chọn ngoài `1..5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và quay lại menu |

## 2. Luồng chương trình

1. Khởi tạo `queue = make_queue()` (chứa sẵn 4 yêu cầu mẫu `YC00001` đến `YC00004`, `issued = 4`).
2. Lặp vô hạn:
   - Gọi `show_menu()` in menu 5 chức năng.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: duyệt `queue.requests` in từng yêu cầu, cuối cùng in `Đang chờ: {len(queue.requests)} yêu cầu`.
   - Nếu `choice == "2"`: đọc `phone_text`, `amount_text`; gọi `submit(queue, phone_text, amount_text)` trong `try...except ValueError`. Hợp lệ thì in `Đã nhận ...`, lỗi thì in `Lỗi: ...`.
   - Nếu `choice == "3"`: đọc `k_text`; gọi `process(queue, k_text)` trong `try...except ValueError`. Hợp lệ thì in từng yêu cầu đã xử lý, lỗi thì in `Lỗi: ...`.
   - Nếu `choice == "4"`: gọi `bench_drain((20000, 40000, 80000))` và `memory_report(80000)`, in bảng kết quả.
   - Nếu `choice == "5"`: in `MoMo cảm ơn bạn!` rồi `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Thời gian

| Cách | Lấy một phần tử (Big-O) | Lấy hết n phần tử (Big-O) |
|---|---|---|
| list.pop(0) | $O(n)$ | $O(n^2)$ |
| LinkedQueue | $O(1)$ | $O(n)$ |
| deque.popleft | $O(1)$ | $O(n)$ |

Phiên bản Python, máy đo: Python 3.14.5 trên macOS.

| n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms) |
|---|---|---|---|
| 20.000 | 21.5 | 1.5 | 0.4 |
| 40.000 | 102.0 | 3.1 | 0.7 |
| 80.000 | 444.4 | 6.1 | 1.5 |

Nhận xét khi $n$ tăng gấp đôi:
- `list.pop(0)`: từ 20.000 lên 40.000 tăng ~4.7 lần ($102.0 / 21.5$); từ 40.000 lên 80.000 tăng ~4.4 lần ($444.4 / 102.0$), đúng với độ phức tạp $O(n^2)$ (gấp đôi $n$ thì thời gian tăng khoảng 4 lần).
- `LinkedQueue.dequeue`: từ 20.000 lên 40.000 tăng ~2.1 lần ($3.1 / 1.5$); từ 40.000 lên 80.000 tăng ~2.0 lần ($6.1 / 3.1$), tăng tuyến tính $O(n)$.
- `deque.popleft`: từ 20.000 lên 40.000 tăng ~1.8 lần ($0.7 / 0.4$); từ 40.000 lên 80.000 tăng ~2.1 lần ($1.5 / 0.7$), tăng tuyến tính $O(n)$ và nhanh hơn `LinkedQueue` khoảng 4 lần do cài đặt bằng C với mảng khối (block array).

## 4. Bộ nhớ

Đo bằng `sys.getsizeof` tại $n = 80.000$ phần tử:
- `list`: `640.056` byte
- `deque`: `660.760` byte

Chênh lệch: `deque` lớn hơn `list` `20.704` byte (~3.2%), rất nhỏ và hoàn toàn chấp nhận được để đổi lấy `popleft()` $O(1)$.

So sánh `LinkedQueue` tự cài với `collections.deque`:
- **Tốc độ**: Cả hai đều $O(1)$ cho thêm cuối và lấy đầu, nhưng `deque` viết bằng C và có tính cục bộ bộ nhớ tốt hơn nên thực tế nhanh hơn `LinkedQueue` thuần Python khoảng 4 lần.
- **Bộ nhớ**: `sys.getsizeof` chỉ đo vỏ `deque` (~660 KB cho 80.000 phần tử). Với `LinkedQueue`, mỗi phần tử phải tạo thêm một object `Node` (mỗi `Node` kèm con trỏ `value`, `next` và overhead object Python), tốn bộ nhớ hơn nhiều lần so với `deque` lưu mảng khối con trỏ.
- **Công sức bảo trì**: `deque` thuộc thư viện chuẩn Python (`collections`), đã được kiểm thử kỹ và dùng sẵn các phương thức như `append`, `popleft`, `len()`. `LinkedQueue` phải tự viết, tự kiểm thử và bảo trì các trường hợp biên (`head`, `tail`, `_size`).

## 5. Kết luận

Với hệ thống hàng đợi thanh toán **MoMo** có hàng chục nghìn yêu cầu vào giờ cao điểm:
- Loại bỏ `list.pop(0)` vì $O(n^2)$ làm nghẽn hệ thống khi hàng đợi lớn (80.000 phần tử mất ~444 ms chỉ để rút hết, trong khi `deque` chỉ mất ~1.5 ms).
- Chọn `collections.deque` thay vì `LinkedQueue` tự cài vì `deque` nhanh hơn (~4x), tốn ít bộ nhớ hơn hẳn (không tạo hàng chục nghìn object `Node`), ổn định và không tốn công bảo trì.
