import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "security-center.py"
spec = importlib.util.spec_from_file_location("security_center", SCRIPT)
security_center = importlib.util.module_from_spec(spec)
spec.loader.exec_module(security_center)


class ParseAurboTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.home = Path(self.temp.name)
        self.report_path = self.home / ".local" / "state" / "aurbocop" / "latest.json"
        self.report_path.parent.mkdir(parents=True)
        self.report = {
            "action": "block",
            "complete": False,
            "outcome": "unresolved",
            "scanned_at": "2026-12-18T00:00:00Z",
            "packages": [
                {
                    "target": "demo-bin",
                    "action": "block",
                    "complete": False,
                    "findings": [
                        {"code": "checksum_mismatch", "effective_action": "block", "message": "mismatch", "file": "PKGBUILD", "line": 12},
                        {"code": "source_endorsed", "effective_action": "warn", "message": "endorsed"},
                    ],
                },
                {
                    "target": "clean-bin",
                    "action": "allow",
                    "complete": True,
                    "findings": [],
                },
            ],
        }
        self.report_path.write_text(json.dumps(self.report))

    def tearDown(self):
        self.temp.cleanup()

    def test_reads_the_latest_report_and_counts_packages(self):
        with mock.patch.object(security_center, "HOME", self.home), \
             mock.patch.object(security_center, "aurbo_installed", return_value=True), \
             mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("XDG_STATE_HOME", None)
            result = security_center.parse_aurbo({"aurbo": set()})
        self.assertTrue(result["installed"])
        self.assertTrue(result["reportAvailable"])
        self.assertEqual(result["counts"], {"allow": 1, "warn": 0, "review": 0, "block": 1})
        self.assertEqual(result["incompleteCount"], 1)
        self.assertEqual(result["score"], 5)
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(len(result["packages"]), 1)
        self.assertEqual(result["packages"][0]["package"], "demo-bin")
        self.assertEqual(result["packages"][0]["findings"][0]["code"], "checksum_mismatch")

    def test_respects_ignored_packages(self):
        with mock.patch.object(security_center, "HOME", self.home), \
             mock.patch.object(security_center, "aurbo_installed", return_value=True), \
             mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("XDG_STATE_HOME", None)
            result = security_center.parse_aurbo({"aurbo": {"demo-bin"}})
        self.assertEqual(result["packages"], [])

    def test_reports_a_missing_tool(self):
        self.report_path.unlink()
        with mock.patch.object(security_center, "HOME", self.home), \
             mock.patch.object(security_center, "aurbo_installed", return_value=False), \
             mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("XDG_STATE_HOME", None)
            result = security_center.parse_aurbo({"aurbo": set()})
        self.assertFalse(result["installed"])
        self.assertFalse(result["reportAvailable"])
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["status"], "not installed")


if __name__ == "__main__":
    unittest.main()
