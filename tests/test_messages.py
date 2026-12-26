import re

from tests.helpers import SafeAITest

import app
import messages
import risk_engine


class MessagesTest(SafeAITest):

    def test_every_check_has_its_texts(self):
        statuses = {
            "firewall": ["ok", "problem", "review", "unknown"],
            "startup": ["ok", "review", "unknown"],
            "antivirus": ["ok", "problem", "review", "unknown",
                          "off", "outdated"],
            "updates": ["ok", "problem", "unknown"],
            "remote": ["ok", "review", "unknown"],
            "disk": ["ok", "problem", "unknown"],
            "apps": ["ok", "review", "unknown"],
            "encryption": ["ok", "problem", "review", "unknown"],
            "popups": [*app.BROWSERS, "other_steps"] + [
                f"{browser}_steps" for browser in app.BROWSERS],
            "programs": ["ok", "problem", "review", "unknown"],
        }

        for check, names in statuses.items():
            for name in names + ["title", "lesson", "ask"]:
                self.assertTrue(messages.get_text(f"{check}.{name}"))

    def test_every_rule_and_app_text_exists(self):
        texts = messages.load_language("en")

        with open(risk_engine.__file__, encoding="utf-8") as file:
            rules = re.findall(
                r'"((?:signature|copies|path)_[a-z_]+|[a-z_]+_folder'
                r'|program_files)"', file.read())

        self.assertGreater(len(rules), 8)
        for rule in rules:
            self.assertIn(f"reason.{rule}", texts)

        with open(app.__file__, encoding="utf-8") as file:
            keys = re.findall(r'get_text\(\s*"([a-z_.]+)"', file.read())

        for key in keys:
            self.assertIn(key, texts)

    def test_missing_translation_falls_back_to_english(self):
        messages.load_language.cache_clear()
        self.addCleanup(messages.load_language.cache_clear)
        english = messages.load_language("en")
        original = messages.load_language

        def load(language):
            return {} if language == "hi" else original(language)

        messages.load_language = load
        self.addCleanup(setattr, messages, "load_language", original)

        self.assertEqual(
            messages.get_text("firewall.ok", "hi"), english["firewall.ok"])
