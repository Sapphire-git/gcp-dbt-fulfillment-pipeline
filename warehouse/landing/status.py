"""Inspect a locally registered landing publication without cloud access."""

import argparse
import json
from pathlib import Path
import sqlite3

from warehouse.landing.plan import deployment_plan
from warehouse.landing.state import registered_publication_status


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--registry", required=True, type=Path)
    for option in ("bucket", "project", "dataset", "location"):
        parser.add_argument(f"--{option}", required=True)
    args = parser.parse_args(argv)
    try:
        plan = deployment_plan(args.directory, args.bucket, args.project, args.dataset, args.location)
        status = registered_publication_status(args.registry, plan)
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.error(str(error))
    print(json.dumps(status, sort_keys=True))


if __name__ == "__main__":
    main()
