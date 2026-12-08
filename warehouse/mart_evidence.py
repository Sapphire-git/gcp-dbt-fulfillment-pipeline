"""Print read-only capture commands for the three dbt fixture marts."""

import argparse
import json

from warehouse.query_budget import query_budget_flags
from warehouse.setup_sandbox import sandbox_target

MARTS = {
    "delivery": (
        "mart_daily_delivery", ("delivery_date",),
        ("delivery_date", "delivered_orders", "promised_delivered_orders", "on_time_orders",
         "on_time_delivery_rate", "average_delivery_lead_time_seconds"), (),
    ),
    "overdue": (
        "mart_overdue_orders", ("order_id",),
        ("order_id", "ordered_at", "promised_at", "as_of"), ("ordered_at", "promised_at", "as_of"),
    ),
    "return_cohorts": (
        "mart_return_cohorts", ("cohort_date", "product_id", "as_of"),
        ("cohort_date", "product_id", "as_of", "ordered_units", "returned_units", "unit_return_rate"),
        ("as_of",),
    ),
}


def capture_commands(target, *, maximum_bytes_billed=None, dry_run=False):
    project = target["DBT_BIGQUERY_PROJECT"]
    dataset = target["DBT_BIGQUERY_DATASET"]
    location = target["DBT_BIGQUERY_LOCATION"]
    commands = {}
    for key, (mart, grain, columns, timestamps) in MARTS.items():
        fields = ", ".join(
            f"FORMAT_TIMESTAMP('%Y-%m-%dT%H:%M:%SZ', {column}, 'UTC') AS {column}"
            if column in timestamps else column
            for column in columns
        )
        commands[key] = [
            "bq", f"--project_id={project}", f"--location={location}",
            "--format=prettyjson", "query", "--use_legacy_sql=false",
            *query_budget_flags(maximum_bytes_billed, dry_run=dry_run), "--max_rows=1000",
            f"SELECT {fields} FROM `{project}.{dataset}.{mart}` ORDER BY {', '.join(grain)}",
        ]
    return commands


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--maximum-bytes-billed", type=int)
    parser.add_argument("--dry-run", action="store_true", help="Print commands that estimate bytes without fetching rows")
    args = parser.parse_args(argv)
    try:
        commands = capture_commands(
            sandbox_target(), maximum_bytes_billed=args.maximum_bytes_billed, dry_run=args.dry_run,
        )
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(commands, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
