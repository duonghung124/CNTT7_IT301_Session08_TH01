"""Cài đặt hàng chờ Viettel Post bằng danh sách liên kết đơn."""


class Node:
    """Một node lưu mã số thứ tự của khách hàng."""

    def __init__(self, ticket):
        self.ticket = ticket
        self.data = ticket
        self.next = None


def to_text(head):
    """Chuyển các node từ head thành chuỗi hiển thị."""
    if head is None:
        return "None"

    parts = []
    current = head
    while current is not None:
        parts.append(current.ticket)
        current = current.next

    return " -> ".join(parts) + " -> None"


class WaitingLine:
    """Hàng chờ có con trỏ đầu head và cuối tail."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.issued_count = 0

    def append(self, ticket):
        """Thêm khách vào cuối hàng, cập nhật tail."""
        new_node = Node(ticket)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node

        self.size += 1
        return new_node

    def enqueue(self, ticket):
        """Tên thay thế cho append."""
        return self.append(ticket)

    def remove_first(self):
        """Lấy node đầu hàng; hàng rỗng thì phát sinh IndexError."""
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")

        removed_node = self.head
        self.head = self.head.next
        removed_node.next = None
        self.size -= 1

        if self.head is None:
            self.tail = None

        return removed_node.ticket

    def dequeue(self):
        """Tên thay thế cho remove_first."""
        return self.remove_first()

    def remove(self, ticket):
        """Xóa node có mã ticket ở bất kỳ vị trí nào."""
        if self.head is None:
            return False

        if self.head.ticket == ticket:
            self.remove_first()
            return True

        previous = self.head
        current = self.head.next

        while current is not None:
            if current.ticket == ticket:
                previous.next = current.next

                if current is self.tail:
                    self.tail = previous

                current.next = None
                self.size -= 1
                return True

            previous = current
            current = current.next

        return False

    def find_position(self, ticket):
        """Trả về vị trí bắt đầu từ 1; không tìm thấy thì trả về None."""
        current = self.head
        position = 1

        while current is not None:
            if current.ticket == ticket:
                return position
            current = current.next
            position += 1

        return None

    def count(self):
        """Trả về số khách hiện đang chờ."""
        return self.size

    def to_text(self):
        """Trả về chuỗi mô tả hàng chờ."""
        return to_text(self.head)

    def is_empty(self):
        """Kiểm tra hàng chờ có rỗng hay không."""
        return self.head is None


def make_line():
    """Tạo hàng chờ mẫu gồm VP001 đến VP004."""
    line = WaitingLine()
    line.append("VP001")
    line.append("VP002")
    line.append("VP003")
    line.append("VP004")
    line.issued_count = 4
    return line
