"""Menu CLI quản lý hàng chờ nhận hàng Viettel Post."""

import re

from hang_cho import WaitingLine, make_line


def normalize_ticket(ticket):
    """Chuẩn hóa mã số: chấp nhận vp003 và VP003."""
    return ticket.strip().upper()


def is_valid_ticket(ticket):
    """Mã gồm VP và ít nhất ba chữ số."""
    return re.fullmatch(r"VP\d{3,}", ticket) is not None


def show_menu():
    """In menu chính."""
    print("===== VIETTEL POST - HÀNG CHỜ NHẬN HÀNG =====")
    print("1. Xem hàng chờ")
    print("2. Lấy số")
    print("3. Gọi khách tiếp theo")
    print("4. Tra vị trí")
    print("5. Khách bỏ về")
    print("6. Thoát")


def run():
    """Chạy chương trình menu."""
    line = make_line()

    while True:
        show_menu()

        try:
            choice = input("Chọn chức năng (1-6): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nĐã thoát chương trình.")
            break

        if choice == "1":
            print(line.to_text())
            print(f"Đang chờ: {line.count()} khách")

        elif choice == "2":
            line.issued_count += 1
            ticket = f"VP{line.issued_count:03d}"
            people_ahead = line.count()
            line.append(ticket)
            print(
                f"Đã cấp số {ticket}. "
                f"Phía trước có {people_ahead} khách."
            )

        elif choice == "3":
            try:
                ticket = line.remove_first()
                print(f"Mời khách số {ticket} đến quầy.")
            except IndexError:
                print("Không còn khách trong hàng chờ.")

        elif choice == "4":
            try:
                raw_ticket = input("Nhập số thứ tự cần tra: ")
            except (EOFError, KeyboardInterrupt):
                print("\nĐã hủy thao tác.")
                continue

            ticket = normalize_ticket(raw_ticket)

            if not is_valid_ticket(ticket):
                print("Mã số thứ tự không hợp lệ.")
                continue

            position = line.find_position(ticket)

            if position is None:
                print(f"Không tìm thấy số thứ tự {ticket} trong hàng chờ.")
            else:
                ahead = position - 1
                print(
                    f"{ticket} đang ở vị trí {position}, "
                    f"còn {ahead} khách phía trước."
                )

        elif choice == "5":
            try:
                raw_ticket = input("Nhập số thứ tự khách bỏ về: ")
            except (EOFError, KeyboardInterrupt):
                print("\nĐã hủy thao tác.")
                continue

            ticket = normalize_ticket(raw_ticket)

            if not is_valid_ticket(ticket):
                print("Mã số thứ tự không hợp lệ.")
                continue

            if line.remove(ticket):
                print(f"Đã xóa khách số {ticket} khỏi hàng chờ.")
            else:
                print(f"Không tìm thấy số thứ tự {ticket} trong hàng chờ.")

        elif choice == "6":
            print("Đã thoát chương trình.")
            break

        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 6.")


if __name__ == "__main__":
    run()
