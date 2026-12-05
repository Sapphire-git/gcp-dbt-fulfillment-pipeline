"""Execute a verified publication plan through injected clients."""

import hashlib
from pathlib import Path

from warehouse.landing.clients import LoadClient, ObjectStore
from warehouse.landing.state import publication_status, register_publication


def execute_publication(
    database, directory, bucket, project, dataset, location, *,
    objects: ObjectStore, loads: LoadClient,
):
    """Resume pending jobs and persist each matching receipt before moving on."""
    directory = Path(directory)
    identity = register_publication(database, directory, bucket, project, dataset, location)
    status = publication_status(database, identity)
    for job in status["pending_jobs"]:
        content = (directory / job["local_artifact"]).read_bytes()
        if hashlib.sha256(content).hexdigest() != job["sha256"]:
            raise ValueError(f"Artifact changed after verification: {job['local_artifact']}")
        objects.ensure(job["uri"], content, job["sha256"])
        receipt = loads.ensure_loaded(job.copy())
        if receipt["job_id"] != job["job_id"]:
            raise ValueError(f"Client returned a receipt for a different job: {receipt['job_id']}")
        status = publication_status(database, identity, [receipt])
    return status
