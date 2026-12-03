"""Verify local landing package checksums, counts and metadata."""

import json
import re

from ingestion.load import read_rows
from ingestion.validate import CONTRACTS, valid_timestamp
from warehouse.landing.export import artifact_digests


def verify_package(directory):
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    batch_id, loaded_at = manifest["batch_id"], manifest["loaded_at"]
    if (batch_id != directory.name
            or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,127}", batch_id)
            or not valid_timestamp(loaded_at)):
        raise ValueError("Invalid landing batch metadata")
    if set(manifest["sources"]) != set(CONTRACTS):
        raise ValueError("Unexpected manifest sources")
    if manifest.get("artifacts") != artifact_digests(directory):
        raise ValueError("Artifact checksum mismatch. Regenerate older packages in a fresh output directory.")
    for source, counts in manifest["sources"].items():
        filename = f"{source}.jsonl"
        accepted = read_rows(directory / "accepted" / filename)
        rejected = read_rows(directory / "quarantine" / filename)
        if (counts["accepted"], counts["quarantined"], counts["input"]) != (
            len(accepted), len(rejected), len(accepted) + len(rejected)
        ):
            raise ValueError(f"Manifest counts do not reconcile for {source}")
        if any(row["batch_id"] != batch_id or row["loaded_at"] != loaded_at for row in accepted):
            raise ValueError(f"Row metadata does not match the manifest for {source}")
    return manifest
