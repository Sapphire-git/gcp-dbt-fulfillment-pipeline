import io
import json
import unittest
from contextlib import redirect_stdout, redirect_stderr
from unittest.mock import Mock, patch

from warehouse.landing.publish import main


class PublicationCliTests(unittest.TestCase):
    args = [
        "fixture", "--bucket", "landing", "--project", "sandbox",
        "--dataset", "raw", "--location", "US",
    ]

    @patch("warehouse.landing.publish.deployment_plan")
    @patch("warehouse.landing.publish.execute_publication")
    def test_default_is_offline_and_execute_is_explicit(self, execute, plan):
        factory = Mock(return_value={"objects": object(), "loads": object()})
        plan.return_value = {"jobs": []}
        execute.return_value = {"ready": True}
        output = io.StringIO()
        with redirect_stdout(output):
            main(self.args, client_factory=factory)
        self.assertEqual(json.loads(output.getvalue()), {"jobs": []})
        factory.assert_not_called()
        execute.assert_not_called()

        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main([*self.args, "--execute"], client_factory=factory)
        self.assertEqual(error.exception.code, 2)
        factory.assert_not_called()

        with redirect_stdout(io.StringIO()):
            main([*self.args, "--execute", "--registry", "state.sqlite"], client_factory=factory)
        factory.assert_called_once_with("sandbox")
        execute.assert_called_once()
        self.assertEqual(execute.call_args.kwargs, factory.return_value)
