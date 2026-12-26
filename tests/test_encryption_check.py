from unittest import mock

from tests.helpers import SafeAITest

import encryption_check
from windows_tools import WindowsToolError


class EncryptionTest(SafeAITest):

    def test_statuses(self):
        self.patch(mock.patch("windows_tools.is_windows", return_value=True))
        query = self.patch(mock.patch("windows_tools.query"))

        cases = [
            ([1], "ok"), ([2], "problem"), ([3], "ok"), ([5], "review"),
            ([None], "unknown"), ([], "unknown"),
            (WindowsToolError("failed"), "unknown"),
        ]

        for answer, status in cases:
            with self.subTest(answer=answer):
                query.side_effect = [answer]
                self.assertEqual(
                    encryption_check.check_encryption()["status"], status)
