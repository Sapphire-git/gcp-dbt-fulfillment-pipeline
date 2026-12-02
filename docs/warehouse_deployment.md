# GCS and BigQuery deployment

The repository currently provides local ingestion and replay, BigQuery landing
schemas and dbt models. The cloud publisher and infrastructure provisioning
are pending. Use the following plan to review an isolated fixture environment
before requesting any cloud operation.

## Environment and access

| Input | Requirement |
| --- | --- |
| `DBT_BIGQUERY_PROJECT` | Approved sandbox project that hosts landing and dbt output and runs query jobs. |
| `DBT_BIGQUERY_LOCATION` | Location of both BigQuery datasets. Choose a Cloud Storage bucket location compatible with it under the BigQuery JSON load rules. |
| `DBT_BIGQUERY_LANDING_DATASET` | Dataset for `orders`, `carrier` and `returns`. Use the JSON schemas in `warehouse/landing`. |
| `DBT_BIGQUERY_DATASET` | Separate writable dataset for the dbt models. |
| GCS bucket and prefix | Private approved location for fixture artifacts. Confirm the retention period and storage charges first. |

Use the example dbt profile with Application Default Credentials. For local
validation, use a short-lived, approved identity. For eventual automation,
prefer workload identity federation with a dedicated principal. Grant the
load principal job creation in the sandbox project, read access to the exact
input objects and write access to landing only. Grant the dbt principal job
creation, read access to landing and write access to the dbt dataset. Have
the environment owner review permission grants separately.

## Batch publication contract

Use immutable object names under a shared batch ID.

| Object | Contents |
| --- | --- |
| `accepted/<batch_id>/<source>.jsonl` | Schema-projected UTF-8 newline-delimited JSON for one of the three sources. |
| `quarantine/<batch_id>/<source>.jsonl` | Rejected input and provenance, with restricted access. |
| `manifests/<batch_id>.json` | Batch identity, hashes and per-source input, accepted and rejected counts. Publish the ready marker only after reconciliation. |

Apply the [landing contract](../warehouse/landing/README.md) for batch metadata,
daily UTC partitioning and the canonical payload. Load accepted rows using exact
object names and explicit schemas. Compare each landing count for the batch
against its manifest before making the batch available to dbt. Keep consumers
paused during the initial fixture load and reconciliation. Before automating
publication, implement a way to prevent readers from seeing a partially loaded
batch across the three tables and verify replay with unchanged and changed
manifests.

See the [BigQuery JSON load documentation](https://docs.cloud.google.com/bigquery/docs/loading-data-cloud-storage-json).
