# Phân tích và thiết kế: xếp pallet Vinamilk

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Số cách xếp một dãy kệ | Chuỗi nhập cho chiều dài n (số nguyên, 1–1000) | `Dãy <n> m có <số cách hoặc "số có <k> chữ số"> cách xếp (tính bằng lru_cache/vòng lặp).` | Không phải số nguyên hoặc n ngoài [1, 1000] → `Lỗi: Chiều dài phải là số nguyên từ 1 đến 1000 mét` |
| 2. Số lời gọi của bản không nhớ | Chuỗi nhập cho chiều dài n (số nguyên, 1–30) | `Bản không nhớ gọi hàm <count_calls(n)> lần với n = <n>.` | n ngoài [1, 30] hoặc không phải số nguyên → `Lỗi: Chiều dài phải là số nguyên từ 1 đến 30 mét` |
| 3. Liệt kê các cách xếp | Chuỗi nhập cho chiều dài n (số nguyên, 1–8) | `<số cách> cách: <cách 1>, <cách 2>, ...` (các cách bắt đầu bằng pallet 1 mét được liệt kê trước) | n ngoài [1, 8] hoặc không phải số nguyên → `Lỗi: Chiều dài phải là số nguyên từ 1 đến 8 mét` |
| 4. Đo bản không nhớ và bản lru_cache | Không cần nhập, dùng sẵn n = 20, 24, 28 | Bảng 3 cột: `n`, `không nhớ (ms)`, `lru_cache (ms)` | Không có bẫy dữ liệu (không nhập gì) |
| 5. Thoát | Không cần nhập | `Đã lưu phương án xếp kho. Tạm biệt!`, vòng lặp menu dừng | Không có bẫy |
| Nhập menu sai | Chuỗi nhập cho lựa chọn chức năng | — | Lựa chọn không thuộc {1,2,3,4,5} → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```
Lặp vô hạn:
    In menu chính (show_menu)
    Đọc lựa chọn (1-5)
    Nếu lựa chọn == "1":
        Đọc n, parse_length(n, 1000); nếu sai -> in "Lỗi: ..." và quay lại menu
        value, cach_tinh = ways(n)
        Nếu số chữ số của value > 30: in "số có <k> chữ số"; ngược lại in value
        In "Dãy n m có ... cách xếp (tính bằng cach_tinh)."
    Nếu lựa chọn == "2": tương tự, dùng count_calls(n), giới hạn 1-30
    Nếu lựa chọn == "3": tương tự, dùng layouts(n), giới hạn 1-8, nối bằng ", "
    Nếu lựa chọn == "4": gọi benchmark((20, 24, 28)), in bảng 3 cột
    Nếu lựa chọn == "5": in lời chào tạm biệt, thoát vòng lặp (kết thúc chương trình)
    Ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Cây lời gọi và số lời gọi

Cây lời gọi `ways_naive(5)` (mỗi nút là một lời gọi `ways_naive(k)`; lá là trường hợp cơ sở k = 1 hoặc k = 2):

```
                              ways_naive(5)
                 /                                   \
         ways_naive(4)                          ways_naive(3)
        /            \                         /              \
 ways_naive(3)   ways_naive(2)         ways_naive(2)      ways_naive(1)
  /         \        (lá)                  (lá)               (lá)
ways_naive(2)  ways_naive(1)
   (lá)            (lá)
```

Những lời gọi bị lặp lại: `ways_naive(3)` được tính 2 lần (một lần là con của `ways_naive(4)`, một lần là con của gốc `ways_naive(5)`); `ways_naive(2)` được tính 3 lần (là con của `ways_naive(4)`, con của `ways_naive(3)` bên nhánh trái, và con của `ways_naive(3)` bên nhánh phải). Càng xuống sâu, mỗi giá trị n nhỏ càng bị tính lại nhiều lần hơn — đây chính là lý do bản đệ quy trực tiếp (`ways_naive`) chạy rất chậm khi n lớn.

Bảng số lời gọi (`count_calls(n)` = tổng số lần `ways_naive` được gọi khi tính `ways_naive(n)`):

| n | Số lời gọi |
|---|---|
| 10 | 109 |
| 20 | 13.529 |
| 25 | 150.049 |
| 30 | 1.664.079 |

n tăng 1 thì số lời gọi tăng khoảng **1,6 lần** (xấp xỉ tỉ lệ vàng φ ≈ 1,618), vì số lời gọi cũng tuân theo một công thức truy hồi dạng Fibonacci (`count_calls(n) = 1 + count_calls(n-1) + count_calls(n-2)`), nên tốc độ tăng trưởng của nó giống tốc độ tăng của chính dãy Fibonacci — tăng theo cấp số nhân với cơ số xấp xỉ φ, dẫn tới độ phức tạp thời gian O(φⁿ) cho `ways_naive`.

## 4. lru_cache, vòng lặp và số đo

`lru_cache` nhanh hơn `ways_naive` rất nhiều vì mỗi giá trị n chỉ được tính **đúng một lần** rồi lưu lại trong bộ nhớ đệm (cache); các lần gọi `ways_cached(k)` sau đó với cùng k chỉ cần tra bảng cache, không tính lại. Vì vậy với n cho trước, số lượng *lần tính thật sự* chỉ là n (từ 1 đến n), thay vì tăng theo cấp số nhân như `ways_naive` — độ phức tạp giảm từ O(φⁿ) xuống O(n).

`ways_cached` vẫn có thể gặp `RecursionError` khi n rất lớn (ví dụ n = 1000) vì bản chất nó **vẫn là đệ quy**: để tính `ways_cached(n)` lần đầu, Python phải gọi lồng nhau `ways_cached(n) → ways_cached(n-1) → ... → ways_cached(2)`, tạo ra một chuỗi n lệnh gọi hàm đang chờ nhau (độ sâu ngăn xếp gọi hàm = n). Khi n vượt quá giới hạn đệ quy mặc định của Python (`sys.getrecursionlimit()`, mặc định 1000), chương trình sẽ báo `RecursionError`, bất kể có cache hay không — vì cache chỉ giúp *không tính lại*, không giúp *giảm độ sâu ngăn xếp* của lần gọi đầu tiên. Đó là lý do với n = 1000, chương trình phải chuyển sang `ways_loop` (tính bằng vòng lặp, không đệ quy, không giới hạn độ sâu ngăn xếp).

Bảng số đo chức năng 4 (đo trên máy soạn bài, Python 3.x, đơn vị mi-li-giây, mỗi lần đo 1 lần gọi):

| n | Không nhớ (ms) | lru_cache (ms) |
|---|---|---|
| 20 | 0,324 | 0,0041 |
| 24 | 2,19 | 0,0045 |
| 28 | 15,16 | 0,0062 |

Nhận xét: thời gian của bản không nhớ tăng rất nhanh theo cấp số nhân (gần gấp 6-7 lần mỗi khi n tăng 4), trong khi thời gian của bản `lru_cache` gần như không đổi (chỉ vài phần nghìn mi-li-giây), vì nó chỉ cần n bước tính tuyến tính.
