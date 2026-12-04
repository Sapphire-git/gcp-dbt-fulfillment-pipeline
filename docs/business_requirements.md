# Fulfillment analytics requirements

Operations leads need to find late deliveries and identify which products are returned most often. Analysts need figures that agree with source data and remain correct after retries and late corrections.

## Input contracts

| Source | Grain | Required fields |
| --- | --- | --- |
| Order export | Order line | order_id, line_id, product_id, ordered_at, promised_at, ordered_qty, updated_at |
| Carrier feed | Shipment event | event_id, order_id, shipment_id, event_type, occurred_at, ingested_at |
| Returns export | Return line | return_id, order_id, line_id, returned_qty, received_at, updated_at |

Use independently generated, deterministic synthetic exports that can be regenerated locally. Include out-of-order delivery events, duplicates, partial shipments, partial returns, invalid records and late updates. Initial scope uses full-order completion delivery events as the carrier's explicit signal that all shipments arrived. Use UTC for stored timestamps and operational date boundaries.

## KPIs

- On-time delivery rate. Orders completed by their promise timestamp divided by delivered orders with a known promise, grouped by delivery date. Undelivered overdue orders are tracked separately.
- Delivery lead time. Elapsed time from order placement to full-order delivery, at order grain.
- Unit return rate. Returned units divided by ordered units for the same order-date cohort. Use an explicit as-of cutoff and a 30-day observation window from order placement. Exclude cohorts that have not matured at the cutoff.

## Acceptance criteria

- A documented command generates repeatable fixtures and runs an end-to-end local demo with expected KPIs.
- Historical load and incremental replay reconcile against expected records. Replaying a batch leaves target counts and KPI output unchanged.
- Late corrections update affected rows and marts. Invalid rows remain traceable in quarantine.
- dbt models enumerate grain and keys. Tests cover uniqueness, relationships and agreed KPI examples.
- Orchestration supports bounded retries and date-range backfills. CI runs applicable offline checks. The runbook explains triage and recovery.
- Provide configurable scripts and a runbook for Cloud Storage setup and uploads, BigQuery setup and loads, the dbt build, and Airflow execution. Document authentication, configuration, cost controls and offline validation evidence. Readers may execute these assets in their own environment.
