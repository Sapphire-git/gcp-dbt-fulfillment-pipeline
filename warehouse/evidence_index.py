"""Create or verify a deterministic checksum index of sandbox captures."""

import argparse
import hashlib
import json
from pathlib import Path
import re

from demo.acceptance import AS_OF
from warehouse.setup_sandbox import sandbox_target

REQUIRED_FILES = sorted([
    "fulfillment-acceptance.json", "mart-comparison.json", "dbt/manifest.json",
    "dbt/run_results.json", "dbt/summary.json", "marts/commands.json",
    "marts/delivery.json", "marts/overdue.json", "marts/return_cohorts.json",
    *(f"{batch}/{name}.json" for batch in ("history", "delta")
      for name in ("plan", "orders", "carrier", "returns", "comparison")),
])


def run_provenance(git_sha):
    if not re.fullmatch(r"[0-9a-f]{40}", git_sha):
        raise ValueError("Provide a full lowercase Git commit SHA")
    return {"git_sha": git_sha, "target": sandbox_target(), "fixture_cutoff": AS_OF}


def evidence_index(directory, *, provenance=None):
    files = {}
    for name in REQUIRED_FILES:
        path = directory / name
        if not path.is_file():
            raise ValueError(f"Missing evidence file: {name}")
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        files[name] = digest
    index = {"version": 1, "sha256": files}
    if provenance is not None:
        index["provenance"] = provenance
    return index


def verify_index(directory, expected, *, provenance=None):
    if expected.get("provenance") != provenance:
        raise ValueError("Saved evidence provenance does not match the reviewed run")
    saved = expected["sha256"]
    if expected["version"] != 1 or not isinstance(saved, dict) or set(saved) != set(REQUIRED_FILES):
        raise ValueError("Index does not cover the required evidence files")
    actual = evidence_index(directory)["sha256"]
    return [name for name in REQUIRED_FILES if actual[name] != saved[name]]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--verify", type=Path, metavar="INDEX")
    parser.add_argument("--git-sha", help="Record or verify the reviewed Git SHA and sandbox environment")
    args = parser.parse_args(argv)
    try:
        provenance = run_provenance(args.git_sha) if args.git_sha is not None else None
        if args.verify is None:
            result = evidence_index(args.directory, provenance=provenance)
        else:
            changed = verify_index(
                args.directory, json.loads(args.verify.read_text()), provenance=provenance,
            )
            result = {"matches": not changed, "changed": changed}
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(args.verify is not None and not result["matches"])


if __name__ == "__main__":
    raise SystemExit(main())
