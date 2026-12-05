# GCS and BigQuery deployment

The repository currently provides local ingestion and replay, BigQuery landing
schemas and dbt models. The remote publisher and infrastructure provisioning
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

## Warehouse validation and cost review

After the environment owner approves the sandbox, scope the smoke test to the
seed-42 historical and incremental fixtures. Confirm the profile points to
the sandbox before submitting jobs. Compare source counts and the late
correction against the [acceptance evidence](acceptance.md), and check reject
provenance in the quarantine artifacts.

The following command is for the approved environment after the landing tables
are reconciled. Use dbt Core 1.12.7 and dbt-bigquery 1.9.2. Copy
`dbt/profiles.yml.example` to `profiles.yml` in the directory supplied as
`PROFILE_DIR` and set the four environment variables above.

```bash
dbt build --project-dir dbt --profiles-dir "$PROFILE_DIR" --target dev \
  --vars '{"fulfillment_as_of":"2026-12-01T09:00:00Z"}'
```

Verify that staging selects the corrected source version and that the delivery,
overdue and return-cohort rows match the expected local fixture outputs. Save
the Git SHA, target location, cutoff, batch manifests, dbt run results, BigQuery
job IDs, bytes billed and KPI comparison. Repeat the suite against the same
reconciled inputs to confirm stable KPI rows. Source freshness policy is pending
and is separate from the build.

For on-demand pricing, estimate charges from total expected bytes billed across
the build, reconciliation and replay checks, using the sandbox region's rate.
Include Cloud Storage capacity and operations, BigQuery storage and any network
transfer. Dry-run read-only reconciliation queries and use maximum bytes billed
per on-demand query where supported. A per-query cap does not limit the sum of
all jobs. Agree on a total run envelope, retention and stop criteria with the
owner before execution. Use synthetic fixtures only and avoid relying on
`LIMIT` to reduce scans. Canonical staging requires access to retained history
for late corrections. A filter on new landing partitions alone would omit
earlier source versions.

See [BigQuery cost controls](https://docs.cloud.google.com/bigquery/docs/best-practices-costs)
and [dbt build behavior](https://docs.getdbt.com/docs/deploy/job-commands).

## Package a local fixture batch

Run from the repository root with Python 3.12.

```bash
demo="$(mktemp -d)"
python -m ingestion.fixtures "$demo/input" --window incremental
python -m warehouse.landing.export "$demo/input" "$demo/output" delta 2026-12-03T02:30:00Z
```

The local layout is `output/delta/accepted/<source>.jsonl`,
`output/delta/quarantine/<source>.jsonl` and `output/delta/manifest.json`.
The exporter hashes the exact input bytes and validates that same snapshot.
It publishes the completed directory in one rename. Keep the batch ID and UTC
load timestamp stable on retry. An identical retry verifies the artifacts on
disk, and changed inputs under the same ID are rejected. The seed-42 delta
produces two accepted rows and four rejects. Keep quarantine local or use an
approved restricted location when mapping the local layout to GCS.

## Review the offline load plan

Generate a fresh package using the preceding example, then run:

```bash
python -m warehouse.landing.plan "$demo/output/delta" \
  --bucket fixture-bucket --project fixture-project --dataset landing --location US
```

The planner checks SHA-256 digests for accepted and quarantine files, verifies
the manifest counts and checks accepted-row batch metadata. Packages from
before artifact digests were added must be regenerated in a fresh output
directory. The delta yields orders and carrier jobs. A source with zero accepted
rows has no load job. Quarantine remains local. The plan shows exact object
names, table names, fixture row counts and deterministic proposed job IDs.
The example identifiers are placeholders. The planner performs no cloud calls.

Treat job IDs as retry identifiers for the same target and payload. Before
executing loads, require immutable object creation and a durable publication
record that rejects changed content under the same batch ID. A new job ID
alone does not prevent a second append. Keep dbt gated until all expected
loads are reconciled.

### Reconcile load receipts offline

Use one persistent SQLite registry per deployment environment. Call
`register_publication(database, package_dir, bucket, project, dataset, location)`
with a verified package to get the publication identity. A retry returns the
same identity. Changes to the package manifest or target require a distinct batch ID.

Call `publication_status(database, identity)` for the pending jobs.
Pass successful receipts as the third argument, each with `job_id`,
`destination`, `location` and integer `output_rows`. A conflicting receipt
rolls back that submission. Accepted receipts survive reopening the registry,
and identical receipts can be submitted again. Zero-row sources have no job.
When all expected receipts reconcile, the status returns `ready=True`.
Use `python -m unittest discover -s tests -p test_publication_state.py`
to reproduce this workflow with simulated receipts. Cloud job lookup,
success verification and artifact upload still require an execution adapter.

## Offline publication execution and recovery

`warehouse.landing.executor.execute_publication` re-verifies the local package
and registers the deployment target before calling the injected clients. The
storage client must atomically create or reuse an object with the planned digest.
The load client must find or submit the planned job ID in its location, verify
the job configuration, and return a receipt only after successful completion.
The executor saves each matching receipt before proceeding. A retry uses the
same package, target and SQLite file. Quarantine files stay local.

Run `python -m unittest discover -s tests -p test_publication_executor.py` to
simulate an interrupted upload, lost load response and conflicting results.
On conflict, inspect the existing object or job and the plan before progressing.
Keep the registry alongside the corresponding verified package. The injected
test clients exercise recovery without contacting Google Cloud.

## Publish a verified package

From the repository root, run the fixture packaging example above. The CLI
prints the verified plan by default. This path requires no Google SDK or ADC.

```bash
python -m warehouse.landing.publish "$demo/output/delta" \
  --bucket fixture-bucket --project fixture-project --dataset landing --location US
```

For optional sandbox execution, install `warehouse/requirements-cloud.txt` in
a virtual environment. Use Application Default Credentials for the sandbox
identity. Create the landing tables using the schemas in this repository
before publishing. Supply the sandbox values below and use a registry path
whose parent directory exists on durable storage.

```bash
python -m warehouse.landing.publish "$demo/output/delta" \
  --bucket "$LANDING_BUCKET" --project "$DBT_BIGQUERY_PROJECT" \
  --dataset "$DBT_BIGQUERY_LANDING_DATASET" --location "$DBT_BIGQUERY_LOCATION" \
  --registry "$PUBLICATION_REGISTRY" --execute
```

Grant the publisher object create and read access on the landing bucket and
restrict object overwrite and deletion. For a retry, retain the same package,
target, objects and registry. The Storage adapter creates objects with a
generation precondition and compares bytes on conflict. BigQuery reuses a job
by project, location and deterministic ID, or submits a load using the planned
URI and schema. The adapter requires pre-existing tables and verifies the
configuration and loaded count before recording a receipt. A reported
`ready: true` indicates that all planned loads have matching receipts. Use that
signal before running downstream dbt. Investigate any failed BigQuery job or
receipt mismatch before attempting recovery.
