"""Print read-only BigQuery count commands for a verified landing package."""

import argparse
import json
from pathlib import Path

from ingestion.validate import CONTRACTS
from warehouse.landing.plan import deployment_plan
from warehouse.query_budget import query_budget_flags
from warehouse.setup_sandbox import sandbox_target


def reconciliation_plan(directory, bucket, project, dataset, location, *, maximum_bytes_billed=None, dry_run=False):
    plan = deployment_plan(directory, bucket, project, dataset, location)
    counts = {job["destination"]: job["expected_rows"] for job in plan["jobs"]}
    return {
        source: {
            "expected_rows": counts.get(f"{project}.{dataset}.{source}", 0),
            "command": [
                "bq", f"--project_id={project}", f"--location={location}",
                "--format=prettyjson", "query", "--use_legacy_sql=false",
                *query_budget_flags(maximum_bytes_billed, dry_run=dry_run),
                f"--parameter=batch_id:STRING:{plan['batch_id']}",
                f"SELECT COUNT(*) AS row_count FROM `{project}.{dataset}.{source}` "
                "WHERE batch_id = @batch_id",
            ],
        }
        for source in CONTRACTS
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--maximum-bytes-billed", type=int)
    parser.add_argument("--dry-run", action="store_true", help="Print commands that estimate bytes without fetching rows")
    args = parser.parse_args(argv)
    try:
        target = sandbox_target()
        plan = reconciliation_plan(
            args.directory, target["LANDING_BUCKET"], target["DBT_BIGQUERY_PROJECT"],
            target["DBT_BIGQUERY_LANDING_DATASET"], target["DBT_BIGQUERY_LOCATION"],
            maximum_bytes_billed=args.maximum_bytes_billed, dry_run=args.dry_run,
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(plan, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
