"""Plan locally by default or explicitly publish a verified landing package."""

import argparse
import json
from pathlib import Path

from warehouse.landing.bigquery_load import BigQueryLoads
from warehouse.landing.executor import execute_publication
from warehouse.landing.gcs import CloudStorageObjects
from warehouse.landing.plan import deployment_plan


def cloud_clients(project):
    from google.api_core.exceptions import Conflict, NotFound, PreconditionFailed
    from google.cloud import bigquery, storage

    return {
        "objects": CloudStorageObjects(storage.Client(project=project), PreconditionFailed),
        "loads": BigQueryLoads(bigquery.Client(project=project), bigquery, NotFound, Conflict),
    }


def main(argv=None, *, client_factory=cloud_clients):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    for option in ("bucket", "project", "dataset", "location"):
        parser.add_argument(f"--{option}", required=True)
    parser.add_argument("--registry", type=Path, help="Durable SQLite registry path")
    parser.add_argument("--execute", action="store_true", help="Enable Google Cloud calls")
    args = parser.parse_args(argv)
    target = (args.directory, args.bucket, args.project, args.dataset, args.location)
    if args.execute and args.registry is None:
        parser.error("--execute requires --registry")
    plan = deployment_plan(*target)
    if args.execute:
        plan = execute_publication(args.registry, *target, **client_factory(args.project))
    print(json.dumps(plan, sort_keys=True))


if __name__ == "__main__":
    main()
