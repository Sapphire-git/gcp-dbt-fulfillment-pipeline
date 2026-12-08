# Project interview preparation

## How do you recover when the second batch in a range fails?

Each SQLite transaction commits the batch manifest, canonical records,
quarantine rows and watermarks together. In the recovery test, an invalid
carrier timestamp causes the second batch to roll back. The third batch
never starts. Fix the uncommitted export and rerun the same date range.
The first batch returns its saved manifest and the remaining batches
continue in order. Compare the final state to an independent clean run.

## What happens when two writers compete for the same database?

SQLite serializes writes. The runner retries only lock and busy errors,
with at most three total attempts per batch. Manifest identity keeps an
identical retry idempotent. A reused date with changed bytes raises a
manifest conflict. At warehouse scale, choose a concurrency policy for
shared windows and prove it with concurrent ingestion and replay tests.

## Why compare full and incremental KPI results?

A retry can leave row counts unchanged while changing canonical values.
The fixture checks compare KPI rows after both ingestion paths and after
replay. The return cohort is a useful example because a late correction to
ordered quantity changes the denominator. The local tests exercise the
mart SQL with SQLite compatibility functions for timestamp arithmetic.

## What would you verify before a BigQuery release?

Run the approved loader and dbt build against an isolated dataset. Verify
raw schemas, source-to-target counts, data tests and KPI reconciliation
using a known fixture and cutoff. Verify a rerun against the same input
and capture the job results and bytes processed. A successful local dbt
parse confirms project structure and declared tests. The warehouse run
provides evidence for adapter behavior and BigQuery execution.
