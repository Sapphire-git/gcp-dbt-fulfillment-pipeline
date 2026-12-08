"""Exercise publication recovery with real packages and an on-disk registry."""

import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion.fixtures import generate
from warehouse.landing.export import publish
from warehouse.landing.plan import deployment_plan
from warehouse.landing.status import main as status_main
from warehouse.landing.state import (
    publication_status, register_publication, registered_publication_status,
)


def receipt(job):
    return {
        "job_id": job["job_id"],
        "destination": job["destination"],
        "location": job["location"],
        "output_rows": job["expected_rows"],
    }


class PublicationStateTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.database = root / "publication.sqlite"
        source = root / "input"
        generate(source, 42, "incremental")
        self.packages = []
        for name, timestamp in (("original", "06:30"), ("changed", "07:30")):
            output = root / name
            publish(source, output, "delta", f"2026-12-04T{timestamp}:00Z")
            self.packages.append(output / "delta")
        self.args = ("fixture-bucket", "fixture-project", "landing", "US")
        self.identity = register_publication(self.database, self.packages[0], *self.args)

    def test_retry_retains_completed_sources(self):
        first, second = publication_status(self.database, self.identity)["pending_jobs"]
        self.assertTrue(first["destination"].endswith(".orders"))
        self.assertTrue(second["destination"].endswith(".carrier"))
        remaining = publication_status(self.database, self.identity, [receipt(first)])
        self.assertEqual(remaining, {"ready": False, "pending_jobs": [second]})
        self.assertEqual(
            register_publication(self.database, self.packages[0], *self.args), self.identity
        )
        self.assertEqual(publication_status(self.database, self.identity), remaining)
        done = {"ready": True, "pending_jobs": []}
        self.assertEqual(publication_status(self.database, self.identity, [receipt(second)]), done)
        self.assertEqual(publication_status(self.database, self.identity, [receipt(first)]), done)

    def test_conflicts_roll_back_receipts(self):
        initial = publication_status(self.database, self.identity)
        first = receipt(initial["pending_jobs"][0])
        for conflict in ({"output_rows": 0}, {"job_id": "unknown"}, {"location": "EU"},
                         {"destination": "other-project.landing.orders"}):
            with self.assertRaisesRegex(ValueError, "Receipt does not match"):
                publication_status(self.database, self.identity, [first, {**first, **conflict}])
            self.assertEqual(publication_status(self.database, self.identity), initial)
        with self.assertRaisesRegex(ValueError, "different publication plan"):
            register_publication(self.database, self.packages[1], *self.args)
        with self.assertRaisesRegex(ValueError, "different publication plan"):
            register_publication(self.database, self.packages[0], *self.args[:-1], "EU")
        self.assertEqual(publication_status(self.database, self.identity), initial)

    def test_registered_readiness_does_not_modify_registry(self):
        plan = deployment_plan(self.packages[0], *self.args)
        original = self.database.read_bytes()
        status = registered_publication_status(self.database, plan)
        self.assertFalse(status["ready"])
        with self.assertRaisesRegex(ValueError, "not registered"):
            registered_publication_status(self.database, {**plan, "batch_id": "unknown"})
        conflict = deployment_plan(self.packages[1], *self.args)
        with self.assertRaisesRegex(ValueError, "different publication plan"):
            registered_publication_status(self.database, conflict)
        self.assertEqual(self.database.read_bytes(), original)
        publication_status(self.database, self.identity, [receipt(job) for job in status["pending_jobs"]])
        reconciled = self.database.read_bytes()
        self.assertEqual(registered_publication_status(self.database, plan),
                         {"ready": True, "pending_jobs": []})
        self.assertEqual(self.database.read_bytes(), reconciled)

    def test_reader_status_tracks_partial_publication_and_recovery(self):
        args = [str(self.packages[0]), "--registry", str(self.database),
                "--bucket", "fixture-bucket", "--project", "fixture-project",
                "--dataset", "landing", "--location", "US"]

        def read_status():
            with redirect_stdout(io.StringIO()) as output:
                status_main(args)
            return json.loads(output.getvalue())

        initial = read_status()
        first, second = initial["pending_jobs"]
        publication_status(self.database, self.identity, [receipt(first)])
        partial = read_status()
        self.assertEqual(partial, {"ready": False, "pending_jobs": [second]})
        publication_status(self.database, self.identity, [receipt(second)])
        self.assertEqual(read_status(), {"ready": True, "pending_jobs": []})
