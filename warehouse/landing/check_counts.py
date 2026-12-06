"""Compare a saved reconciliation plan against captured BigQuery count results."""

import argparse
import json
from pathlib import Path

from ingestion.validate import CONTRACTS


def compare_counts(plan, results):
    comparison = {}
    for source in CONTRACTS:
        expected = plan[source]["expected_rows"]
        rows = json.loads((results / f"{source}.json").read_text())
        if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
            raise ValueError(f"{source}: expected exactly one result row")
        count = rows[0].get("row_count")
        if isinstance(count, str) and count.isascii() and count.isdecimal():
            count = int(count)
        if type(count) is not int or count < 0:
            raise ValueError(f"{source}: expected a nonnegative row_count")
        comparison[source] = {"expected": expected, "observed": count, "matches": expected == count}
    return comparison


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args(argv)
    try:
        comparison = compare_counts(json.loads(args.plan.read_text()), args.results)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(comparison, indent=2, sort_keys=True))
    return 0 if all(row["matches"] for row in comparison.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
