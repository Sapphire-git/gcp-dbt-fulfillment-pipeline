"""Print or explicitly run creation commands for a fresh fixture sandbox."""

import argparse
import os
from pathlib import Path
import re
import shlex
import subprocess

from ingestion.validate import CONTRACTS

ROOT = Path(__file__).resolve().parents[1]


def sandbox_target():
    values = {}
    for name, pattern in {
        "LANDING_BUCKET": r"[a-z0-9][a-z0-9-]{1,61}[a-z0-9]",
        "DBT_BIGQUERY_PROJECT": r"[a-z][a-z0-9-]{4,28}[a-z0-9]",
        "DBT_BIGQUERY_LANDING_DATASET": r"[A-Za-z0-9_]{1,1024}",
        "DBT_BIGQUERY_DATASET": r"[A-Za-z0-9_]{1,1024}",
        "DBT_BIGQUERY_LOCATION": r"[A-Za-z0-9-]+",
    }.items():
        value = os.environ.get(name, "")
        if not re.fullmatch(pattern, value):
            raise ValueError(f"Set {name} to a valid sandbox identifier")
        values[name] = value
    if values["DBT_BIGQUERY_LANDING_DATASET"] == values["DBT_BIGQUERY_DATASET"]:
        raise ValueError("Use separate landing and dbt datasets")
    return values


def setup_commands(target):
    project = target["DBT_BIGQUERY_PROJECT"]
    location = target["DBT_BIGQUERY_LOCATION"]
    landing = f"{project}:{target['DBT_BIGQUERY_LANDING_DATASET']}"
    output = f"{project}:{target['DBT_BIGQUERY_DATASET']}"
    bq = ["bq", f"--project_id={project}", f"--location={location}", "mk"]
    yield [
        "gcloud", "storage", "buckets", "create", f"gs://{target['LANDING_BUCKET']}",
        f"--project={project}", f"--location={location}",
        "--uniform-bucket-level-access", "--public-access-prevention",
    ]
    for dataset in (landing, output):
        yield [*bq, "--dataset", dataset]
    for source in CONTRACTS:
        yield [
            *bq, "--table", "--time_partitioning_type=DAY",
            "--time_partitioning_field=loaded_at", f"{landing}.{source}",
            str(ROOT / "warehouse" / "landing" / f"{source}.json"),
        ]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    try:
        target = sandbox_target()
    except ValueError as error:
        parser.error(str(error))
    for command in setup_commands(target):
        print(shlex.join(command), flush=True)
        if args.execute:
            subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
