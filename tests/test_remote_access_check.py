from unittest import mock

from tests.helpers import SafeAITest

import change_log
import remote_access_check as remote
from windows_tools import NotApprovedError, WindowsToolError


class RemoteAccessTest(SafeAITest):

    def setUp(self):
        super().setUp()
        self.registry = {remote.REMOTE_DESKTOP: {remote.SWITCH: 0}}
        self.patch(mock.patch("windows_tools.is_windows", return_value=True))
        self.patch(mock.patch(
            "windows_tools.read_registry_values",
            side_effect=lambda _, key: self.registry.get(key, {})))
        self.patch(mock.patch(
            "remote_access_check.get_app_names", return_value=["AnyDesk.exe"]))
        self.run_admin = self.patch(mock.patch(
            "windows_tools.run_as_administrator", side_effect=self.save))

    def save(self, _, value):
        self.registry[remote.REMOTE_DESKTOP] = {remote.SWITCH: value}

    def test_finds_apps_by_installed_or_file_name(self):
        names = ["TeamViewer 15", "aa_v3.exe", "Notepad", "Canvas Editor"]
        self.assertEqual(
            remote.find_remote_apps(names), ["Ammyy Admin", "TeamViewer"])

    def test_policy_wins(self):
        self.registry[remote.REMOTE_DESKTOP_POLICY] = {remote.SWITCH: 1}
        self.assertFalse(remote.is_remote_desktop_on())

    def test_missing_setting_means_off(self):
        self.registry.clear()
        self.assertFalse(remote.is_remote_desktop_on())

    def test_turn_off_and_undo(self):
        result = remote.check_remote_access()
        self.assertEqual(result["status"], "review")
        self.assertTrue(result["remote_desktop"])
        self.assertEqual(result["items"], ["AnyDesk"])

        remote.turn_off_remote_desktop()
        self.assertFalse(remote.is_remote_desktop_on())

        remote.undo_remote_desktop(change_log.load_changes()[0])
        self.assertTrue(remote.is_remote_desktop_on())
        self.assertEqual(change_log.load_changes(), [])

    def test_refused_permission_leaves_nothing_to_undo(self):
        self.run_admin.side_effect = NotApprovedError()

        with self.assertRaises(NotApprovedError):
            remote.turn_off_remote_desktop()

        self.assertEqual(change_log.load_changes(), [])

    def test_policy_that_blocks_the_change_is_reported(self):
        self.registry[remote.REMOTE_DESKTOP_POLICY] = {remote.SWITCH: 0}

        with self.assertRaises(WindowsToolError):
            remote.turn_off_remote_desktop()
