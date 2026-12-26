import io
from contextlib import redirect_stdout
from unittest import mock

from tests.helpers import SafeAITest

import app


class AppScreensTest(SafeAITest):
    """Shows every screen with something wrong, and answers the questions."""

    def show(self, screen, *arguments, answers=()):
        self.patch(mock.patch("builtins.input", side_effect=list(answers)))
        self.settings = self.patch(
            mock.patch("windows_tools.open_settings"))
        output = io.StringIO()

        with redirect_stdout(output):
            screen(*arguments)

        return output.getvalue()

    def test_guided_fixes_open_the_right_page(self):
        cases = [
            (app.show_antivirus, "windowsdefender",
             {"check": "antivirus", "status": "problem", "items": ["off"]}),
            (app.show_updates, "windowsupdate",
             {"check": "updates", "status": "problem", "restart": True,
              "items": ["Update"] * 7}),
            (app.show_apps, "appsfeatures",
             {"check": "apps", "status": "review", "items": [
                 {"name": "App", "publisher": "", "installed": None}] * 16}),
            (app.show_disk, "storagesense",
             {"check": "disk", "status": "problem", "free": 1, "total": 2,
              "items": [{"name": "Downloads", "size": 1, "finished": False}]}),
            (app.show_encryption, "deviceencryption",
             {"check": "encryption", "status": "problem", "items": []}),
        ]

        for screen, page, result in cases:
            with self.subTest(page=page):
                self.show(screen, result, True, answers=["y"])
                self.settings.assert_called_once_with(page)

                # Nothing is asked in scan-only mode.
                self.show(screen, result, False)
                self.settings.assert_not_called()

    def test_popup_steps_match_the_browser(self):
        for number, name in (("1", "Chrome"), ("2", "Edge"), ("3", "Firefox")):
            text = self.show(app.show_popups, answers=["y", number])
            self.assertIn(f"In {name}:", text)

        text = self.show(app.show_popups, answers=["y", ""])
        self.assertIn("In your browser", text)

    def test_hidden_characters_are_removed(self):
        self.assertEqual(app.clean("a\x1b[2Jb\u202e"), "a?[2Jb?")
