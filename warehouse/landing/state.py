"""Persist immutable publication plans and reconciliation state locally."""

import hashlib
import json
import sqlite3
from contextlib import closing

from warehouse.landing.plan import deployment_plan


def register_publication(database, directory, bucket, project, dataset, location):
    """Verify the package and bind its batch ID to one plan in this registry."""
    plan = deployment_plan(directory, bucket, project, dataset, location)
    encoded = json.dumps(plan, sort_keys=True)
    identity = hashlib.sha256(encoded.encode()).hexdigest()
    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS publications (
                batch_id TEXT PRIMARY KEY,
                identity TEXT NOT NULL UNIQUE,
                plan TEXT NOT NULL
            )
        """)
        connection.execute(
            "INSERT INTO publications VALUES (?, ?, ?) ON CONFLICT(batch_id) DO NOTHING",
            (plan["batch_id"], identity, encoded),
        )
        stored_plan, = connection.execute(
            "SELECT plan FROM publications WHERE batch_id = ?", (plan["batch_id"],)
        ).fetchone()
        if stored_plan != encoded:
            raise ValueError("Batch already registered with a different publication plan")
    return identity
