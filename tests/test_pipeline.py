"""Reconcile offline KPI rows after full load, incremental load and replay."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from demo.kpis import kpis
from ingestion.fixtures import generate
from ingestion.load import load


class PipelineReconciliationTests(unittest.TestCase):
    def test_full_incremental_and_replay_match_expected_kpis(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for window in ("full", "history", "incremental"):
                generate(root / window, 42, window)
            full, split = root / "full.db", root / "split.db"
            load(root / "full", full, "full")
            load(root / "history", split, "history")
            cutoff = "2026-12-01T09:00:00Z"
            expected = (
                [("2026-11-03", 1, 1, 1, 1.0, 176400.0)],
                [],
                [("2026-11-01", "P654", cutoff, 4, 1, 0.25)],
            )
            self.assertEqual(
                kpis(split, cutoff),
                (expected[0], expected[1], [("2026-11-01", "P654", cutoff, 3, 1, 1 / 3)]),
            )
            manifests = load(root / "incremental", split, "delta", 3)
            self.assertEqual(
                {source: counts["quarantined"] for source, counts in manifests.items()},
                {"orders": 1, "carrier": 1, "returns": 2},
            )
            self.assertEqual(kpis(full, cutoff), expected)
            self.assertEqual(kpis(split, cutoff), expected)
            load(root / "incremental", split, "delta", 3)
            self.assertEqual(kpis(split, cutoff), expected)
