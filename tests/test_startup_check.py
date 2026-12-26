from unittest import mock

from tests.helpers import SafeAITest

import change_log
import startup_check
from windows_tools import WindowsToolError


class StartupTest(SafeAITest):

    def setUp(self):
        super().setUp()
        self.registry = {}
        self.patch(mock.patch("windows_tools.is_windows", return_value=True))
        self.patch(mock.patch("startup_check.list_folder", return_value={}))
        self.patch(mock.patch(
            "windows_tools.read_registry_values",
            side_effect=lambda *key: dict(self.registry.get(key, {}))))
        self.write = self.patch(mock.patch(
            "windows_tools.write_registry_bytes", side_effect=self.save))

        self.run_key = startup_check.REGISTRY_SOURCES["user_run"][:2]
        self.switch_key = startup_check.get_switch("user_run")
        self.registry[self.run_key] = {
            "Chat": "chat.exe", "Music": "music.exe",
            "SecurityHealth": "SecurityHealthSystray.exe",
        }
        self.registry[self.switch_key] = {
            "Chat": bytes([2]) + bytes(11), "Music": bytes([3]) + bytes(11),
        }

    def save(self, scope, key, name, value):
        values = self.registry.setdefault((scope, key), {})
        values.pop(name, None)
        if value is not None:
            values[name] = value

    def names(self):
        return [i["name"] for i in startup_check.check_startup()["items"]]

    def test_lists_only_programs_that_are_on(self):
        self.assertEqual(self.names(), ["Chat"])

    def test_turn_off_and_undo_restores_the_switch(self):
        for before in (bytes([2]) + bytes(11), None):
            with self.subTest(before=before):
                self.save(*self.switch_key, "Chat", before)

                item = startup_check.check_startup()["items"][0]
                startup_check.turn_off_startup(item)
                self.assertEqual(self.names(), [])
                self.assertEqual(
                    len(self.registry[self.switch_key]["Chat"]), 12)

                startup_check.undo_startup(change_log.load_changes()[0])
                self.assertEqual(
                    self.registry[self.switch_key].get("Chat"), before)
                self.assertEqual(change_log.load_changes(), [])

    def test_failed_change_leaves_nothing_to_undo(self):
        self.write.side_effect = WindowsToolError("denied")

        with self.assertRaises(WindowsToolError):
            startup_check.turn_off_startup(
                {"source": "user_run", "name": "Chat"})

        self.assertEqual(change_log.load_changes(), [])
