"""Shared test setup."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))


class SafeAITest(unittest.TestCase):
    """Uses fixed Windows folders and a temporary change log."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)

        self.patch(mock.patch.dict(os.environ, {
            "SystemRoot": r"C:\Windows",
            "ProgramFiles": r"C:\Program Files",
            "ProgramFiles(x86)": r"C:\Program Files (x86)",
            "ProgramW6432": r"C:\Program Files",
            "LOCALAPPDATA": folder.name,
        }))

    def patch(self, patcher):
        """Start a patch that ends with the test."""

        self.addCleanup(patcher.stop)

        return patcher.start()
