"""Verify fixture packaging, immutable replay and partial failure recovery."""

import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ingestion.fixtures import generate
from ingestion.load import read_rows
from warehouse.landing.export import publish, write_rows


class LandingExportTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.inputs = root / "input"
        self.output = root / "output"
        generate(self.inputs, 42, "incremental")
        self.batch = self.output / "delta"
        self.timestamp = "2026-12-03T02:30:00Z"

    def publish(self):
        return publish(self.inputs, self.output, "delta", self.timestamp)

    def test_artifacts_match_manifest_and_replay_is_immutable(self):
        manifest = self.publish()
        self.assertEqual(json.loads((self.batch / "manifest.json").read_text()), manifest)
        for source, reject_count in {"orders": 1, "carrier": 1, "returns": 2}.items():
            filename = f"{source}.jsonl"
            counts = manifest["sources"][source]
            input_path = self.inputs / filename
            self.assertEqual(counts["sha256"], hashlib.sha256(input_path.read_bytes()).hexdigest())
            accepted = read_rows(self.batch / "accepted" / filename)
            rejects = read_rows(self.batch / "quarantine" / filename)
            self.assertEqual((counts["input"], counts["accepted"], counts["quarantined"]),
                             (2, len(accepted), len(rejects)))
            self.assertEqual(len(rejects), reject_count)
            for reject in rejects:
                self.assertEqual(reject["source"], filename)
                self.assertEqual(reject["raw"],
                                 input_path.read_text().splitlines()[reject["line_number"] - 1])
            for row in accepted:
                self.assertEqual(row["batch_id"], "delta")
                self.assertEqual(row["loaded_at"], self.timestamp)

        paths = [path for path in self.batch.rglob("*") if path.is_file()]
        before = {path: (path.stat().st_mtime_ns, path.read_bytes()) for path in paths}
        self.assertEqual(self.publish(), manifest)
        with (self.inputs / "orders.jsonl").open("a") as stream:
            stream.write("{}\n")
        with self.assertRaisesRegex(ValueError, "different or incomplete"):
            self.publish()
        self.assertEqual({path: (path.stat().st_mtime_ns, path.read_bytes()) for path in paths},
                         before)

    def test_failed_write_leaves_no_visible_batch_and_can_retry(self):
        def fail_on_carrier(path, rows):
            if path.name == "carrier.jsonl":
                raise OSError("simulated write failure")
            write_rows(path, rows)

        with patch("warehouse.landing.export.write_rows", side_effect=fail_on_carrier):
            with self.assertRaisesRegex(OSError, "simulated write failure"):
                self.publish()
        self.assertFalse(self.batch.exists())
        self.publish()
        self.assertTrue((self.batch / "manifest.json").is_file())
