import contextlib
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from warehouse import build_sandbox
from test_sandbox_setup import TARGET


class SandboxBuildTest(unittest.TestCase):
    @patch.dict(os.environ, TARGET, clear=True)
    @patch.object(build_sandbox, "deployment_plan")
    @patch.object(build_sandbox, "register_publication", side_effect=["one", "two"] * 2)
    @patch.object(build_sandbox, "publication_status")
    @patch("subprocess.run")
    def test_requires_both_publications_and_propagates_build_failure(
        self, run, status, register, plan,
    ):
        plan.side_effect = [{"batch_id": name, "jobs": [1]} for name in ("history", "delta")] * 3
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "profiles.yml").touch()
            registry = root / "registry.db"
            registry.touch()
            args = ["history", "delta", "--profiles-dir", temporary, "--registry", str(registry)]
            with contextlib.redirect_stdout(io.StringIO()) as output:
                build_sandbox.main(args)
            self.assertIn(build_sandbox.CUTOFF, output.getvalue())
            run.assert_not_called()
            register.assert_not_called()

            status.side_effect = [{"ready": True}, {"ready": False}, {"ready": True}, {"ready": True}]
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                build_sandbox.main([*args, "--execute"])
            run.assert_not_called()

            run.side_effect = subprocess.CalledProcessError(1, "dbt")
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(subprocess.CalledProcessError):
                build_sandbox.main([*args, "--execute"])
            self.assertEqual(run.call_args.args[0][-1], build_sandbox.CUTOFF)
            self.assertEqual(run.call_args.kwargs, {"check": True})
