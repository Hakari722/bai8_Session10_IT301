"""Băng chuyền đóng gói ở kho Tiki: hàng đợi cài bằng collections.deque."""
from collections import deque


class PackingLine:
    # Băng chuyền đóng gói ở kho Tiki: đơn vào trước được đóng gói trước.
    # Dùng collections.deque: thêm đơn ở cuối bằng append, lấy đơn ở đầu bằng popleft (đều O(1)).
    # peek() là đơn sẽ được đóng gói tiếp theo; take_batch(k) lấy tối đa k đơn theo thứ tự;
    # rỗng thì peek() trả None, take_batch trả list rỗng.
    def __init__(self):
        self._items = deque()

    def enqueue(self, order):
        self._items.append(order)

    def dequeue(self):
        if not self._items:
            return None
        return self._items.popleft()

    def peek(self):
        if not self._items:
            return None
        return self._items[0]

    def take_batch(self, k):
        batch = []
        while self._items and len(batch) < k:
            batch.append(self._items.popleft())
        return batch

    def size(self):
        return len(self._items)


if __name__ == "__main__":
    line = PackingLine()
    for code in ("TK201", "TK202", "TK203", "TK204"):
        line.enqueue(code)
    print("Đơn tiếp theo:", line.peek())
    print("Lô 3 đơn:", line.take_batch(3))
    print("Lô 3 đơn tiếp:", line.take_batch(3), "| còn:", line.size())
    big = PackingLine()
    for k in range(200000):
        big.enqueue(f"TK{k}")
    print("200.000 đơn, đơn tiếp theo:", big.peek(), "| lô 2 đơn:", big.take_batch(2))
