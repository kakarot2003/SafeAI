import os
import tempfile
import time
from collections import namedtuple
from unittest import mock

from tests.helpers import SafeAITest

import disk_check
from disk_check import GIGABYTE

Usage = namedtuple("Usage", "free total")


class DiskTest(SafeAITest):

    def test_nearly_full(self):
        cases = [
            (5, 100, True), (20, 500, True), (20, 100, False),
            (60, 2000, False), (9, 64, True),
        ]

        for free, total, expected in cases:
            with self.subTest(free=free, total=total):
                self.assertEqual(disk_check.is_nearly_full(
                    free * GIGABYTE, total * GIGABYTE), expected)

    def test_folder_size(self):
        with tempfile.TemporaryDirectory() as folder:
            os.mkdir(os.path.join(folder, "inside"))
            for name in ("a", os.path.join("inside", "b")):
                with open(os.path.join(folder, name), "wb") as file:
                    file.write(bytes(100))

            now = time.monotonic()
            self.assertEqual(
                disk_check.get_folder_size(folder, now + 60), (200, True))
            self.assertEqual(
                disk_check.get_folder_size(folder, now - 1), (0, False))

    def test_measures_folders_only_when_nearly_full(self):
        self.patch(mock.patch("windows_tools.is_windows", return_value=True))
        usage = self.patch(mock.patch("psutil.disk_usage"))
        measure = self.patch(mock.patch(
            "disk_check.get_largest_folders", return_value=["folder"]))

        usage.return_value = Usage(100 * GIGABYTE, 500 * GIGABYTE)
        self.assertEqual(disk_check.check_disk()["status"], "ok")
        measure.assert_not_called()

        usage.return_value = Usage(GIGABYTE, 500 * GIGABYTE)
        self.assertEqual(disk_check.check_disk()["status"], "problem")
        measure.assert_called_once()
