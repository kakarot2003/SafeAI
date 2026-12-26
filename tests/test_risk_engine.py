from tests.helpers import SafeAITest

from risk_engine import calculate_risk


class RiskEngineTest(SafeAITest):

    def rate(self, path, **details):
        return calculate_risk({"path": path, **details})

    def test_locations(self):
        cases = {
            r"C:\Windows\System32\notepad.exe": ("LOW", "windows_folder"),
            r"\\?\C:\Windows\System32\a.exe": ("LOW", "windows_folder"),
            r"C:\Program Files\App\app.exe": ("LOW", "program_files"),
            r"C:\Program Files (x86)\App\a.exe": ("LOW", "program_files"),
            r"C:\Users\a\AppData\Local\Temp\a.exe": ("HIGH", "temp_folder"),
            r"C:\Windows\Temp\a.exe": ("HIGH", "temp_folder"),
            r"C:\Users\a\Downloads\a.exe": ("MEDIUM", "downloads_folder"),
            r"C:\Users\a\templates\a.exe": ("MEDIUM", "other_folder"),
            "Unknown": ("MEDIUM", "path_unavailable"),
            "": ("MEDIUM", "path_unavailable"),
        }

        for path, (risk, reason) in cases.items():
            with self.subTest(path=path):
                result = self.rate(path)
                self.assertEqual(result["risk"], risk)
                self.assertEqual(result["reasons"], [reason])

    def test_lookalike_folders_are_not_trusted(self):
        for path in (
            r"C:\Users\a\Temp\windows\system32\a.exe",
            r"C:\Temp\Program Files\a.exe",
            r"C:\Program Files\..\Temp\a.exe",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.rate(path)["risk"], "HIGH")

        self.assertNotEqual(self.rate(r"C:\Windows2\a.exe")["risk"], "LOW")

    def test_signature_changes_the_score(self):
        path = r"C:\Users\a\AppData\Local\App\app.exe"

        self.assertEqual(self.rate(path, signature="Valid")["risk"], "LOW")
        self.assertEqual(self.rate(path, signature="NotSigned")["score"], 60)

        changed = self.rate(
            r"C:\Program Files\App\a.exe", signature="HashMismatch")
        self.assertEqual(changed["risk"], "HIGH")
        self.assertIn("signature_broken", changed["reasons"])

    def test_copied_windows_name(self):
        copied = self.rate(
            r"C:\Users\a\svchost.exe", name="svchost.exe", signature="Valid")
        real = self.rate(
            r"C:\Windows\System32\svchost.exe", name="svchost.exe")
        hidden = self.rate("Unknown", name="csrss.exe")

        self.assertEqual(copied["risk"], "HIGH")
        self.assertEqual(real["risk"], "LOW")
        self.assertEqual(hidden["risk"], "MEDIUM")
