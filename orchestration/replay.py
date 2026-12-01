"""Load an inclusive range of dated local source directories in order."""

import argparse
import json
import sqlite3
import time
from datetime import date, timedelta
from pathlib import Path

from ingestion.load import load


def replay(root, database, start, end, attempts=3, overlap_days=None):
    days = (end - start).days + 1
    if not 1 <= days <= 31:
        raise ValueError("Date range must span between 1 and 31 days")
    if not 1 <= attempts <= 3:
        raise ValueError("Attempts must be between 1 and 3")

    batch_ids = [(start + timedelta(days=offset)).isoformat() for offset in range(days)]
    for batch_id in batch_ids:
        for source in ("orders", "carrier", "returns"):
            path = root / batch_id / f"{source}.jsonl"
            if not path.is_file():
                raise FileNotFoundError(path)

    manifests = {}
    for batch_id in batch_ids:
        for attempt in range(attempts):
            try:
                manifests[batch_id] = load(root / batch_id, database, batch_id, overlap_days)
                break
            except sqlite3.OperationalError as error:
                code = getattr(error, "sqlite_errorcode", 0) & 0xFF
                if code not in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED) or attempt + 1 == attempts:
                    raise
                time.sleep(2 ** attempt)
    return manifests


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("database", type=Path)
    parser.add_argument("start", type=date.fromisoformat)
    parser.add_argument("end", type=date.fromisoformat)
    parser.add_argument("--attempts", type=int, default=3)
    parser.add_argument("--overlap-days", type=int)
    args = parser.parse_args()
    print(json.dumps(replay(args.root, args.database, args.start, args.end,
                            args.attempts, args.overlap_days), sort_keys=True))
