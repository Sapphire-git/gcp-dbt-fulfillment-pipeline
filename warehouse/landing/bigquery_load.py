"""Submit and reconcile deterministic BigQuery landing loads."""

import json
from pathlib import Path

SCHEMA_DIRECTORY = Path(__file__).resolve().parent


class BigQueryLoads:
    def __init__(self, client, sdk, not_found, conflict):
        self.client = client
        self.sdk = sdk
        self.not_found = not_found
        self.conflict = conflict

    def ensure_loaded(self, job):
        destination = self.sdk.TableReference.from_string(job["destination"])
        options = {"project": destination.project, "location": job["location"]}
        job_id = job["job_id"]
        schema_file = SCHEMA_DIRECTORY / Path(job["schema"]).name
        schema = [
            self.sdk.SchemaField.from_api_repr(field)
            for field in json.loads(schema_file.read_text(encoding="utf-8"))
        ]
        config = self.sdk.LoadJobConfig(
            schema=schema,
            source_format=job["source_format"],
            write_disposition=job["write_disposition"],
            create_disposition="CREATE_NEVER",
            max_bad_records=0,
            ignore_unknown_values=False,
        )
        try:
            result = self.client.get_job(job_id, **options)
        except self.not_found:
            try:
                result = self.client.load_table_from_uri(
                    job["uri"], destination, job_id=job_id, job_config=config, **options,
                )
            except self.conflict:
                result = self.client.get_job(job_id, **options)

        if (
            not isinstance(result, self.sdk.LoadJob)
            or result.job_id != job_id
            or result.project != options["project"]
            or (result.location or "").casefold() != job["location"].casefold()
            or result.destination != destination
            or list(result.source_uris or ()) != [job["uri"]]
            or result.source_format != job["source_format"]
            or result.write_disposition != job["write_disposition"]
            or result.create_disposition != "CREATE_NEVER"
            or result.max_bad_records not in (None, 0)
            or result.ignore_unknown_values
            or result.autodetect
            or result.schema != schema
        ):
            raise ValueError(f"Existing BigQuery job differs from plan: {job_id}")

        result.result()
        if result.error_result or result.output_rows != job["expected_rows"]:
            raise ValueError(f"BigQuery load failed reconciliation: {job_id}")
        return {
            "job_id": job_id,
            "destination": job["destination"],
            "location": job["location"],
            "output_rows": result.output_rows,
        }
