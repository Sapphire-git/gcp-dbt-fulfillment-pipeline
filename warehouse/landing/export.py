"""Package validated source versions for the BigQuery landing tables."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion.fixtures import write_rows
from ingestion.load import read_rows
from ingestion.validate import CONTRACTS, valid_timestamp, validate


def project_row(source, row, batch_id, loaded_at):
    """Select contract fields while preserving the original tie-break payload."""
    strings, timestamps, quantities = CONTRACTS[source]
    return {
        **{field: row[field] for field in strings + timestamps + quantities},
        "batch_id": batch_id,
        "loaded_at": loaded_at,
        "canonical_payload": json.dumps(row, sort_keys=True),
    }


def artifact_digests(directory):
    return {
        f"{kind}/{source}.jsonl": hashlib.sha256(
            (directory / kind / f"{source}.jsonl").read_bytes()
        ).hexdigest()
        for kind in ("accepted", "quarantine")
        for source in CONTRACTS
    }


def publish(directory, output, batch_id, loaded_at):
    """Publish one complete local batch directory with its reconciled manifest."""
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,127}", batch_id):
        raise ValueError("Invalid batch ID")
    if not valid_timestamp(loaded_at):
        raise ValueError("loaded_at must be a UTC timestamp ending in Z")

    output.mkdir(parents=True, exist_ok=True)
    destination = output / batch_id
    manifest = {"batch_id": batch_id, "loaded_at": loaded_at, "sources": {}}
    with TemporaryDirectory(prefix=".landing-", dir=output) as temporary:
        root = Path(temporary)
        snapshot = root / "input"
        snapshot.mkdir()
        for source in CONTRACTS:
            filename = f"{source}.jsonl"
            payload = (directory / filename).read_bytes()
            (snapshot / filename).write_bytes(payload)
            manifest["sources"][source] = {"sha256": hashlib.sha256(payload).hexdigest()}

        validated = root / "validated"
        validate(snapshot, validated)
        staged = root / "batch"
        accepted_dir = staged / "accepted"
        quarantine_dir = staged / "quarantine"
        accepted_dir.mkdir(parents=True)
        quarantine_dir.mkdir()
        for source, counts in manifest["sources"].items():
            accepted = read_rows(validated / f"{source}.accepted.jsonl")
            rejected = read_rows(validated / f"{source}.quarantine.jsonl")
            counts.update(input=len(accepted) + len(rejected),
                          accepted=len(accepted), quarantined=len(rejected))
            write_rows(accepted_dir / f"{source}.jsonl",
                       (project_row(source, row, batch_id, loaded_at) for row in accepted))
            write_rows(quarantine_dir / f"{source}.jsonl", rejected)

        manifest["artifacts"] = artifact_digests(staged)
        (staged / "manifest.json").write_text(
            json.dumps(manifest, sort_keys=True) + "\n", encoding="utf-8"
        )
        if not destination.exists():
            try:
                staged.rename(destination)
                return manifest
            except OSError:
                if not destination.is_dir():
                    raise
        if any(not (destination / path.relative_to(staged)).is_file()
               or (destination / path.relative_to(staged)).read_bytes() != path.read_bytes()
               for path in staged.rglob("*") if path.is_file()):
            raise ValueError(f"Batch {batch_id!r} already has different or incomplete artifacts")
        return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("batch_id")
    parser.add_argument("loaded_at")
    args = parser.parse_args()
    print(json.dumps(publish(args.directory, args.output, args.batch_id, args.loaded_at),
                     sort_keys=True))
