# ADR 0001 — Batch ingestion and warehouse transformations

**Status** — Proposed, pending implementation and validation.

Daily fulfillment reporting can use bounded batches. Python handles ingestion and schema validation, Cloud Storage retains original batches for replay, and BigQuery runs dbt transformations. Airflow coordinates the run and backfill parameters. Cloud deployment requires an approved environment.

Use deterministic order, carrier and return exports to control edge cases. Maintain one immutable manifest per batch with payload checksums. Land by batch ID, then deduplicate and merge by business key with explicit ordering. Commit the watermark after durable load and quality checks succeed. Use a configurable overlap when extracting incremental updates and replay affected order cohorts when late data changes KPI inputs.

An offline runner should exercise representative data cases. BigQuery-specific SQL and deployment behavior require separate integration checks. Daily batch latency fits the initial requirement. Revisit event streaming if operations need alerts before the next batch.
