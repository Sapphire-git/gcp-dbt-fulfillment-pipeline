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

Warehouse execution and production recovery evidence remain open. See the [roadmap](roadmap.md) for acceptance status.

## Local Airflow

Use Python 3.12 in a separate environment from dbt. Install the pinned
Airflow release with the matching upstream dependency constraints.

```bash
python3.12 -m venv .venv-airflow
source .venv-airflow/bin/activate
python -m pip install -r orchestration/requirements-airflow.txt \
  --constraint https://raw.githubusercontent.com/apache/airflow/constraints-3.2.2/constraints-3.12.txt
export AIRFLOW_HOME="$(mktemp -d)"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/orchestration/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export PYTHONPATH="$PWD"
airflow db migrate
```

From the repository root, use the fixture directory from the CLI example
above. The worker reads the replay root and database from its environment.
Keep the worker and database on the same local machine. Use a dedicated
database for the DAG and avoid simultaneous CLI writes to that database.

```bash
export FULFILLMENT_REPLAY_ROOT="$demo"
export FULFILLMENT_REPLAY_DB="$demo/airflow-replay.db"
airflow dags test fulfillment_local_replay \
  --conf '{"start":"2026-11-29","end":"2026-11-30","overlap_days":3}'
```

The DAG is manual, permits one active run and reports success after the
replay task completes. The runner enforces the 31-day limit and owns the
bounded retries for SQLite locks.

### Airflow replay and the warehouse handoff

Use the local DAG command above with start and end dates that match the
fixture directories. Set `FULFILLMENT_REPLAY_ROOT` to their parent and
`FULFILLMENT_REPLAY_DB` to a persistent SQLite path accessible to the worker.
Omit `overlap_days` for the default replay behavior. Keep one replay running
against that database at a time. Check that both `replay_batches` and
`report_success` completed before advancing the fixture run.

Airflow reports replay status for local SQLite. The operator takes the same
dated inputs through the [warehouse handoff](warehouse_deployment.md), where
the publisher separately reconciles BigQuery load receipts. Keep the fixture
directories, package artifacts and publication registry together with the
sandbox evidence. A successful Airflow task confirms local replay only.

If a dated input is missing, restore that fixture directory and rerun the same
range against the same replay database. For a warehouse failure, retry the
publication using the original package, target and registry. Advance to dbt
only after both published packages report readiness. Stop on a receipt mismatch
and inspect the planned job, stored receipt and existing object before retrying.
