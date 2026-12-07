import unittest

from test_sandbox_setup import TARGET
from warehouse.mart_evidence import capture_commands


class MartEvidenceTest(unittest.TestCase):
    def test_fixture_capture_commands_use_mart_grains(self):
        commands = capture_commands(TARGET)
        self.assertEqual(set(commands), {"delivery", "overdue", "return_cohorts"})
        for name, model, grain in (
            ("delivery", "mart_daily_delivery", "delivery_date"),
            ("overdue", "mart_overdue_orders", "order_id"),
            ("return_cohorts", "mart_return_cohorts", "cohort_date, product_id, as_of"),
        ):
            query = commands[name][-1]
            self.assertIn(f"`fixture-project.analytics.{model}`", query)
            self.assertTrue(query.endswith(f"ORDER BY {grain}"))
            self.assertIn("--location=us-central1", commands[name])
        self.assertIn("FORMAT_TIMESTAMP", commands["return_cohorts"][-1])
