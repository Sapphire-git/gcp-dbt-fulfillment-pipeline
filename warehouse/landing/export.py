"""Package validated source versions for the BigQuery landing tables."""

import json

from ingestion.validate import CONTRACTS


def project_row(source, row, batch_id, loaded_at):
    """Select contract fields while preserving the original tie-break payload."""
    strings, timestamps, quantities = CONTRACTS[source]
    return {
        **{field: row[field] for field in strings + timestamps + quantities},
        "batch_id": batch_id,
        "loaded_at": loaded_at,
        "canonical_payload": json.dumps(row, sort_keys=True),
    }
