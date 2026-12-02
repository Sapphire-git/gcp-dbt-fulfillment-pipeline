"""Optional local Airflow integration checks."""

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ingestion.fixtures import generate


@unittest.skipUnless(os.environ.get("FULFILLMENT_TEST_AIRFLOW"), "Airflow integration is opt-in")
class AirflowReplayTests(unittest.TestCase):
    def test_manual_runs_and_failure_propagation(self):
        from orchestration.dags.local_replay import dag

        self.assertIsNone(dag.schedule)
        self.assertEqual(dag.max_active_runs, 1)
        self.assertEqual(dag.get_task("report_success").upstream_task_ids, {"replay_batches"})

        with TemporaryDirectory() as directory:
            root = Path(directory)
            database = root / "replay.db"
            generate(root / "2026-11-29", 42, "history")
            with patch.dict(os.environ, {
                "FULFILLMENT_REPLAY_ROOT": str(root),
                "FULFILLMENT_REPLAY_DB": str(database),
            }):
                for end in ("2027-01-01", "2026-11-30"):
                    with self.subTest(end=end):
                        failed = dag.test(run_conf={"start": "2026-11-29", "end": end})
                        self.assertEqual(failed.state, "failed")
                        self.assertEqual(failed.get_task_instance("report_success").state,
                                         "upstream_failed")
                        self.assertFalse(database.exists())

                success = dag.test(run_conf={"start": "2026-11-29", "end": "2026-11-29"})
                self.assertEqual(success.state, "success")
                self.assertTrue(database.is_file())
