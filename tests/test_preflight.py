import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from test_sandbox_setup import TARGET
from warehouse.preflight import ROOT, preflight


class PreflightTests(unittest.TestCase):
    @patch.dict(os.environ, TARGET, clear=True)
    @patch("subprocess.run")
    def test_preflight_checks_profile_and_targets_without_subprocess(self, run):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            profile = root / "profiles.yml"
            with self.assertRaises(FileNotFoundError):
                preflight(root, root / "packages", root / "registry.db")
            profile.write_bytes((ROOT / "dbt/profiles.yml.example").read_bytes())
            plan = preflight(root, root / "packages", root / "registry.db")
            self.assertEqual(plan["target"], TARGET)
            self.assertEqual(len(plan["schemas"]), 3)
            self.assertEqual(len(plan["setup_to_review"]), 6)
            with patch.dict(os.environ, {"DBT_BIGQUERY_DATASET": "landing"}):
                with self.assertRaisesRegex(ValueError, "separate landing"):
                    preflight(root, root / "packages", root / "registry.db")
            profile.write_text("different profile")
            with self.assertRaisesRegex(ValueError, "unchanged"):
                preflight(root, root / "packages", root / "registry.db")
            run.assert_not_called()
