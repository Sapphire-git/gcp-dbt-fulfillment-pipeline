# Local replay and recovery

Use Python 3.12 and an isolated temporary directory from the repository root.

```bash
demo="$(mktemp -d)"
python3 -m ingestion.fixtures "$demo/2026-11-29" --window history
python3 -m ingestion.fixtures "$demo/2026-11-30" --window incremental
python3 -m orchestration.replay "$demo" "$demo/replay.db" 2026-11-29 2026-11-30 --overlap-days 3
python3 -m orchestration.replay "$demo" "$demo/replay.db" 2026-11-29 2026-11-30 --overlap-days 3
python3 -m unittest discover -s tests -v
```

Each folder date is a batch label. Records retain their original event and
update timestamps. A range allows up to 31 consecutive dates. Preflight
requires all three files for each date. The runner loads batches in date
order and emits their manifests after the range succeeds.

| Failure | Recovery |
| --- | --- |
| Missing input | Restore the expected export and rerun the same range. |
| SQLite database busy or locked | Allow the existing writer to finish. The runner retries up to three total attempts per batch. Rerun the same range if retries are exhausted. |
| Manifest conflict | Recover the original bytes for that batch label. Use a separate database to validate a corrected historical export. |
| Outside the overlap window | Check source timestamps and the intended overlap before rerunning. |

Completed batches persist when a later batch fails. Replaying identical
inputs returns their saved manifests. Offline KPI reconciliation uses the
canonical rows and a SQLite compatibility layer for the dbt model queries.
For seed 42, delivery completes on November 3 in 176,400 seconds, no order
is overdue at the December 1 cutoff and the mature return cohort contains
one returned unit out of four.

Warehouse execution, Airflow integration and production recovery evidence
remain open. See the [roadmap](roadmap.md) for acceptance status.
