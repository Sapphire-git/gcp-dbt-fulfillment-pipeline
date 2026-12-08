"""Compare captured fixture mart rows with the deterministic demo report."""

import argparse
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path

from demo.acceptance import AS_OF
from warehouse.mart_evidence import MARTS

FLOAT_COLUMNS = {"on_time_delivery_rate", "average_delivery_lead_time_seconds", "unit_return_rate"}


def matches(column, expected, observed):
    if expected is None or isinstance(expected, str):
        return expected == observed
    if type(observed) not in (str, int, float):
        return False
    try:
        actual = Decimal(str(observed))
    except InvalidOperation:
        return False
    if not actual.is_finite():
        return False
    target = Decimal(str(expected))
    if column in FLOAT_COLUMNS:
        return abs(actual - target) <= Decimal("1e-12") * max(1, abs(target))
    return actual == target


def compare_marts(report, results):
    if report.get("as_of") != AS_OF:
        raise ValueError(f"Expected fixture cutoff {AS_OF}")
    comparison = {}
    for key, (_, grain, columns, _) in MARTS.items():
        expected = {
            tuple(row[column] for column in grain): row
            for values in report[key]
            for row in [dict(zip(columns, values, strict=True))]
        }
        capture = json.loads((results / f"{key}.json").read_text())
        if not isinstance(capture, list):
            raise ValueError(f"{key}: expected a JSON row array")
        observed = {}
        for row in capture:
            if not isinstance(row, dict) or set(row) != set(columns):
                raise ValueError(f"{key}: capture columns do not match the query")
            identity = tuple(row[column] for column in grain)
            if not all(isinstance(value, str) for value in identity):
                raise ValueError(f"{key}: expected string grain keys")
            if identity in observed:
                raise ValueError(f"{key}: duplicate grain {identity}")
            observed[identity] = row
        differences = [
            {"key": identity, "column": column, "expected": expected[identity][column],
             "observed": observed[identity][column]}
            for identity in sorted(expected.keys() & observed.keys())
            for column in columns
            if not matches(column, expected[identity][column], observed[identity][column])
        ]
        comparison[key] = {
            "missing": sorted(expected.keys() - observed.keys()),
            "unexpected": sorted(observed.keys() - expected.keys()),
            "differences": differences,
        }
    return comparison


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("results", type=Path)
    args = parser.parse_args(argv)
    try:
        comparison = compare_marts(json.loads(args.report.read_text()), args.results)
    except (OSError, ValueError, AttributeError, TypeError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps(comparison, indent=2, sort_keys=True))
    return int(any(any(mart.values()) for mart in comparison.values()))


if __name__ == "__main__":
    raise SystemExit(main())
