"""Plan the fixture dbt build or run it after both publications reconcile."""

import argparse
import json
from pathlib import Path
import shlex
import sqlite3
import subprocess

from demo.acceptance import AS_OF
from warehouse.landing.plan import deployment_plan
from warehouse.landing.state import publication_status, register_publication
from warehouse.setup_sandbox import ROOT, sandbox_target

CUTOFF = json.dumps({"fulfillment_as_of": AS_OF}, separators=(",", ":"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history", type=Path)
    parser.add_argument("incremental", type=Path)
    parser.add_argument("--profiles-dir", required=True, type=Path)
    parser.add_argument("--registry", type=Path)
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args(argv)
    try:
        target = sandbox_target()
        publication_target = tuple(target[name] for name in (
            "LANDING_BUCKET", "DBT_BIGQUERY_PROJECT",
            "DBT_BIGQUERY_LANDING_DATASET", "DBT_BIGQUERY_LOCATION",
        ))
        packages = (args.history, args.incremental)
        if not (args.profiles_dir / "profiles.yml").is_file():
            raise ValueError("Copy dbt/profiles.yml.example to the profile directory as profiles.yml")
        plans = [deployment_plan(package, *publication_target) for package in packages]
        if plans[0]["batch_id"] == plans[1]["batch_id"] or not all(plan["jobs"] for plan in plans):
            raise ValueError("Supply two distinct nonempty fixture publications")
        if args.execute:
            if args.registry is None or not args.registry.is_file():
                raise ValueError("--execute requires an existing publication registry")
            for package in packages:
                identity = register_publication(args.registry, package, *publication_target)
                if not publication_status(args.registry, identity)["ready"]:
                    raise ValueError(f"Publication still pending for {package}")
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.error(str(error))

    command = [
        "dbt", "build", "--project-dir", str(ROOT / "dbt"),
        "--profiles-dir", str(args.profiles_dir.resolve()),
        "--target", "dev", "--vars", CUTOFF,
    ]
    print(shlex.join(command), flush=True)
    if args.execute:
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
