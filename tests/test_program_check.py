from unittest import mock

from tests.helpers import SafeAITest

import process_scanner
import program_check


def process(pid, path):
    return {"pid": pid, "name": path.split("\\")[-1], "path": path,
            "connections": 1}


class ProgramTest(SafeAITest):

    def check(self, processes, signatures):
        self.patch(mock.patch("windows_tools.is_windows", return_value=True))
        self.patch(mock.patch(
            "process_scanner.get_process_information", return_value=processes))
        self.patch(mock.patch("windows_tools.query", return_value=[
            {"path": path, "status": status, "signer": "Maker"}
            for path, status in signatures.items()]))

        return program_check.check_programs()

    def test_riskiest_first_and_grouped(self):
        temp = r"C:\Users\a\AppData\Local\Temp\a.exe"
        downloads = r"C:\Users\a\Downloads\b.exe"
        windows = r"C:\Windows\System32\c.exe"

        result = self.check(
            [process(1, downloads), process(2, temp), process(3, temp),
             process(4, windows), process(5, "Unknown")],
            {temp: "NotSigned", downloads: "NotSigned", windows: "Valid"})

        self.assertEqual(result["status"], "problem")
        self.assertEqual(
            [item["path"] for item in result["items"]], [temp, downloads])
        self.assertEqual(result["items"][0]["pids"], [2, 3])
        self.assertEqual(result["items"][0]["connections"], 2)
        self.assertEqual(result["not_checked"], 1)

    def test_nothing_unusual(self):
        path = r"C:\Program Files\App\app.exe"
        result = self.check([process(1, path)], {path: "Valid"})
        self.assertEqual(result["status"], "ok")

    def test_windows_parts_without_a_file_have_no_path(self):
        path = r"C:\Windows\explorer.exe"
        self.assertEqual(process_scanner.get_path(path), path)

        for executable in ("Registry", "MemCompression", "", None):
            self.assertEqual(process_scanner.get_path(executable), "Unknown")
