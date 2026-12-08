# GCS and BigQuery deployment

The repository provides local ingestion and replay, BigQuery landing schemas,
a resumable publisher and dbt models. Review the commands offline before an
owner runs them in an isolated fixture environment.

## Environment and access

| Input | Requirement |
| --- | --- |
| `DBT_BIGQUERY_PROJECT` | Approved sandbox project that hosts landing and dbt output and runs query jobs. |
| `DBT_BIGQUERY_LOCATION` | Location of both BigQuery datasets. Choose a Cloud Storage bucket location compatible with it under the BigQuery JSON load rules. |
| `DBT_BIGQUERY_LANDING_DATASET` | Dataset for `orders`, `carrier` and `returns`. Use the JSON schemas in `warehouse/landing`. |
| `DBT_BIGQUERY_DATASET` | Separate writable dataset for the dbt models. |
| `LANDING_BUCKET` | Private approved location for fixture artifacts. Confirm the retention period and storage charges first. |

Use the example dbt profile with Application Default Credentials. For optional cloud execution, use a short-lived, approved identity. For eventual automation,
prefer workload identity federation with a dedicated principal. Grant the
load principal job creation in the sandbox project, read access to the exact
input objects and write access to landing only. Grant the dbt principal job
creation, read access to landing and write access to the dbt dataset. Have
the environment owner review permission grants separately.

## Preflight the reader sandbox

Export the environment inputs above and copy the unchanged example dbt
profile to `"$PROFILE_DIR/profiles.yml"`. Choose the package parent and an
existing parent directory for the durable SQLite registry.

```bash
python -m warehouse.preflight --profiles-dir "$PROFILE_DIR" \
  --packages "$demo/output" --registry "$PUBLICATION_REGISTRY"
```

The preflight reads local files and checks whether the three tools are on
PATH. It prints the target and command arguments for review without
creating resources, packages or registry entries. Confirm identity, cost
envelope and tool versions separately before any optional execution.

## Set up a fresh reader sandbox

Export the four BigQuery inputs above and `LANDING_BUCKET` (the bucket name
without `gs://`). Run commands from the repository root. Choose a fresh bucket
and two empty datasets. The setup uses one location for all resources.

```bash
python -m warehouse.setup_sandbox
```

Review the printed commands. An authorized reader can rerun the module with
`--execute` using authenticated `gcloud` and `bq` CLIs. The steps create a
private bucket, both datasets and three landing tables partitioned daily on
`loaded_at`. The script stops on the first failed command. After partial
creation, inspect the existing resources and execute only the remaining
reviewed commands. Preserve the original resource locations and schemas.

## Batch publication contract

The publisher uploads only accepted files to
`accepted/<batch_id>/<source>.jsonl`. Manifests and quarantine stay local.
Keep consumers paused during loading and use the SQLite registry to
reconcile all planned load receipts before building downstream models.

See the [landing contract](../warehouse/landing/README.md) and the
[BigQuery JSON load documentation](https://docs.cloud.google.com/bigquery/docs/loading-data-cloud-storage-json).

## Warehouse validation and cost review

After the environment owner approves the sandbox, scope the smoke test to the
seed-42 historical and incremental fixtures. Confirm the profile points to
the sandbox before submitting jobs. Compare source counts and the late
correction against the [acceptance evidence](acceptance.md), and check reject
provenance in the quarantine artifacts.

Use dbt Core 1.12.7 and dbt-bigquery 1.9.2. Copy
`dbt/profiles.yml.example` unchanged to `$PROFILE_DIR/profiles.yml`.
Package both seed-42 windows with distinct batch IDs:

```bash
demo="$(mktemp -d)"
python -m ingestion.fixtures "$demo/history" --window history
python -m ingestion.fixtures "$demo/incremental" --window incremental
python -m warehouse.landing.export "$demo/history" "$demo/output" history 2026-12-01T08:00:00Z
python -m warehouse.landing.export "$demo/incremental" "$demo/output" delta 2026-12-01T08:30:00Z
```

Publish `"$demo/output/history"` then `"$demo/output/delta"` using the
[publication execution command](#publish-a-verified-package). Substitute the
history path for the first call and use the same target and registry for both. The following command validates
both packages and prints the fixed-cutoff build locally:

```bash
python -m warehouse.build_sandbox "$demo/output/history" "$demo/output/delta" \
  --profiles-dir "$PROFILE_DIR" --registry "$PUBLICATION_REGISTRY"
```

An authorized reader adds `--execute` after both publications reconcile. The
launcher checks both plans against the registry and stops if any planned
receipt is pending. Use the unchanged profile and a dedicated fixture target.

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

Use the [sandbox evidence procedure](sandbox_evidence.md) for batch count
comparisons, dbt artifacts and the handoff checklist.
