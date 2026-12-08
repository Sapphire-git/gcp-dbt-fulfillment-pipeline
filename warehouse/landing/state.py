"""Persist immutable publication plans and reconciliation state locally."""

import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path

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


def publication_status(database, identity, receipts=()):
    """Record successful load receipts atomically and return pending jobs in plan order."""
    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            "SELECT plan FROM publications WHERE identity = ?", (identity,)
        ).fetchone()
        if row is None:
            raise ValueError("Unknown publication identity")
        jobs = {job["job_id"]: job for job in json.loads(row[0])["jobs"]}
        connection.execute("""
            CREATE TABLE IF NOT EXISTS load_receipts (
                identity TEXT NOT NULL,
                job_id TEXT NOT NULL,
                output_rows INTEGER NOT NULL,
                PRIMARY KEY (identity, job_id)
            )
        """)
        for receipt in receipts:
            job_id = receipt["job_id"]
            job = jobs.get(job_id)
            output_rows = receipt["output_rows"]
            if (job is None or type(output_rows) is not int
                    or output_rows != job["expected_rows"]
                    or any(receipt[key] != job[key] for key in ("destination", "location"))):
                raise ValueError(f"Receipt does not match planned job: {job_id}")
            connection.execute(
                "INSERT INTO load_receipts VALUES (?, ?, ?) ON CONFLICT DO NOTHING",
                (identity, job_id, output_rows),
            )
        completed = {
            job_id for job_id, in connection.execute(
                "SELECT job_id FROM load_receipts WHERE identity = ?", (identity,)
            )
        }
        pending = [job for job_id, job in jobs.items() if job_id not in completed]
    return {"ready": not pending, "pending_jobs": pending}


def registered_publication_status(database, plan):
    """Read readiness for the exact plan without creating rows or tables."""
    encoded = json.dumps(plan, sort_keys=True)
    with closing(sqlite3.connect(Path(database).resolve().as_uri() + "?mode=ro", uri=True)) as connection:
        row = connection.execute(
            "SELECT identity, plan FROM publications WHERE batch_id = ?", (plan["batch_id"],)
        ).fetchone()
        if row is None:
            raise ValueError("Publication batch is not registered")
        identity, stored_plan = row
        if stored_plan != encoded:
            raise ValueError("Batch already registered with a different publication plan")
        receipt_table = connection.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'load_receipts'"
        ).fetchone()
        completed = {}
        if receipt_table:
            completed = dict(connection.execute(
                "SELECT job_id, output_rows FROM load_receipts WHERE identity = ?", (identity,)
            ))
    pending = [job for job in plan["jobs"]
               if completed.get(job["job_id"]) != job["expected_rows"]]
    return {"ready": not pending, "pending_jobs": pending}
