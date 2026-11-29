"""Generate deterministic, synthetic source exports as UTF-8 JSON Lines."""

import argparse
import json
import random
from pathlib import Path


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as output:
        for row in rows:
            output.write(json.dumps(row, sort_keys=True) + "\n")


def generate(directory, seed, window="full"):
    rng = random.Random(seed)
    order = dict(order_id="O1", line_id="L1", product_id=f"P{rng.randrange(1000):03}",
                 ordered_at="2026-11-01T09:00:00Z", promised_at="2026-11-04T18:00:00Z",
                 ordered_qty=rng.randint(3, 9), updated_at="2026-11-01T09:00:00Z")
    partial = dict(event_id="E1", order_id="O1", shipment_id="S1",
                   event_type="shipment_delivered", occurred_at="2026-11-02T10:00:00Z",
                   ingested_at="2026-11-05T10:00:00Z")
    complete = dict(partial, event_id="E2", shipment_id="S2",
                    event_type="order_delivered", occurred_at="2026-11-03T10:00:00Z",
                    ingested_at="2026-11-03T10:30:00Z")
    returned = dict(return_id="R1", order_id="O1", line_id="L1", returned_qty=1,
                    received_at="2026-11-08T10:00:00Z", updated_at="2026-11-08T10:00:00Z")
    directory.mkdir(parents=True, exist_ok=True)
    history = {
        "orders": [order, order],
        "carrier": [complete],
        "returns": [returned],
    }
    incremental = {
        "orders": [dict(order, ordered_qty=order["ordered_qty"] + 1,
                        updated_at="2026-11-10T09:00:00Z"),
                   dict(order, line_id="L2", ordered_qty=0)],
        "carrier": [partial, dict(partial, event_id="", occurred_at="bad-timestamp")],
        "returns": [dict(returned, return_id="R2", returned_qty=-1)],
    }
    for source in history:
        rows = []
        if window in ("full", "history"):
            rows.extend(history[source])
        if window in ("full", "incremental"):
            rows.extend(incremental[source])
        write_rows(directory / f"{source}.jsonl", rows)
    if window in ("full", "incremental"):
        with (directory / "returns.jsonl").open("a", encoding="utf-8", newline="\n") as output:
            output.write("{malformed json}\n")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--window", choices=("full", "history", "incremental"), default="full")
    args = parser.parse_args()
    generate(args.directory, args.seed, args.window)
