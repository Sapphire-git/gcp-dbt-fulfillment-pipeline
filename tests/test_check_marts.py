import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from demo.acceptance import run_demo
from warehouse.check_marts import main


class CheckMartsTests(unittest.TestCase):
    def test_matches_fixture_and_reports_missing_and_changed_rows(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            report = root / "demo.json"
            report.write_text(json.dumps(run_demo()))
            delivery = {
                "delivery_date": "2026-11-03", "delivered_orders": "1",
                "promised_delivered_orders": "1", "on_time_orders": "1",
                "on_time_delivery_rate": "1.0", "average_delivery_lead_time_seconds": "176400.0",
            }
            (root / "delivery.json").write_text(json.dumps([delivery]))
            (root / "overdue.json").write_text("[]")
            (root / "return_cohorts.json").write_text(json.dumps([{
                "cohort_date": "2026-11-01", "product_id": "P654", "as_of": "2026-12-01T09:00:00Z",
                "ordered_units": "4", "returned_units": "1", "unit_return_rate": "0.25",
            }]))
            args = [str(report), temporary]
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(args), 0)
            delivery["on_time_orders"] = "0"
            (root / "delivery.json").write_text(json.dumps([delivery]))
            (root / "return_cohorts.json").write_text("[]")
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(args), 1)
            differences = json.loads(output.getvalue())
            self.assertEqual(differences["delivery"]["differences"][0]["column"], "on_time_orders")
            self.assertEqual(len(differences["return_cohorts"]["missing"]), 1)
