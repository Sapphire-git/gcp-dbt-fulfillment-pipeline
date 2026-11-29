import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion.fixtures import generate
from ingestion.load import load


class ReplayTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.database = self.root / "split.db"
        for window in ("full", "history", "incremental"):
            generate(self.root / window, 42, window)

    def snapshot(self, database):
        with closing(sqlite3.connect(database)) as connection:
            return tuple(connection.iterdump())

    def test_split_load_reconciles_and_replays(self):
        full = self.root / "full.db"
        load(self.root / "full", full, "full")
        load(self.root / "history", self.database, "history")
        manifest = load(self.root / "incremental", self.database, "delta", 3)
        self.assertEqual(sum(source["quarantined"] for source in manifest.values()), 4)
        snapshot = self.snapshot(self.database)
        self.assertEqual(load(self.root / "incremental", self.database, "delta", 3), manifest)
        self.assertEqual(self.snapshot(self.database), snapshot)
        with closing(sqlite3.connect(self.database)) as split, closing(sqlite3.connect(full)) as reference:
            query = "SELECT source, payload FROM records ORDER BY source, source_key"
            rows = split.execute(query).fetchall()
            self.assertEqual(rows, reference.execute(query).fetchall())
            self.assertEqual([source for source, _ in rows],
                             ["carrier", "carrier", "orders", "returns"])
            self.assertEqual(json.loads(rows[2][1])["updated_at"], "2026-11-10T09:00:00Z")
            self.assertEqual(split.execute("SELECT count(*) FROM quarantine").fetchone(), (4,))

        with self.assertRaisesRegex(ValueError, "different manifest"):
            load(self.root / "history", self.database, "delta")
        self.assertEqual(self.snapshot(self.database), snapshot)

    def test_rejected_incremental_rolls_back_and_can_retry(self):
        load(self.root / "history", self.database, "history")
        snapshot = self.snapshot(self.database)
        carrier = self.root / "incremental" / "carrier.jsonl"
        original = carrier.read_text()
        carrier.write_text(original.replace("2026-11-05T10:00:00Z", "2026-11-01T10:00:00Z"))
        with self.assertRaisesRegex(ValueError, "carrier.*outside"):
            load(self.root / "incremental", self.database, "delta", 1)
        self.assertEqual(self.snapshot(self.database), snapshot)
        carrier.write_text(original)
        load(self.root / "incremental", self.database, "delta", 1)
        self.assertNotEqual(self.snapshot(self.database), snapshot)
