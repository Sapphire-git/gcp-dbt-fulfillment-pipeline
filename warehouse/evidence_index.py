"""Create a deterministic checksum index of required sandbox capture files."""

import argparse
import hashlib
import json
from pathlib import Path

REQUIRED_FILES = sorted([
    "fulfillment-acceptance.json", "mart-comparison.json", "dbt/manifest.json",
    "dbt/run_results.json", "dbt/summary.json", "marts/commands.json",
    "marts/delivery.json", "marts/overdue.json", "marts/return_cohorts.json",
    *(f"{batch}/{name}.json" for batch in ("history", "delta")
      for name in ("plan", "orders", "carrier", "returns", "comparison")),
])


def evidence_index(directory):
    files = {}
    for name in REQUIRED_FILES:
        path = directory / name
        if not path.is_file():
            raise ValueError(f"Missing evidence file: {name}")
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        files[name] = digest
    return {"version": 1, "sha256": files}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    try:
        index = evidence_index(args.directory)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(index, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
