from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ingestion.fixtures import generate
from test_sandbox_setup import TARGET
from warehouse.landing.export import publish
from warehouse.landing.reconcile import reconciliation_plan
from warehouse.mart_evidence import capture_commands


class QueryBudgetTests(unittest.TestCase):
    def test_capture_plans_share_the_optional_query_cap(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            generate(root / "input", 42, "history")
            publish(root / "input", root / "packages", "history", "2026-12-01T08:00:00Z")
            target = (root / "packages/history", "fixture-bucket", "fixture-project",
                      "landing", "us-central1")
            default = capture_commands(TARGET) | {
                "landing": reconciliation_plan(*target)["orders"]["command"]
            }
            capped = capture_commands(TARGET, maximum_bytes_billed=1024) | {
                "landing": reconciliation_plan(*target, maximum_bytes_billed=1024)["orders"]["command"]
            }
            for name, command in capped.items():
                self.assertIn("--maximum_bytes_billed=1024", command)
                self.assertEqual([arg for arg in command if arg != "--maximum_bytes_billed=1024"],
                                 default[name])
            for invalid in (0, -1, True, 2**63):
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    capture_commands(TARGET, maximum_bytes_billed=invalid)
            with self.assertRaises(ValueError):
                reconciliation_plan(*target, maximum_bytes_billed=0)
