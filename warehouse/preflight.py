"""Review fixture sandbox prerequisites and commands without making cloud calls."""

import argparse
import json
from pathlib import Path
import shutil

from demo.acceptance import AS_OF
from warehouse.setup_sandbox import ROOT, sandbox_target, setup_commands


def preflight(profiles_dir, packages, registry):
    target = sandbox_target()
    profile = profiles_dir / "profiles.yml"
    example = ROOT / "dbt" / "profiles.yml.example"
    if profile.read_bytes() != example.read_bytes():
        raise ValueError("Copy the unchanged dbt/profiles.yml.example into the profile directory")
    if not registry.parent.is_dir():
        raise ValueError("The publication registry parent directory must exist")
    setup = list(setup_commands(target))
    schemas = [command[-1] for command in setup if "--table" in command]
    if not all(Path(schema).is_file() for schema in schemas):
        raise ValueError("A required landing schema is missing")
    history, delta = (str(packages / batch) for batch in ("history", "delta"))
    publication_options = [
        "--bucket", target["LANDING_BUCKET"], "--project", target["DBT_BIGQUERY_PROJECT"],
        "--dataset", target["DBT_BIGQUERY_LANDING_DATASET"],
        "--location", target["DBT_BIGQUERY_LOCATION"], "--registry", str(registry),
    ]
    return {
        "target": target,
        "fixture_cutoff": AS_OF,
        "profile": str(profile),
        "schemas": schemas,
        "tools_on_path": {tool: shutil.which(tool) is not None for tool in ("gcloud", "bq", "dbt")},
        "setup_to_review": setup,
        "publication_preview": [
            ["python", "-m", "warehouse.landing.publish", package, *publication_options]
            for package in (history, delta)
        ],
        "build_preview": [
            "python", "-m", "warehouse.build_sandbox", history, delta,
            "--profiles-dir", str(profiles_dir), "--registry", str(registry),
        ],
        "review_before_execution": [
            "Confirm approved sandbox target, identity, retention and cost envelope.",
            "Generate and verify both fixture packages before reviewing the publication commands.",
            "Use one durable registry and reconcile both batches before running dbt.",
        ],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profiles-dir", required=True, type=Path)
    parser.add_argument("--packages", required=True, type=Path)
    parser.add_argument("--registry", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        plan = preflight(args.profiles_dir, args.packages, args.registry)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(plan, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
