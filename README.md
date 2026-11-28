# GCP and dbt fulfillment pipeline

A portfolio data engineering project for analyzing delivery performance and returns. The intended users are fulfillment operations leads and analytics engineers.

**Status** — Day 2 completed offline fixture generation, record validation and quarantine. Historical loading, incremental replay, analytics models and cloud deployment are pending.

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
