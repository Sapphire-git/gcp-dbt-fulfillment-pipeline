"""Load validated source exports into an offline SQLite replay target."""

import argparse
import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion.validate import CONTRACTS, validate

VERSIONS = {
    "orders": (("order_id", "line_id"), "updated_at"),
    "carrier": (("event_id",), "ingested_at"),
    "returns": (("return_id",), "updated_at"),
}


def load(directory, database, batch_id, overlap_days=None):
    """Commit accepted rows, quarantine and manifest in one transaction."""
    if overlap_days is not None and not 0 <= overlap_days <= 36500:
        raise ValueError("Overlap must be between 0 and 36500 days")
    with TemporaryDirectory() as temp:
        snapshot = Path(temp)
        manifest = {}
        for source in CONTRACTS:
            filename = f"{source}.jsonl"
            payload = (directory / filename).read_bytes()
            (snapshot / filename).write_bytes(payload)
            manifest[source] = {"sha256": hashlib.sha256(payload).hexdigest()}
        output = snapshot / "validated"
        validate(snapshot, output)
        accepted = {}
        rejected = {}
        for source in CONTRACTS:
            accepted[source] = read_rows(output / f"{source}.accepted.jsonl")
            rejected[source] = read_rows(output / f"{source}.quarantine.jsonl")
            manifest[source].update(accepted=len(accepted[source]),
                                    quarantined=len(rejected[source]),
                                    input=len(accepted[source]) + len(rejected[source]))

    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS batches (
                batch_id TEXT PRIMARY KEY, manifest TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS records (
                source TEXT, source_key TEXT, version TEXT NOT NULL,
                payload TEXT NOT NULL, PRIMARY KEY (source, source_key)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS quarantine (
                batch_id TEXT, source TEXT, line_number INTEGER, payload TEXT NOT NULL,
                PRIMARY KEY (batch_id, source, line_number)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS watermarks (
                source TEXT PRIMARY KEY, version TEXT NOT NULL
            )
        """)
        previous = connection.execute(
            "SELECT manifest FROM batches WHERE batch_id = ?", (batch_id,)
        ).fetchone()
        if previous:
            if json.loads(previous[0]) != manifest:
                raise ValueError(f"Batch {batch_id!r} already has a different manifest")
            return manifest

        for source, (keys, version_field) in VERSIONS.items():
            watermark = connection.execute(
                "SELECT version FROM watermarks WHERE source = ?", (source,)
            ).fetchone()
            if overlap_days is not None and watermark:
                lower_bound = (datetime.fromisoformat(watermark[0].replace("Z", "+00:00"))
                               - timedelta(days=overlap_days))
                if any(datetime.fromisoformat(row[version_field].replace("Z", "+00:00"))
                       < lower_bound for row in accepted[source]):
                    raise ValueError(f"{source} contains rows outside the overlap window")
            for row in accepted[source]:
                key = json.dumps([row[field] for field in keys])
                payload = json.dumps(row, sort_keys=True)
                connection.execute("""
                    INSERT INTO records VALUES (?, ?, ?, ?)
                    ON CONFLICT (source, source_key) DO UPDATE SET
                        version = excluded.version, payload = excluded.payload
                    WHERE (excluded.version, excluded.payload) >
                          (records.version, records.payload)
                """, (source, key, row[version_field], payload))
            if accepted[source]:
                connection.execute("""
                    INSERT INTO watermarks VALUES (?, ?)
                    ON CONFLICT (source) DO UPDATE SET
                        version = max(watermarks.version, excluded.version)
                """, (source, max(row[version_field] for row in accepted[source])))
            connection.executemany(
                "INSERT INTO quarantine VALUES (?, ?, ?, ?)",
                [(batch_id, source, row["line_number"], json.dumps(row, sort_keys=True))
                 for row in rejected[source]],
            )
        connection.execute("INSERT INTO batches VALUES (?, ?)",
                           (batch_id, json.dumps(manifest, sort_keys=True)))
    return manifest


def read_rows(path):
    with path.open(encoding="utf-8") as records:
        return [json.loads(line) for line in records]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("database", type=Path)
    parser.add_argument("batch_id")
    parser.add_argument("--overlap-days", type=int)
    args = parser.parse_args()
    print(json.dumps(load(args.directory, args.database, args.batch_id, args.overlap_days), sort_keys=True))
