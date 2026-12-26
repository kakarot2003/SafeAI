"""
Runs against real Windows.

The tests that change settings only run when SAFEAI_CHANGE_SETTINGS=1. They
are meant for the throwaway computers used by GitHub Actions, not your own.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

import tests.helpers  # noqa: F401  (makes the backend importable)

import antivirus_check
import app_check
import change_log
import disk_check
import encryption_check
import firewall_check
import program_check
import remote_access_check
import startup_check
import update_check
import windows_tools

ON_WINDOWS = sys.platform == "win32"
MAY_CHANGE = os.environ.get("SAFEAI_CHANGE_SETTINGS") == "1"
SYSTEM32 = os.path.join(os.environ.get("SystemRoot", ""), "System32")


@unittest.skipUnless(ON_WINDOWS, "needs Windows")
class ReadOnlyTest(unittest.TestCase):

    def test_data_survives_the_trip_to_powershell(self):
        names = ["O'Brien", "$(calc)", "‘; calc ’", "हिन्दी", 'a"b`n']
        self.assertEqual(windows_tools.query("$data", names), names)

    def test_checks_get_an_answer(self):
        for check in (antivirus_check.check_antivirus,
                      firewall_check.check_firewall,
                      remote_access_check.check_remote_access,
                      app_check.check_apps,
                      disk_check.check_disk,
                      update_check.check_updates,
                      startup_check.check_startup,
                      program_check.check_programs):
            with self.subTest(check=check.__name__):
                started = time.time()
                result = check()
                print(f"\n{check.__name__}: {result['status']}, "
                      f"{len(result['items'])} items, "
                      f"{time.time() - started:.1f} s")
                self.assertNotEqual(result["status"], "unknown")

    def test_encryption(self):
        # Windows Server may not have BitLocker, so "unknown" is allowed.
        answer = windows_tools.query(encryption_check.READ_PROTECTION)
        print(f"\nencryption: {answer}")
        self.assertIn(
            encryption_check.check_encryption()["status"],
            ("ok", "problem", "review", "unknown"))

    def test_largest_folders(self):
        folders = disk_check.get_largest_folders()
        print(f"\nlargest folder: {folders[0]}")
        self.assertGreater(folders[0]["size"], 0)

    def test_signatures(self):
        signed = os.path.join(SYSTEM32, "notepad.exe")

        with tempfile.TemporaryDirectory() as folder:
            unsigned = os.path.join(folder, "it's [1].exe")
            with open(unsigned, "wb") as file:
                file.write(b"MZ not a real program")

            result = program_check.get_signatures([signed, unsigned])

        self.assertEqual(result[signed]["status"], "Valid")
        self.assertIn("Microsoft", result[signed]["signer"])
        self.assertNotEqual(result[unsigned]["status"], "Valid")


@unittest.skipUnless(ON_WINDOWS and MAY_CHANGE, "changes Windows settings")
class ChangeSettingsTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patcher = mock.patch.dict(os.environ, {"LOCALAPPDATA": folder.name})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_firewall_on_and_undo(self):
        before = firewall_check.get_disabled_profiles()

        def restore():
            for name in firewall_check.PROFILES:
                firewall_check.set_profiles([name], name not in before)

        self.addCleanup(restore)

        firewall_check.set_profiles(["Public"], False)
        self.assertIn("Public", firewall_check.check_firewall()["items"])

        firewall_check.turn_on_firewall(["Public"])
        self.assertNotIn("Public", firewall_check.get_disabled_profiles())

        firewall_check.undo_firewall(change_log.load_changes()[0])
        self.assertIn("Public", firewall_check.get_disabled_profiles())

    def test_remote_desktop_off_and_undo(self):
        before = remote_access_check.is_remote_desktop_on()
        self.addCleanup(remote_access_check.set_remote_desktop, before)

        remote_access_check.set_remote_desktop(True)
        self.assertTrue(
            remote_access_check.check_remote_access()["remote_desktop"])

        remote_access_check.turn_off_remote_desktop()
        self.assertFalse(remote_access_check.is_remote_desktop_on())

        remote_access_check.undo_remote_desktop(change_log.load_changes()[0])
        self.assertTrue(remote_access_check.is_remote_desktop_on())

    def test_startup_off_and_undo(self):
        for source in ("user_run", "machine_run"):
            with self.subTest(source=source):
                scope, key, _ = startup_check.REGISTRY_SOURCES[source]
                name = f"SafeAI test ' {source}"
                hive = {"user": "HKCU", "machine": "HKLM"}[scope]

                subprocess.run(
                    ["reg", "add", f"{hive}\\{key}", "/v", name,
                     "/d", "notepad.exe", "/f"], check=True)
                self.addCleanup(
                    subprocess.run,
                    ["reg", "delete", f"{hive}\\{key}", "/v", name, "/f"])

                def find():
                    return [item for item in
                            startup_check.check_startup()["items"]
                            if item["name"] == name]

                startup_check.turn_off_startup(find()[0])
                self.assertEqual(find(), [])

                startup_check.undo_startup(change_log.load_changes()[0])
                self.assertEqual(len(find()), 1)

    def test_program_in_temp_is_found_and_scanned(self):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        path = os.path.join(folder, "Temp", "svchost.exe")
        os.mkdir(os.path.dirname(path))
        shutil.copy(os.path.join(SYSTEM32, "ping.exe"), path)

        process = subprocess.Popen(
            [path, "-n", "120", "127.0.0.1"], stdout=subprocess.DEVNULL)

        try:
            result = program_check.check_programs()
        finally:
            process.kill()
            process.wait()

        found = [i for i in result["items"] if process.pid in i["pids"]]
        self.assertEqual(result["status"], "problem")
        self.assertEqual(found[0]["risk"], "HIGH")
        self.assertIn("copies_windows_name", found[0]["reasons"])

        answer = program_check.scan_with_defender(path)
        print(f"\nDefender answer: {answer}")
        self.assertIn(answer, ("clean", "attention", "unavailable"))
