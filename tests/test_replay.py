import sqlite3
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ingestion.fixtures import generate
from orchestration.replay import replay


class OrchestrationTests(unittest.TestCase):
    def test_order_retry_and_idempotence(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            start, end = date(2026, 11, 29), date(2026, 11, 30)
            generate(root / str(start), 42, "history")
            generate(root / str(end), 42, "incremental")
            database = root / "pipeline.db"
            error = sqlite3.OperationalError("busy")
            error.sqlite_errorcode = sqlite3.SQLITE_BUSY
            with patch("orchestration.replay.load", side_effect=[error, error, error]) as run, \
                    patch("orchestration.replay.time.sleep") as sleep:
                with self.assertRaises(sqlite3.OperationalError):
                    replay(root, database, start, end)
                self.assertEqual([call.args[2] for call in run.call_args_list], [str(start)] * 3)
                self.assertEqual([call.args[0] for call in sleep.call_args_list], [1, 2])

            manifests = replay(root, database, start, end, overlap_days=3)
            self.assertEqual(list(manifests), [str(start), str(end)])
            self.assertEqual(replay(root, database, start, end, overlap_days=3), manifests)

    def test_preflight_does_not_create_database(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            database = root / "pipeline.db"
            start = date(2026, 11, 1)
            with self.assertRaises(ValueError):
                replay(root, database, start, date(2026, 12, 2))
            with self.assertRaises(FileNotFoundError):
                replay(root, database, start, start)
            self.assertFalse(database.exists())
