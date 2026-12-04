"""Describe BigQuery load jobs for a verified local package without cloud calls."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from ingestion.validate import CONTRACTS
from warehouse.landing.verify import verify_package


def deployment_plan(directory, bucket, project, dataset, location):
    for value, pattern in (
        (bucket, r"[a-z0-9][a-z0-9._-]{1,220}[a-z0-9]"),
        (project, r"[a-z][a-z0-9-]{4,28}[a-z0-9]"),
        (dataset, r"[A-Za-z0-9_]{1,1024}"),
        (location, r"[A-Za-z0-9-]+"),
    ):
        if not re.fullmatch(pattern, value):
            raise ValueError(f"Invalid deployment identifier: {value!r}")
    manifest = verify_package(directory)
    batch = manifest["batch_id"]
    jobs = []
    for source in CONTRACTS:
        artifact = f"accepted/{source}.jsonl"
        if manifest["sources"][source]["accepted"] == 0:
            continue
        job = {
            "local_artifact": artifact,
            "uri": f"gs://{bucket}/accepted/{batch}/{source}.jsonl",
            "destination": f"{project}.{dataset}.{source}",
            "location": location,
            "schema": f"warehouse/landing/{source}.json",
            "source_format": "NEWLINE_DELIMITED_JSON",
            "write_disposition": "WRITE_APPEND",
            "sha256": manifest["artifacts"][artifact],
            "expected_rows": manifest["sources"][source]["accepted"],
        }
        identity = json.dumps(job, sort_keys=True).encode()
        jobs.append({"job_id": f"fulfillment_{hashlib.sha256(identity).hexdigest()}", **job})
    return {
        "batch_id": batch,
        "target": {"bucket": bucket, "project": project, "dataset": dataset, "location": location},
        "manifest_sha256": hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest(),
        "jobs": jobs,
        "quarantine": "local_only",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--location", required=True)
    args = parser.parse_args()
    print(json.dumps(deployment_plan(args.directory, args.bucket, args.project,
                                     args.dataset, args.location), sort_keys=True))
