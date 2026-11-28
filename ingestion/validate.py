"""Validate JSON Lines exports and write accepted rows and traceable rejects."""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path

from ingestion.fixtures import write_rows

CONTRACTS = {
    "orders": (
        ("order_id", "line_id", "product_id"),
        ("ordered_at", "promised_at", "updated_at"),
        ("ordered_qty",),
    ),
    "carrier": (
        ("event_id", "order_id", "shipment_id", "event_type"),
        ("occurred_at", "ingested_at"),
        (),
    ),
    "returns": (
        ("return_id", "order_id", "line_id"),
        ("received_at", "updated_at"),
        ("returned_qty",),
    ),
}
UTC_TIMESTAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")


def valid_timestamp(value):
    if not isinstance(value, str) or not UTC_TIMESTAMP.fullmatch(value):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def record_errors(raw, source):
    try:
        row = json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        return None, ["invalid_json"]
    if not isinstance(row, dict):
        return None, ["expected_object"]

    errors = []
    strings, timestamps, quantities = CONTRACTS[source]
    for field in strings + timestamps + quantities:
        if field not in row:
            errors.append(f"missing:{field}")
            continue
        value = row[field]
        if field in strings and (not isinstance(value, str) or not value.strip()):
            errors.append(f"invalid_string:{field}")
        elif field in timestamps and not valid_timestamp(value):
            errors.append(f"invalid_timestamp:{field}")
        elif field in quantities and (type(value) is not int or value <= 0):
            errors.append(f"invalid_quantity:{field}")
    return row, errors


def validate(input_directory, output_directory):
    # Reserve a new directory so an interrupted or repeated run cannot mix outputs.
    output_directory.mkdir(parents=True, exist_ok=False)
    for source in CONTRACTS:
        filename = f"{source}.jsonl"
        accepted, rejected = [], []
        with (input_directory / filename).open(encoding="utf-8") as records:
            for line_number, line in enumerate(records, start=1):
                raw = line.rstrip("\n")
                row, errors = record_errors(raw, source)
                if errors:
                    rejected.append(dict(source=filename, line_number=line_number,
                                         reasons=errors, raw=raw))
                else:
                    accepted.append(row)
        write_rows(output_directory / f"{source}.accepted.jsonl", accepted)
        write_rows(output_directory / f"{source}.quarantine.jsonl", rejected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_directory", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    validate(args.input_directory, args.output_directory)
