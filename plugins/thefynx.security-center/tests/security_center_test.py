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
        # The tests never read the report of the machine.
        self.system_report = self.home / "var" / "latest.json"
        patcher = mock.patch.object(security_center, "AURBO_SYSTEM_REPORT", self.system_report)
        patcher.start()
        self.addCleanup(patcher.stop)

    def parse(self, exceptions=None):
        with mock.patch.object(security_center, "HOME", self.home), \
             mock.patch.object(security_center, "aurbo_installed", return_value=True), \
             mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("XDG_STATE_HOME", None)
            return security_center.parse_aurbo({"aurbo": exceptions or set()})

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
        self.assertEqual(result["counts"], {"allow": 1, "warn": 0, "concern": 0, "block": 1})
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

    def test_lists_grade_c_and_worse_with_the_worst_first(self):
        """The card shows what needs an answer, and reads the grade of the report."""
        def package(name, action, grade, sentence=""):
            return {"target": name, "action": action, "complete": True, "findings": [],
                    "card": {"grade": grade, "sentence": sentence, "statuses": [{"area": "proof", "level": action}]}}
        self.report["packages"] = [
            package("clean", "allow", "A"),
            package("noted", "warn", "B"),
            package("confirm", "concern", "C", "nobody can prove who published the files"),
            package("serious", "concern", "D", "it feeds downloaded data straight into a shell"),
            package("blocked", "block", "F"),
        ]
        self.report_path.write_text(json.dumps(self.report))
        result = self.parse()
        self.assertEqual([p["package"] for p in result["packages"]], ["blocked", "serious", "confirm"])
        self.assertEqual(result["grades"], {"F": 1, "D": 1, "?": 0, "C": 1, "B": 1, "A": 1})
        self.assertEqual(result["packages"][2]["sentence"], "nobody can prove who published the files")
        self.assertEqual(result["packages"][2]["statuses"], [{"area": "proof", "level": "concern"}])

    def test_a_report_without_cards_gets_a_grade_from_the_level(self):
        """A report of an older aurbocop has no card."""
        self.report["packages"] = [
            {"target": "old-concern", "action": "review", "complete": True, "findings": []},
            {"target": "old-warn", "action": "warn", "complete": True, "findings": []},
            {"target": "old-gap", "action": "allow", "complete": False, "findings": []},
        ]
        self.report_path.write_text(json.dumps(self.report))
        result = self.parse()
        self.assertEqual([(p["package"], p["grade"]) for p in result["packages"]], [("old-gap", "?"), ("old-concern", "C")])

    def test_counts_a_concern_under_both_names(self):
        self.report["packages"] = [
            {"target": "new-name", "action": "concern", "complete": True,
             "findings": [{"code": "source_unverified", "original_action": "concern", "effective_action": "concern", "message": "m"}]},
            {"target": "old-name", "action": "review", "complete": True,
             "findings": [{"code": "source_unverified", "original_action": "review", "effective_action": "review", "message": "m"}]},
        ]
        self.report["complete"] = True
        self.report_path.write_text(json.dumps(self.report))
        result = self.parse()
        self.assertEqual(result["counts"]["concern"], 2)
        self.assertEqual(result["counts"]["allow"], 0)
        self.assertEqual(result["status"], "concern")
        self.assertEqual([p["findings"][0]["action"] for p in result["packages"]], ["concern", "concern"])

    def test_reads_the_report_of_the_daily_audit(self):
        self.report_path.unlink()
        self.system_report.parent.mkdir(parents=True)
        self.system_report.write_text(json.dumps(self.report))
        result = self.parse()
        self.assertTrue(result["reportAvailable"])
        self.assertEqual(result["reportPath"], str(self.system_report))

    def test_uses_the_newest_report(self):
        self.system_report.parent.mkdir(parents=True)
        newer = dict(self.report, packages=[])
        self.system_report.write_text(json.dumps(newer))
        os.utime(self.report_path, (1000, 1000))
        result = self.parse()
        self.assertEqual(result["reportPath"], str(self.system_report))
        self.assertEqual(result["packages"], [])

    def test_names_the_depth_and_the_origin(self):
        self.report["packages"] = [{
            "target": "deep-pkg", "action": "concern", "complete": True, "depth": "deep",
            "research": {"verdict": "does_not_fit", "text": "t"},
            "findings": [
                {"code": "inline_code", "original_action": "warn", "effective_action": "concern", "message": "m",
                 "model": {"outcome": "concerning", "rationale": "it downloads a second stage"}},
                {"code": "source_unverified", "original_action": "concern", "effective_action": "concern", "message": "m"},
            ],
        }]
        self.report_path.write_text(json.dumps(self.report))
        result = self.parse()
        pkg = result["packages"][0]
        self.assertEqual(pkg["depth"], "deep")
        self.assertEqual(pkg["verdict"], "does_not_fit")
        self.assertEqual(result["depths"], {"baseline": 0, "careful": 0, "deep": 1})
        by_code = {f["code"]: f for f in pkg["findings"]}
        self.assertEqual(by_code["inline_code"]["origin"], "model")
        self.assertEqual(by_code["inline_code"]["reason"], "it downloads a second stage")
        self.assertEqual(by_code["source_unverified"]["origin"], "scan")

    def test_leaves_out_an_exempted_finding(self):
        self.report["packages"] = [{
            "target": "exempt-pkg", "action": "allow", "complete": True,
            "findings": [{"code": "source_unverified", "original_action": "concern", "effective_action": "concern",
                          "message": "m", "exemption": {"reason": "I know this source"}}],
        }]
        self.report["complete"] = True
        self.report_path.write_text(json.dumps(self.report))
        result = self.parse()
        self.assertEqual(result["packages"], [])
        self.assertEqual(result["status"], "clean")

    def test_names_where_an_audit_writes_without_a_report(self):
        self.report_path.unlink()
        result = self.parse()
        self.assertFalse(result["reportAvailable"])
        self.assertEqual(result["reportPath"], str(self.report_path))


if __name__ == "__main__":
    unittest.main()
