from unittest import mock

from tests.helpers import SafeAITest

import update_check
from windows_tools import WindowsToolError


class UpdateTest(SafeAITest):

    def test_statuses(self):
        failed = WindowsToolError("offline")

        cases = [
            ([[False], []], "ok"),
            ([[False], ["Update"]], "problem"),
            ([[True], []], "problem"),
            ([[True], failed], "problem"),
            ([[False], failed], "unknown"),
            ([failed], "unknown"),
        ]

        self.patch(mock.patch("windows_tools.is_windows", return_value=True))
        query = self.patch(mock.patch("windows_tools.query"))

        for answers, status in cases:
            with self.subTest(answers=answers):
                query.side_effect = answers
                self.assertEqual(
                    update_check.check_updates()["status"], status)
