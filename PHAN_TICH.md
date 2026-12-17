# Phân tích lỗi: băng chuyền đóng gói cài bằng list đổi đầu cuối

## 1. `_items` sau bốn lần `enqueue`; `peek` đọc chỉ số nào

Sau 4 lần `enqueue("TK201")`, `"TK202"`, `"TK203"`, `"TK204"` bằng `insert(0, order)` trên mã hiện tại:

```python
_items == ["TK204", "TK203", "TK202", "TK201"]
```

- Đơn đứng đầu hàng đợi (đơn vào trước, sẽ được `pop()` lấy ra trước là `"TK201"`) nằm ở **chỉ số cuối (`-1` hay `3`)**.
- Trong khi đó, `peek()` lại đọc `self._items[0]` (chỉ số `0`, tức `"TK204"` — đơn mới vào sau cùng), dẫn đến báo nhầm đơn tiếp theo.

## 2. `take_batch` khi còn ít đơn

- Sau lô 3 đơn đầu tiên, băng chuyền chỉ còn `1` đơn (`"TK204"`).
- Ở lần gọi `take_batch(3)` thứ hai, vòng `for _ in range(3):` vẫn ép gọi `self._items.pop()` đủ `3` lần, nên ở lần thứ hai khi danh sách đã rỗng, Python báo `IndexError: pop from empty list`.
- **Cách sửa:** Dùng vòng `while self._items and len(batch) < k:` để lấy tối đa `k` đơn và dừng ngay khi băng chuyền hết đơn.

## 3. Chi phí `enqueue`; số đo

- Mỗi lần `self._items.insert(0, order)` khi đang có $i$ đơn phải dịch toàn bộ **$i$** tham chiếu sang phải.
- Tổng số tham chiếu phải dịch khi thêm `200.000` đơn là:
  $$0 + 1 + 2 + \dots + 199.999 = \frac{200.000 \times 199.999}{2} = 19.999.900.000 \text{ (gần 20 tỷ tham chiếu)}$$

Đo hàm `enqueue` của mã nguồn cũ:

| Số đơn | Thời gian thêm (giây) |
|---|---|
| 20.000 | `0.1147` |
| 40.000 | `0.4127` |
| 80.000 | `1.7163` |

Phiên bản Python và máy đo: `Python 3.14.5` trên Windows. Khi số đơn tăng gấp đôi, thời gian thêm tăng xấp xỉ $4\times$ (đúng với độ phức tạp $O(n^2)$).

## 4. Cách lưu mới; phương thức phải viết lại

- **Cách lưu mới:** Dùng `collections.deque()` — thêm đơn vào cuối bằng `append` và lấy đơn ở đầu bằng `popleft`, xem đầu bằng `self._items[0]`, giúp cả `enqueue`, `dequeue`, `peek` đều đạt **$O(1)$**.
- **Các phương thức phải viết lại:** `__init__` (khởi tạo `deque()`), `enqueue` (đổi sang `append`), `dequeue` (đổi sang `popleft`), `take_batch` (dùng `while` với `popleft`). Riêng `peek` (`self._items[0]`) và `size` (`len(self._items)`) vẫn giữ nguyên cấu trúc và chạy trong $O(1)$.

## 5. Big-O của `take_batch`

- Sau khi sửa, `take_batch(k)` có độ phức tạp thời gian là **$O(\min(k, n))$** (hay $O(k)$ khi $k \le n$), vì mỗi bước `popleft()` và `batch.append()` đều mất $O(1)$ và vòng lặp chạy tối đa $\min(k, n)$ lần.

## 6. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Băng chuyền rỗng: `PackingLine()`, `peek()`, `dequeue()`, `take_batch(3)` | `peek() is None`, `dequeue() is None`, `take_batch(3) == []` | Đúng như mong đợi |
| Lô lớn hơn số đơn: `make("A", "B")`, `take_batch(5)` | `["A", "B"]`, `size() == 0` | Đúng như mong đợi |
| Lô bằng `0`: `make("A", "B")`, `take_batch(0)` | `[]`, `size() == 2` | Đúng như mong đợi |
| Thêm xen kẽ lấy: `enqueue("A")`, `enqueue("B")`, `dequeue()`, `enqueue("C")`, `peek()` | `dequeue() == "A"`, `peek() == "B"`, `size() == 2` | Đúng như mong đợi |

## 7. Nếu giữ `list`: thêm cuối (`append`) và lấy đầu (`pop(0)`)

- Khi thêm ở cuối bằng `append` ($O(1)$ khấu hao), việc nạp `200.000` đơn sẽ nhanh; nhưng khi lấy đơn bằng `pop(0)`, mỗi lần lấy phải dịch $n - 1$ tham chiếu sang trái ($O(n)$), nên lấy hết `200.000` đơn vẫn tốn tổng cộng $O(n^2)$ (gần 20 tỷ lần dịch).
- **Cả hai cách dùng `list` thông thường đều không đạt** $O(1)$ đồng thời cho cả hai đầu (`enqueue` và `dequeue`), vì mảng liền kề không thể thêm hoặc xóa ở đầu mà không dịch các phần tử còn lại.
