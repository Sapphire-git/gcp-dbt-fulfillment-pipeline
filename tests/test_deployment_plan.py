"""Exercise landing package verification and planning across fixture windows."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion.fixtures import generate
from warehouse.landing.export import publish
from warehouse.landing.plan import deployment_plan


class DeploymentPlanTests(unittest.TestCase):
    def test_history_and_incremental_job_mapping(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            plans = {}
            for window in ("history", "incremental"):
                generate(root / window, 42, window)
                publish(root / window, root / "out", window, "2026-12-03T06:30:00Z")
                args = (root / "out" / window, "fixture-bucket", "fixture-project", "landing", "US")
                plans[window] = deployment_plan(*args)
                self.assertEqual(plans[window], deployment_plan(*args))
                self.assertEqual(plans[window]["quarantine"], "local_only")
                expected = ("orders", "carrier", "returns") if window == "history" else ("orders", "carrier")
                self.assertEqual([job["uri"] for job in plans[window]["jobs"]],
                                 [f"gs://fixture-bucket/accepted/{window}/{source}.jsonl"
                                  for source in expected])
                self.assertEqual([job["destination"] for job in plans[window]["jobs"]],
                                 [f"fixture-project.landing.{source}" for source in expected])
            ids = [{job["job_id"] for job in plan["jobs"]} for plan in plans.values()]
            self.assertTrue(ids[0].isdisjoint(ids[1]))

    def test_edited_and_missing_artifacts_fail_before_planning(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            generate(root / "input", 42, "history")
            publish(root / "input", root / "out", "history", "2026-12-03T06:30:00Z")
            batch = root / "out" / "history"
            args = (batch, "fixture-bucket", "fixture-project", "landing", "US")
            artifact = batch / "accepted" / "orders.jsonl"
            artifact.write_bytes(artifact.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "checksum"):
                deployment_plan(*args)
            artifact.unlink()
            with self.assertRaises(FileNotFoundError):
                deployment_plan(*args)
