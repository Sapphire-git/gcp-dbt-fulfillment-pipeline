from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ingestion.fixtures import generate
from test_sandbox_setup import TARGET
from warehouse.landing.export import publish
from warehouse.landing.reconcile import reconciliation_plan
from warehouse.mart_evidence import capture_commands, main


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

    def test_dry_run_flag_is_opt_in_and_can_be_combined_with_cap(self):
        normal = capture_commands(TARGET)["delivery"]
        estimate = capture_commands(TARGET, maximum_bytes_billed=1024, dry_run=True)["delivery"]
        self.assertIn("--dry_run", estimate)
        self.assertEqual(estimate[-1], normal[-1])
        self.assertIn("--maximum_bytes_billed=1024", estimate)
        self.assertNotIn("--dry_run", normal)

    @patch.dict(os.environ, TARGET, clear=True)
    def test_mart_cli_parses_capture_options(self):
        for args in ([], ["--maximum-bytes-billed", "1024", "--dry-run"]):
            with self.subTest(args=args), redirect_stdout(io.StringIO()) as output:
                main(args)
                command = json.loads(output.getvalue())["delivery"]
                self.assertEqual("--dry_run" in command, bool(args))
                self.assertEqual("--maximum_bytes_billed=1024" in command, bool(args))
