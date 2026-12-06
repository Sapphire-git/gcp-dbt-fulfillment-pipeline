from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from ingestion.fixtures import generate
from warehouse.landing.export import publish
from warehouse.landing.reconcile import reconciliation_plan


class ReconciliationTests(unittest.TestCase):
    def test_history_and_delta_counts_and_parameterized_queries(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            for window, expected in (
                ("history", {"orders": 2, "carrier": 1, "returns": 1}),
                ("incremental", {"orders": 1, "carrier": 1, "returns": 0}),
            ):
                with self.subTest(window=window):
                    generate(root / window, 42, window)
                    publish(root / window, root / "packages", window, "2026-12-01T08:00:00Z")
                    plan = reconciliation_plan(
                        root / "packages" / window, "fixture-bucket", "fixture-project",
                        "landing", "US",
                    )
                    self.assertEqual({key: row["expected_rows"] for key, row in plan.items()},
                                     expected)
                    for source, row in plan.items():
                        command = row["command"]
                        self.assertIn(f"--parameter=batch_id:STRING:{window}", command)
                        self.assertIn(f"`fixture-project.landing.{source}`", command[-1])
                        self.assertTrue(command[-1].endswith("WHERE batch_id = @batch_id"))
