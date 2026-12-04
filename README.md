# GCP and dbt fulfillment pipeline

A portfolio data engineering project for analyzing delivery performance and returns. The intended users are fulfillment operations leads and analytics engineers.

**Status** — Offline fixture generation, quarantine and replay are implemented. BigQuery landing contracts, dbt staging and daily delivery KPIs are implemented. Overdue tracking, return KPIs, orchestration and the runnable cloud setup are pending.

## Project scope

Complete the project offline with a reproducible local demo, fixture-based checks and dbt parsing. Deliver configurable scripts and commands for Cloud Storage, BigQuery, dbt and Airflow so readers can run the pipeline in their own environment. Google Cloud provisioning, publication and execution are outside this project's completion criteria.

## Planned flow

```mermaid
flowchart TD
    Sources["Orders, carrier events, returns"] --> Ingest["Python validation and ingestion"]
    Ingest --> Raw["Cloud Storage raw zone"]
    Ingest --> Bad["Quarantine"]
    Raw --> BQ["BigQuery landing tables"]
    BQ --> DBT["dbt staging, facts and KPI marts"]
    Airflow["Airflow orchestration"] --> Ingest
    Airflow --> DBT
```

Track on-time delivery, lead time and cohort-based unit return rate. Each metric has an explicit grain, time window and eligibility rule in the [requirements](docs/business_requirements.md).

- [Architecture decision](architecture/decisions/0001-batch-first.md)
- [Delivery roadmap](docs/roadmap.md)
- [Development log](docs/development_log.md)

## Run the source checks locally

From the repository root, use Python 3 and a shell with `mktemp`. The commands use the standard library and write data to a temporary directory.

```bash
run_dir="$(mktemp -d)"
python3 -m ingestion.fixtures "$run_dir/source" --seed 42
python3 -m ingestion.validate "$run_dir/source" "$run_dir/validated"
python3 -m unittest discover -s tests -v
```

The fixture generator writes UTF-8 JSON Lines for orders, carrier events and returns. A fixed seed reproduces the same bytes, including duplicate orders, a late order correction, out-of-order shipment events, a partial return and invalid rows.

The validator checks required fields, nonblank strings, UTC timestamps and positive integer quantities. It writes accepted rows and a quarantine file per source. Each reject retains the source filename, 1-based line number, raw line and reason codes. The validator requires a new output directory for each run. If a run is interrupted, rerun into a fresh directory and treat the earlier output as incomplete. Accepted rows retain duplicate and late versions for the downstream merge.

| Source | Input lines | Accepted | Quarantined |
| --- | ---: | ---: | ---: |
| Orders | 4 | 3 | 1 |
| Carrier | 3 | 2 | 1 |
| Returns | 3 | 1 | 2 |

The Day 2 CLI smoke test reproduced these counts and all five offline contract tests passed. The next milestone adds batch manifests and historical and incremental replay. See the [next-session plan](docs/next_session.md).

## Replay historical and incremental batches

Run from the repository root with Python 3. Use a fresh directory for the demo.

```bash
demo=$(mktemp -d)
python3 -m ingestion.fixtures "$demo/history" --window history
python3 -m ingestion.fixtures "$demo/delta" --window incremental
python3 -m ingestion.load "$demo/history" "$demo/state.db" history
python3 -m ingestion.load "$demo/delta" "$demo/state.db" delta --overlap-days 3
python3 -m ingestion.load "$demo/delta" "$demo/state.db" delta --overlap-days 3
python3 -m unittest discover -s tests -v
```

The target contains one order line, two carrier events, and one return line.
The two batches contain six accepted records before version resolution and four
quarantined records. The second delta invocation returns the stored manifest
and leaves the database unchanged.

The loader snapshots each input file before hashing and validating it. SQLite
commits the manifest, quarantine, current records and per-source watermarks in
one transaction. Orders and returns choose the latest `updated_at`, and carrier
events choose the latest `ingested_at`. Equal timestamps resolve by taking the
lexicographically larger canonical JSON payload so replay order cannot change the
winner. The overlap is an inclusive lower bound on source version timestamps.
An older accepted row aborts the incremental batch. To intentionally replay
older history, use a new batch ID and omit the overlap option after confirming
the input window. The loader consumes prepared exports and leaves source-side
window extraction to a future integration.

## BigQuery landing and dbt staging

The [landing contracts](warehouse/landing/README.md) describe the three tables and the metadata required for replay and version selection. The staging views select one row per order line, carrier event or return ID.

With dbt Core and the BigQuery adapter installed, copy `dbt/profiles.yml.example` to `profiles.yml` in a local profile directory outside the repository. Then run `dbt parse --project-dir dbt --profiles-dir <profile-directory> --no-partial-parse`. Placeholder defaults support parsing. For optional execution in your own environment, set the project, dataset, landing dataset and location to match your setup. See the [development log](docs/development_log.md) for completed offline checks.

## Delivery models

`int_order_delivery` has one row per order. It uses the earliest placement
timestamp and, when all lines have a known promise, the earliest line promise.
The earliest valid full-order completion event sets delivery time.
`mart_daily_delivery` groups completed orders by UTC delivery date. Orders
without a known promise contribute to volume and elapsed time but are excluded
from the on-time rate. Overdue backlog and return cohorts are pending.

Run `python -m unittest discover -s tests -v` for the offline suite, including
delivery reconciliation against staged fixtures. The offline suite checks model logic using fixtures. BigQuery execution is optional for downstream users.
