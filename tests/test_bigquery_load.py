import json
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from warehouse.landing.bigquery_load import BigQueryLoads, SCHEMA_DIRECTORY


class Missing(Exception):
    pass


class Conflict(Exception):
    pass


class LoadJob(SimpleNamespace):
    pass


class BigQueryLoadTests(unittest.TestCase):
    def setUp(self):
        self.client = Mock()
        self.job = {
            "destination": "sandbox.raw.orders", "location": "US",
            "job_id": "fixture_job", "uri": "gs://bucket/accepted/orders.jsonl",
            "schema": "warehouse/landing/orders.json",
            "source_format": "NEWLINE_DELIMITED_JSON",
            "write_disposition": "WRITE_APPEND", "expected_rows": 3,
        }
        self.destination = SimpleNamespace(project="sandbox")
        sdk = SimpleNamespace(
            TableReference=SimpleNamespace(from_string=Mock(return_value=self.destination)),
            SchemaField=SimpleNamespace(from_api_repr=dict),
            LoadJobConfig=SimpleNamespace,
            LoadJob=LoadJob,
        )
        self.loads = BigQueryLoads(self.client, sdk, Missing, Conflict)
        self.result = LoadJob(
            job_id="fixture_job", project="sandbox", destination=self.destination,
            location="us", source_uris=[self.job["uri"]],
            source_format=self.job["source_format"], write_disposition="WRITE_APPEND",
            create_disposition="CREATE_NEVER", max_bad_records=0,
            ignore_unknown_values=False, autodetect=False,
            schema=json.loads((SCHEMA_DIRECTORY / "orders.json").read_text()),
            output_rows=3, error_result=None, result=Mock(),
        )

    def test_submit_then_reuse_after_conflict(self):
        self.client.get_job.side_effect = [Missing, Missing, self.result]
        self.client.load_table_from_uri.side_effect = [self.result, Conflict]
        self.assertEqual(self.loads.ensure_loaded(self.job), self.loads.ensure_loaded(self.job))
        args, kwargs = self.client.load_table_from_uri.call_args
        self.assertEqual(args, (self.job["uri"], self.destination))
        self.assertEqual(kwargs["job_id"], "fixture_job")
        self.assertEqual(kwargs["job_config"].schema, self.result.schema)
        self.client.get_job.assert_called_with("fixture_job", project="sandbox", location="US")

    def test_lost_submission_response_reuses_job_on_retry(self):
        self.client.get_job.side_effect = [Missing, self.result]
        self.client.load_table_from_uri.side_effect = TimeoutError
        with self.assertRaises(TimeoutError):
            self.loads.ensure_loaded(self.job)
        self.assertEqual(self.loads.ensure_loaded(self.job)["output_rows"], 3)
        self.assertEqual(self.client.load_table_from_uri.call_count, 1)

    def test_rejects_different_configuration_and_wrong_row_count(self):
        self.client.get_job.return_value = self.result
        self.result.write_disposition = "WRITE_TRUNCATE"
        with self.assertRaisesRegex(ValueError, "differs"):
            self.loads.ensure_loaded(self.job)
        self.result.result.assert_not_called()
        self.result.write_disposition = "WRITE_APPEND"
        self.result.output_rows = 2
        with self.assertRaisesRegex(ValueError, "reconciliation"):
            self.loads.ensure_loaded(self.job)
