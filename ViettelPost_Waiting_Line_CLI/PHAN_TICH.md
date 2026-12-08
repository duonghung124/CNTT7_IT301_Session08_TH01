# PHÂN TÍCH – VIETTEL POST WAITING LINE CLI

## 1. Mục tiêu và cấu trúc dữ liệu

Chương trình quản lý khách chờ nhận hàng bằng **danh sách liên kết đơn**.
Mỗi node chứa một mã số thứ tự và con trỏ `next` đến node kế tiếp.

- `head`: node đầu hàng, là khách sẽ được gọi tiếp theo.
- `tail`: node cuối hàng, nơi khách mới được nối vào.
- `size`: số node hiện có trong hàng.
- `issued_count`: tổng số thứ tự đã cấp, không giảm khi khách được gọi hoặc bỏ về.

Không dùng list Python để lưu hàng chờ. `parts` trong hàm `to_text` chỉ là vùng tạm để ghép chuỗi hiển thị, không phải cấu trúc lưu trữ hàng chờ.

## 2. Input / Output từng chức năng

| Chức năng | Input | Output khi thành công | Trường hợp biên / lỗi |
|---|---|---|---|
| 1. Xem hàng chờ | Chọn `1` | Chuỗi node từ `head` đến `tail`, sau đó in số khách | Hàng rỗng: `None`, `Đang chờ: 0 khách` |
| 2. Lấy số | Chọn `2` | Cấp mã tiếp theo, nối node vào `tail`, báo số khách phía trước | Sau khi hàng rỗng vẫn cấp mã mới; không tái sử dụng mã cũ |
| 3. Gọi khách | Chọn `3` | Xóa node `head`, mời khách đến quầy | Rỗng: bắt `IndexError`, in `Không còn khách trong hàng chờ.` |
| 4. Tra vị trí | Chọn `4`, nhập mã | Vị trí tính từ 1 và số khách phía trước | Chấp nhận chữ thường; sai định dạng báo `Mã số thứ tự không hợp lệ.`; mã hợp lệ nhưng không có trong hàng thì báo không tìm thấy |
| 5. Khách bỏ về | Chọn `5`, nhập mã | Xóa node tương ứng ở đầu, giữa hoặc cuối | Sai định dạng báo lỗi; mã không có thì báo không tìm thấy; xóa tail phải cập nhật tail |
| 6. Thoát | Chọn `6` | In thông báo thoát và kết thúc | EOF / Ctrl+C cũng kết thúc an toàn |

### Quy tắc mã số

- Mã có dạng `VP` theo sau bởi ít nhất 3 chữ số, ví dụ `VP001`.
- Không phân biệt chữ hoa/chữ thường khi nhập; `vp003` được chuẩn hóa thành `VP003`.
- Bộ đếm chỉ tăng khi cấp số. Xóa khách không làm giảm bộ đếm.

## 3. Luồng chương trình (mã giả)

```text
Tạo hàng mẫu VP001 đến VP004
Lặp vô hạn:
    In menu
    Nhập lựa chọn
    Nếu lựa chọn = 1:
        In danh sách và số khách
    Nếu lựa chọn = 2:
        Tăng bộ đếm đã cấp
        Tạo mã mới và append vào tail
        In mã mới và số khách phía trước
    Nếu lựa chọn = 3:
        Thử remove_first
        Nếu rỗng: bắt IndexError và in thông báo hàng trống
        Ngược lại: in lời mời khách
    Nếu lựa chọn = 4:
        Nhập mã, chuẩn hóa và kiểm tra định dạng
        Tìm vị trí; in kết quả hoặc thông báo không tìm thấy
    Nếu lựa chọn = 5:
        Nhập mã, chuẩn hóa và kiểm tra định dạng
        Xóa node; in kết quả hoặc thông báo không tìm thấy
    Nếu lựa chọn = 6:
        In thông báo thoát và dừng
    Ngược lại:
        In thông báo lựa chọn không hợp lệ
```

## 4. Sơ đồ head, tail theo thao tác

Ký hiệu: `[VPxxx]` là node; `next` hướng sang phải.

### 4.1. Trạng thái ban đầu

```text
head                                      tail
 |                                          |
 v                                          v
[VP001] -> [VP002] -> [VP003] -> [VP004] -> None
```

### 4.2. Gọi khách tiếp theo (remove_first)

Khách `VP001` được lấy khỏi đầu hàng. `head` chuyển sang `VP002`, `tail` không đổi.

```text
Trước:
head                                      tail
 |                                          |
 v                                          v
[VP001] -> [VP002] -> [VP003] -> [VP004] -> None

Sau:
             head                         tail
              |                             |
              v                             v
             [VP002] -> [VP003] -> [VP004] -> None
```

### 4.3. Lấy số mới VP005 (append)

Nối `tail.next` đến node mới, sau đó cập nhật `tail`.

```text
Trước:
head                         tail
 |                             |
 v                             v
[VP002] -> [VP003] -> [VP004] -> None

Sau:
head                                      tail
 |                                          |
 v                                          v
[VP002] -> [VP003] -> [VP004] -> [VP005] -> None
```

### 4.4. Khách cuối VP005 bỏ về (remove tail)

Tìm node đứng trước tail (`VP004`), đặt `VP004.next = None`, rồi cập nhật `tail = VP004`.

```text
Trước:
head                                      tail
 |                                          |
 v                                          v
[VP002] -> [VP003] -> [VP004] -> [VP005] -> None

Sau:
head                         tail
 |                             |
 v                             v
[VP002] -> [VP003] -> [VP004] -> None
```

Nếu không cập nhật `tail`, lần append sau có thể nối vào node đã bị xóa và làm mất liên kết với hàng hiện tại.

## 5. Bảng trường hợp biên

### 5.1. `remove_first()`

| Trạng thái | Kết quả mong đợi | `head` / `tail` sau thao tác |
|---|---|---|
| Rỗng | Ném `IndexError("danh sách rỗng, không có phần tử để lấy")` | Cả hai vẫn `None` |
| Một node A | Trả về A | Cả hai thành `None` |
| Nhiều node, xóa head A | Trả về A | `head` chuyển sang node kế; `tail` giữ nguyên |
| Gọi đến node cuối | Trả về node cuối | Cả `head` và `tail` thành `None` |

### 5.2. `remove(ticket)`

| Trường hợp | Kết quả mong đợi | Cập nhật con trỏ |
|---|---|---|
| Hàng rỗng | Trả về `False` | Không đổi |
| Một node, mã trùng | Trả về `True` | `head = tail = None` |
| Một node, mã không trùng | Trả về `False` | Không đổi |
| Trúng `head` | Trả về `True` | Dùng `remove_first`, cập nhật head |
| Trúng node giữa | Trả về `True` | Node trước trỏ đến node sau |
| Trúng `tail` | Trả về `True` | Node trước trỏ `None`, tail lùi về node trước |
| Không có mã | Trả về `False` | Không đổi |

## 6. Độ phức tạp Big-O

Gọi `n` là số khách đang chờ.

| Phương thức | Độ phức tạp | Giải thích |
|---|---:|---|
| `append` / `enqueue` | O(1) | Có sẵn tail nên nối node cuối trực tiếp |
| `remove_first` / `dequeue` | O(1) | Chỉ cập nhật head và có thể cập nhật tail |
| `remove` | O(n) | Có thể phải duyệt đến node cần xóa; xóa tail cần tìm node trước |
| `find_position` | O(n) | Duyệt tuần tự từ head |
| `to_text` | O(n) | Duyệt tất cả node để tạo chuỗi |
| `count` | O(1) | Đọc biến size |
| `is_empty` | O(1) | Kiểm tra head |

Bộ nhớ phụ của `append`, `remove_first`, `remove`, `find_position` là O(1), không tính node mới. `to_text` cần O(n) bộ nhớ cho chuỗi kết quả.

## 7. Cách chạy và kiểm tra

Mở terminal tại thư mục chứa 4 file:

```bash
python kiem_tra.py
```

Chạy menu:

```bash
python main.py
```

Kết quả mong đợi: 6 nhóm kiểm tra đều `OK`; chương trình menu không dừng khi hàng rỗng, nhập mã sai, nhập mã không tồn tại hoặc chọn menu sai.
