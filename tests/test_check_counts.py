import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from warehouse.landing.check_counts import main


class CheckCountsTests(unittest.TestCase):
    def test_reports_match_mismatch_and_malformed_results(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = root / "plan.json"
            counts = {"orders": 1, "carrier": 1, "returns": 0}
            plan.write_text(json.dumps({source: {"expected_rows": count}
                                        for source, count in counts.items()}))
            for source, count in counts.items():
                (root / f"{source}.json").write_text(json.dumps([{"row_count": str(count)}]))
            args = [str(plan), temporary]
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main(args), 0)
            (root / "returns.json").write_text('[{"row_count": 1}]')
            with contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(args), 1)
            self.assertEqual(json.loads(output.getvalue())["returns"],
                             {"expected": 0, "observed": 1, "matches": False})
            (root / "returns.json").write_text('[{"row_count": true}]')
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                main(args)
