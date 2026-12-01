"""Exercise mid-range rollback through the replay command."""

import sqlite3
import subprocess
import sys
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion.fixtures import generate


class RangeRecoveryTests(unittest.TestCase):
    def test_second_batch_failure_stops_range_and_can_be_retried(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for day, window in ((29, "history"), (30, "incremental")):
                generate(root / f"2026-11-{day}", 42, window)
            generate(root / "2026-12-01", 42, "incremental")
            source = root / "2026-11-30" / "carrier.jsonl"
            original = source.read_text()
            source.write_text(original.replace("2026-11-05T10:00:00Z", "2026-10-01T10:00:00Z"))

            def run(database, end="2026-12-01"):
                return subprocess.run(
                    [sys.executable, "-m", "orchestration.replay", str(root), str(database),
                     "2026-11-29", end, "--overlap-days", "3"],
                    capture_output=True, text=True,
                )

            def snapshot(database):
                with closing(sqlite3.connect(database)) as db:
                    return tuple(db.iterdump())

            recovered, first_only, reference = (root / name for name in ("retry", "first", "clean"))
            failed = run(recovered)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn("carrier contains rows outside the overlap window", failed.stderr)
            self.assertEqual(run(first_only, "2026-11-29").returncode, 0)
            self.assertEqual(snapshot(recovered), snapshot(first_only))

            source.write_text(original)
            retry, clean = run(recovered), run(reference)
            self.assertEqual(retry.returncode, 0, retry.stderr)
            self.assertEqual(clean.returncode, 0, clean.stderr)
            self.assertEqual(retry.stdout, clean.stdout)
            self.assertEqual(snapshot(recovered), snapshot(reference))
