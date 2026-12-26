from unittest import mock

from tests.helpers import SafeAITest

import change_log
import firewall_check
from windows_tools import NotApprovedError, WindowsToolError


def profiles(*disabled):
    return [
        {"name": name, "enabled": name not in disabled}
        for name in firewall_check.PROFILES
    ]


class FirewallTest(SafeAITest):

    def setUp(self):
        super().setUp()
        self.patch(mock.patch("windows_tools.is_windows", return_value=True))
        self.query = self.patch(mock.patch("windows_tools.query"))
        self.run_admin = self.patch(
            mock.patch("windows_tools.run_as_administrator", return_value=0))

    def test_statuses(self):
        cases = [
            ([profiles()], "ok", []),
            ([profiles("Public"), []], "problem", ["Public"]),
            ([profiles("Public"), ["Other"]], "review", ["Other"]),
            ([[]], "unknown", []),
            (WindowsToolError("broken"), "unknown", []),
        ]

        for answers, status, items in cases:
            with self.subTest(status=status):
                self.query.side_effect = answers
                result = firewall_check.check_firewall()
                self.assertEqual(result["status"], status)
                self.assertEqual(result["items"], items)

    def test_turn_on_and_undo(self):
        self.query.side_effect = [profiles()]
        firewall_check.turn_on_firewall(["Public"])
        change = change_log.load_changes()[0]

        self.query.side_effect = [profiles("Public")]
        firewall_check.undo_firewall(change)

        self.assertEqual(
            self.run_admin.call_args.args[1],
            {"profiles": ["Public"], "enabled": "False"})
        self.assertEqual(change_log.load_changes(), [])

    def test_refused_permission_leaves_nothing_to_undo(self):
        self.run_admin.side_effect = NotApprovedError()

        with self.assertRaises(NotApprovedError):
            firewall_check.turn_on_firewall(["Public"])

        self.assertEqual(change_log.load_changes(), [])

    def test_reports_a_change_that_did_not_work(self):
        self.query.side_effect = [profiles("Public")]

        with self.assertRaises(WindowsToolError):
            firewall_check.turn_on_firewall(["Public"])
