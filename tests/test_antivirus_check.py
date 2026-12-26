from unittest import mock

from tests.helpers import SafeAITest

import antivirus_check
from windows_tools import WindowsToolError


class AntivirusTest(SafeAITest):

    def test_statuses(self):
        on = {"enabled": True, "age": 1}
        old = {"enabled": True, "age": 8}
        off = {"enabled": False, "age": 1}
        missing = WindowsToolError("not installed")
        defender = "Windows Defender"

        cases = [
            ([[on]], "ok", []),
            ([[old]], "problem", ["outdated"]),
            ([[off], [defender]], "problem", ["off"]),
            ([[off], [defender, "Other"]], "review", ["Other"]),
            ([missing, ["Other"]], "review", ["Other"]),
            ([missing, []], "unknown", []),
        ]

        self.patch(mock.patch("windows_tools.is_windows", return_value=True))
        query = self.patch(mock.patch("windows_tools.query"))

        for answers, status, items in cases:
            with self.subTest(answers=answers):
                query.side_effect = answers
                result = antivirus_check.check_antivirus()
                self.assertEqual(result["status"], status)
                self.assertEqual(result["items"], items)
