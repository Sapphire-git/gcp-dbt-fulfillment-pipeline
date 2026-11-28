# GCP and dbt fulfillment pipeline

A portfolio data engineering project for analyzing delivery performance and returns. The intended users are fulfillment operations leads and analytics engineers.

**Status** — Project foundation. Source contracts, KPI definitions and the proposed architecture are documented. Pipeline execution and cloud deployment are pending.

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

Setup and deployment instructions will be added alongside validated entry points. The project starts with generated data so the same cases can be reproduced locally.
