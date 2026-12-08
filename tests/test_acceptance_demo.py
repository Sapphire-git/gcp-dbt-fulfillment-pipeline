import json
import subprocess
import sys
import unittest


class AcceptanceDemoTests(unittest.TestCase):
    def test_cli_is_repeatable_and_reconciles_expected_outputs(self):
        command = [sys.executable, "-m", "demo.acceptance"]
        first = subprocess.check_output(command)
        self.assertEqual(first, subprocess.check_output(command))
        report = json.loads(first)
        self.assertEqual(report["delivery"], [["2026-11-03", 1, 1, 1, 1.0, 176400.0]])
        self.assertEqual(report["overdue"], [])
        self.assertEqual(report["return_cohorts"],
                         [["2026-11-01", "P654", report["as_of"], 4, 1, 0.25]])
        self.assertEqual(sum(source["quarantined"] for batch in report["manifests"].values()
                             for source in batch.values()), 4)
