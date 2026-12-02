"""Manually replay dated fixture batches on a local Airflow worker."""

import logging
import os
from datetime import date
from pathlib import Path

from airflow.sdk import DAG, Param, get_current_context, task

from orchestration.replay import replay


with DAG(
    dag_id="fulfillment_local_replay",
    schedule=None,
    catchup=False,
    max_active_runs=1,
    params={
        "start": Param(type="string", format="date"),
        "end": Param(type="string", format="date"),
        "overlap_days": Param(None, type=["integer", "null"], minimum=0),
    },
    tags=["fulfillment", "local"],
) as dag:

    @task(retries=0)
    def replay_batches():
        params = get_current_context()["params"]
        manifests = replay(
            Path(os.environ["FULFILLMENT_REPLAY_ROOT"]),
            Path(os.environ["FULFILLMENT_REPLAY_DB"]),
            date.fromisoformat(params["start"]),
            date.fromisoformat(params["end"]),
            overlap_days=params["overlap_days"],
        )
        return len(manifests)

    @task
    def report_success(batch_count):
        logging.getLogger(__name__).info("Replayed %d batch(es)", batch_count)

    report_success(replay_batches())
