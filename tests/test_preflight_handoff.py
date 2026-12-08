import contextlib
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ingestion.fixtures import generate
from test_sandbox_setup import TARGET
from warehouse import build_sandbox, preflight
from warehouse.landing.export import publish
from warehouse.landing.publish import main as publication_preview
from warehouse.mart_evidence import capture_commands


class PreflightHandoffTests(unittest.TestCase):
    @patch.dict(os.environ, TARGET, clear=True)
    @patch("subprocess.run")
    def test_generated_previews_use_same_fixture_target(self, run):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "profiles.yml").write_bytes(
                (preflight.ROOT / "dbt/profiles.yml.example").read_bytes()
            )
            packages = root / "packages"
            registry = root / "registry.db"
            for batch, window in (("history", "history"), ("delta", "incremental")):
                generate(root / window, 42, window)
                publish(root / window, packages, batch, "2026-12-01T08:00:00Z")
            plan = preflight.preflight(root, packages, registry)
            for command, batch in zip(plan["publication_preview"], ("history", "delta"), strict=True):
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    publication_preview(command[3:], client_factory=self.fail)
                publication = json.loads(output.getvalue())
                self.assertEqual(publication["batch_id"], batch)
                self.assertEqual(publication["target"], {
                    "bucket": TARGET["LANDING_BUCKET"], "project": TARGET["DBT_BIGQUERY_PROJECT"],
                    "dataset": TARGET["DBT_BIGQUERY_LANDING_DATASET"],
                    "location": TARGET["DBT_BIGQUERY_LOCATION"],
                })
            with contextlib.redirect_stdout(io.StringIO()) as output:
                build_sandbox.main(plan["build_preview"][3:])
            self.assertIn(plan["fixture_cutoff"], output.getvalue())
            self.assertIn("fixture-project:analytics", plan["setup_to_review"][2])
            self.assertIn("`fixture-project.analytics.mart_daily_delivery`",
                          capture_commands(plan["target"])["delivery"][-1])
            self.assertFalse(registry.exists())
            run.assert_not_called()
