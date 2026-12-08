"""Bộ kiểm tra 6 nhóm yêu cầu cho Viettel Post Waiting Line CLI."""

import os
import subprocess
import sys
import unittest

from hang_cho import WaitingLine, make_line


class TestWaitingLine(unittest.TestCase):

    def test_01_make_line_and_display(self):
        line = make_line()
        self.assertEqual(
            line.to_text(),
            "VP001 -> VP002 -> VP003 -> VP004 -> None"
        )
        self.assertEqual(line.count(), 4)
        self.assertEqual(line.head.ticket, "VP001")
        self.assertEqual(line.tail.ticket, "VP004")

    def test_02_append_and_unique_ticket_counter(self):
        line = make_line()
        line.issued_count += 1
        line.append(f"VP{line.issued_count:03d}")
        self.assertEqual(line.tail.ticket, "VP005")
        self.assertEqual(line.count(), 5)
        self.assertEqual(line.find_position("VP005"), 5)

    def test_03_remove_first_and_empty_line(self):
        line = make_line()
        self.assertEqual(line.remove_first(), "VP001")
        self.assertEqual(line.head.ticket, "VP002")

        line.remove_first()
        line.remove_first()
        line.remove_first()

        self.assertIsNone(line.head)
        self.assertIsNone(line.tail)
        self.assertEqual(line.count(), 0)

        with self.assertRaisesRegex(
            IndexError,
            "danh sách rỗng, không có phần tử để lấy"
        ):
            line.remove_first()

        line.append("VP005")
        self.assertIs(line.head, line.tail)
        self.assertEqual(line.remove_first(), "VP005")
        self.assertIsNone(line.head)
        self.assertIsNone(line.tail)

    def test_04_find_position_and_remove_head_middle_tail(self):
        line = make_line()
        self.assertEqual(line.find_position("VP003"), 3)
        self.assertIsNone(line.find_position("VP999"))

        self.assertTrue(line.remove("VP001"))
        self.assertEqual(line.head.ticket, "VP002")

        self.assertTrue(line.remove("VP003"))
        self.assertEqual(line.to_text(), "VP002 -> VP004 -> None")

        self.assertTrue(line.remove("VP004"))
        self.assertIs(line.head, line.tail)
        self.assertEqual(line.tail.ticket, "VP002")

        self.assertFalse(line.remove("VP999"))
        self.assertEqual(line.count(), 1)

    def test_05_remove_tail_then_append(self):
        line = make_line()
        self.assertTrue(line.remove("VP004"))
        self.assertEqual(line.tail.ticket, "VP003")

        line.append("VP005")
        self.assertEqual(
            line.to_text(),
            "VP001 -> VP002 -> VP003 -> VP005 -> None"
        )
        self.assertEqual(line.tail.ticket, "VP005")

        only = WaitingLine()
        only.append("VP001")
        self.assertTrue(only.remove("VP001"))
        self.assertIsNone(only.head)
        self.assertIsNone(only.tail)
        only.append("VP002")
        self.assertEqual(only.to_text(), "VP002 -> None")

    def test_06_cli_with_valid_and_invalid_inputs(self):
        folder = os.path.dirname(os.path.abspath(__file__))
        main_path = os.path.join(folder, "main.py")
        user_input = "\n".join([
            "1",          # xem hàng chờ
            "3",          # gọi VP001
            "2",          # cấp VP005
            "4", "vp003", # tra mã thường
            "4", "abc",   # mã sai định dạng
            "4", "VP999", # không tồn tại
            "5", "VP005", # bỏ về ở tail
            "2",          # cấp tiếp VP006
            "9",          # menu sai
            "6"           # thoát
        ]) + "\n"

        result = subprocess.run(
            [sys.executable, main_path],
            input=user_input,
            text=True,
            capture_output=True,
            timeout=5
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(
            "VP001 -> VP002 -> VP003 -> VP004 -> None",
            result.stdout
        )
        self.assertIn("Đang chờ: 4 khách", result.stdout)
        self.assertIn("Mời khách số VP001 đến quầy.", result.stdout)
        self.assertIn(
            "Đã cấp số VP005. Phía trước có 3 khách.",
            result.stdout
        )
        self.assertIn(
            "VP003 đang ở vị trí 2, còn 1 khách phía trước.",
            result.stdout
        )
        self.assertIn("Mã số thứ tự không hợp lệ.", result.stdout)
        self.assertIn(
            "Không tìm thấy số thứ tự VP999 trong hàng chờ.",
            result.stdout
        )
        self.assertIn(
            "Đã xóa khách số VP005 khỏi hàng chờ.",
            result.stdout
        )
        self.assertIn(
            "Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 6.",
            result.stdout
        )
        self.assertIn("Đã thoát chương trình.", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
