"""Exercise the reader evidence flow against local fixture captures."""

import json
import os
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from demo.acceptance import run_demo
from ingestion.fixtures import generate
from test_check_dbt_build import build_artifacts
from test_sandbox_setup import TARGET
from warehouse.check_dbt_build import check_build
from warehouse.check_marts import compare_marts
from warehouse.evidence_index import evidence_index, run_provenance, verify_index
from warehouse.landing.check_counts import compare_counts
from warehouse.landing.export import publish
from warehouse.landing.reconcile import reconciliation_plan
from warehouse.mart_evidence import MARTS, capture_commands


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


class ReaderEvidenceBundleTests(unittest.TestCase):
    @patch.dict(os.environ, TARGET, clear=True)
    def test_complete_bundle_then_changed_and_missing_capture(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            evidence = root / "evidence"
            for batch, window, counts in (
                ("history", "history", (2, 1, 1)), ("delta", "incremental", (1, 1, 0)),
            ):
                generate(root / window, 42, window)
                publish(root / window, root / "packages", batch, "2026-12-01T08:00:00Z")
                plan = reconciliation_plan(root / "packages" / batch, "fixture-bucket",
                                           "fixture-project", "landing", "us-central1",
                                           maximum_bytes_billed=104857600)
                self.assertIn("--maximum_bytes_billed=104857600", plan["orders"]["command"])
                group = evidence / batch
                save(group / "plan.json", plan)
                for source, count in zip(("orders", "carrier", "returns"), counts, strict=True):
                    save(group / f"{source}.json", [{"row_count": str(count)}])
                comparison = compare_counts(plan, group)
                self.assertTrue(all(row["matches"] for row in comparison.values()))
                save(group / "comparison.json", comparison)

            report = run_demo()
            save(evidence / "fulfillment-acceptance.json", report)
            save(evidence / "marts/commands.json", capture_commands(TARGET, maximum_bytes_billed=104857600))
            for name, (_, _, columns, _) in MARTS.items():
                save(evidence / f"marts/{name}.json",
                     [dict(zip(columns, row, strict=True)) for row in report[name]])
            comparison = compare_marts(report, evidence / "marts")
            self.assertFalse(any(any(mart.values()) for mart in comparison.values()))
            save(evidence / "mart-comparison.json", comparison)

            manifest, run = build_artifacts()
            save(evidence / "dbt/manifest.json", manifest)
            save(evidence / "dbt/run_results.json", run)
            summary = check_build(manifest, run)
            self.assertTrue(summary["complete"])
            save(evidence / "dbt/summary.json", summary)

            provenance = run_provenance("a" * 40)
            index = evidence_index(evidence, provenance=provenance)
            self.assertEqual(len(index["sha256"]), 19)
            copied = copytree(evidence, root / "copied")
            self.assertEqual(verify_index(copied, index, provenance=provenance), [])
            with patch.dict(os.environ, {"DBT_BIGQUERY_DATASET": "wrong_target"}):
                with self.assertRaisesRegex(ValueError, "provenance"):
                    verify_index(copied, index, provenance=run_provenance("a" * 40))
            with self.assertRaisesRegex(ValueError, "provenance"):
                verify_index(copied, index, provenance=run_provenance("b" * 40))
            save(copied / "delta/returns.json", [{"row_count": "1"}])
            self.assertEqual(verify_index(copied, index, provenance=provenance), ["delta/returns.json"])
            (copied / "delta/returns.json").unlink()
            with self.assertRaisesRegex(ValueError, "delta/returns.json"):
                verify_index(copied, index, provenance=provenance)
