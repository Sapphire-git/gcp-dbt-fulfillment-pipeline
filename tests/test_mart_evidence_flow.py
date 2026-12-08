"""Check generated projections against locally executed fixture queries."""

from contextlib import closing, redirect_stdout
import io
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from demo.acceptance import run_demo
from test_sandbox_setup import TARGET
from warehouse.check_marts import main
from warehouse.mart_evidence import MARTS, capture_commands


class MartEvidenceFlowTests(unittest.TestCase):
    def test_query_projections_and_comparator_agree(self):
        report = run_demo()
        with TemporaryDirectory() as temporary, closing(sqlite3.connect(":memory:")) as warehouse:
            root = Path(temporary)
            report_file = root / "demo.json"
            report_file.write_text(json.dumps(report))
            warehouse.row_factory = sqlite3.Row
            warehouse.create_function("FORMAT_TIMESTAMP", 3, lambda _, timestamp, __: timestamp)
            for key, command in capture_commands(TARGET).items():
                mart, _, columns, _ = MARTS[key]
                warehouse.execute(f"CREATE TABLE {mart} ({', '.join(columns)})")
                placeholders = ", ".join("?" for _ in columns)
                warehouse.executemany(f"INSERT INTO {mart} VALUES ({placeholders})", report[key])
                sql = command[-1].replace(f"`fixture-project.analytics.{mart}`", mart)
                rows = [dict(row) for row in warehouse.execute(sql)]
                (root / f"{key}.json").write_text(json.dumps(rows))
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(report_file), temporary]), 0)
