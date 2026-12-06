"""Rehearse the reader handoff with real packages and no cloud calls."""

import contextlib
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ingestion.fixtures import generate
from warehouse import build_sandbox, setup_sandbox
from warehouse.landing.executor import execute_publication
from warehouse.landing.export import publish
from test_publication_executor import FakeCloud
from test_sandbox_setup import TARGET


class SandboxHandoffTests(unittest.TestCase):
    @patch.dict(os.environ, TARGET, clear=True)
    @patch("subprocess.run")
    def test_build_waits_for_interrupted_delta(self, run):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = root / "publication.sqlite"
            (root / "profiles.yml").write_bytes(
                (setup_sandbox.ROOT / "dbt/profiles.yml.example").read_bytes()
            )
            target = ("fixture-bucket", "fixture-project", "landing", "us-central1")
            cloud = FakeCloud()
            for batch, window in (("history", "history"), ("delta", "incremental")):
                generate(root / window, 42, window)
                publish(root / window, root / "packages", batch, "2026-12-01T08:00:00Z")
            history, delta = (root / "packages" / batch for batch in ("history", "delta"))
            options = {"objects": cloud, "loads": cloud}
            with contextlib.redirect_stdout(io.StringIO()):
                setup_sandbox.main([])
            run.assert_not_called()
            self.assertTrue(execute_publication(registry, history, *target, **options)["ready"])
            cloud.fail_at = "load"
            with self.assertRaisesRegex(RuntimeError, "load response lost"):
                execute_publication(registry, delta, *target, **options)

            args = [str(history), str(delta), "--profiles-dir", temporary,
                    "--registry", str(registry), "--execute"]
            with contextlib.redirect_stderr(io.StringIO()) as errors, self.assertRaises(SystemExit):
                build_sandbox.main(args)
            self.assertIn("Publication still pending", errors.getvalue())
            run.assert_not_called()

            cloud.fail_at = None
            self.assertTrue(execute_publication(registry, delta, *target, **options)["ready"])
            with contextlib.redirect_stdout(io.StringIO()):
                build_sandbox.main(args)
            run.assert_called_once()
            self.assertEqual(run.call_args.args[0][-1], build_sandbox.CUTOFF)
            self.assertEqual(len(cloud.jobs), 5)
