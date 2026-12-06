import contextlib
import io
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from warehouse import setup_sandbox


TARGET = {
    "LANDING_BUCKET": "fixture-bucket",
    "DBT_BIGQUERY_PROJECT": "fixture-project",
    "DBT_BIGQUERY_LANDING_DATASET": "landing",
    "DBT_BIGQUERY_DATASET": "analytics",
    "DBT_BIGQUERY_LOCATION": "us-central1",
}


class SandboxSetupTest(unittest.TestCase):
    @patch.dict(os.environ, TARGET, clear=True)
    @patch("subprocess.run")
    def test_plan_and_explicit_execution(self, run):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            setup_sandbox.main([])
        run.assert_not_called()
        with contextlib.redirect_stdout(io.StringIO()):
            setup_sandbox.main(["--execute"])
        commands = [call.args[0] for call in run.call_args_list]
        self.assertEqual(len(commands), 6)
        self.assertTrue(all("--location=us-central1" in command for command in commands))
        self.assertEqual([command[-1] for command in commands[1:3]],
                         ["fixture-project:landing", "fixture-project:analytics"])
        self.assertEqual([Path(command[-1]).stem for command in commands[3:]],
                         ["orders", "carrier", "returns"])
        for command in commands[3:]:
            self.assertTrue(Path(command[-1]).is_file())
            self.assertIn("--time_partitioning_field=loaded_at", command)
        self.assertIn("--public-access-prevention", output.getvalue())
        self.assertTrue(all(call.kwargs["check"] for call in run.call_args_list))
