from datetime import date
from unittest import mock

from tests.helpers import SafeAITest

import installed_apps
from app_check import select_apps


def app(name, publisher="Maker", install_date="", hidden=False):
    return {"name": name, "publisher": publisher,
            "install_date": install_date, "hidden": hidden}


class AppTest(SafeAITest):

    def test_selects_recent_or_unnamed_makers_newest_first(self):
        items = select_apps([
            app("Old", install_date="20250101"),
            app("Recent", install_date="20261201"),
            app("Newest", install_date="20261225"),
            app("Newest", install_date="20261225"),
            app("No maker", publisher=""),
            app("Bad date", install_date="12/25/2026"),
            app("Part of Windows", publisher="", hidden=True),
        ], date(2026, 12, 26))

        self.assertEqual(
            [item["name"] for item in items], ["Newest", "Recent", "No maker"])

    def test_reads_the_registry(self):
        shown = {"DisplayName": "App", "UninstallString": "remove.exe"}
        values = [shown, {}, {**shown, "SystemComponent": 1}]
        self.patch(mock.patch(
            "windows_tools.read_registry_subkeys",
            side_effect=[values, [], []]))

        apps = installed_apps.get_installed_apps()
        self.assertEqual([item["hidden"] for item in apps], [False, True])
