"""Exercise publication interruption and recovery without cloud access."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion.fixtures import generate
from warehouse.landing.executor import execute_publication
from warehouse.landing.export import publish
from warehouse.landing.state import publication_status, register_publication


class FakeCloud:
    def __init__(self):
        self.objects = {}
        self.jobs = {}
        self.fail_at = None
        self.corrupt_receipt = False
        self.upload_attempts = []

    def ensure(self, uri, content, sha256):
        self.upload_attempts.append(uri)
        if self.fail_at == "upload":
            raise RuntimeError("upload interrupted")
        if self.objects.setdefault(uri, (content, sha256)) != (content, sha256):
            raise ValueError("object conflict")

    def ensure_loaded(self, job):
        if self.jobs.setdefault(job["job_id"], job) != job:
            raise ValueError("job conflict")
        if self.fail_at == "load" and job["destination"].endswith(".carrier"):
            raise RuntimeError("load response lost")
        return {
            "job_id": job["job_id"],
            "destination": job["destination"],
            "location": job["location"],
            "output_rows": 0 if self.corrupt_receipt else job["expected_rows"],
        }


class PublicationExecutorTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        generate(root / "inputs", 42, "incremental")
        publish(root / "inputs", root / "packages", "delta", "2026-12-05T02:30:00Z")
        self.database = root / "state.sqlite"
        self.args = (root / "packages/delta", "fixture-bucket", "fixture-project", "landing", "US")
        self.cloud = FakeCloud()
        self.identity = register_publication(self.database, *self.args)

    def run_publication(self):
        return execute_publication(self.database, *self.args, objects=self.cloud, loads=self.cloud)

    def status(self):
        return publication_status(self.database, self.identity)

    def test_recover_upload_failure_and_lost_load_response(self):
        self.cloud.fail_at = "upload"
        with self.assertRaisesRegex(RuntimeError, "upload interrupted"):
            self.run_publication()
        self.assertEqual(len(self.status()["pending_jobs"]), 2)
        self.assertFalse(self.cloud.jobs)

        self.cloud.fail_at = "load"
        with self.assertRaisesRegex(RuntimeError, "load response lost"):
            self.run_publication()
        pending, = self.status()["pending_jobs"]
        self.assertFalse(self.status()["ready"])
        self.assertEqual(len(self.cloud.jobs), 2)

        self.cloud.fail_at = None
        self.cloud.upload_attempts.clear()
        self.assertEqual(self.run_publication(), {"ready": True, "pending_jobs": []})
        self.assertEqual(self.cloud.upload_attempts, [pending["uri"]])
        self.assertEqual(len(self.cloud.jobs), 2)
        self.cloud.upload_attempts.clear()
        self.assertTrue(self.run_publication()["ready"])
        self.assertEqual(self.cloud.upload_attempts, [])

    def test_conflicting_objects_and_receipts_leave_batch_pending(self):
        first = self.status()["pending_jobs"][0]
        self.cloud.objects[first["uri"]] = (b"unrelated content", "other")
        with self.assertRaisesRegex(ValueError, "object conflict"):
            self.run_publication()
        self.assertFalse(self.cloud.jobs)
        self.cloud.objects.clear()
        self.cloud.corrupt_receipt = True
        with self.assertRaisesRegex(ValueError, "Receipt does not match"):
            self.run_publication()
        self.assertEqual(len(self.status()["pending_jobs"]), 2)
