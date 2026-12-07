"""Emit deterministic manifests and KPI rows from an isolated fixture run."""

import json
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from demo.kpis import kpis
from ingestion.fixtures import generate
from orchestration.replay import replay


AS_OF = "2026-12-01T09:00:00Z"


def run_demo():
    start, end = date(2026, 11, 29), date(2026, 11, 30)
    with TemporaryDirectory() as directory:
        root = Path(directory)
        database = root / "replay.db"
        generate(root / start.isoformat(), 42, "history")
        generate(root / end.isoformat(), 42, "incremental")
        manifests = replay(root, database, start, end, overlap_days=3)
        delivery, overdue, returns = kpis(database, AS_OF)
        return {
            "as_of": AS_OF,
            "manifests": manifests,
            "delivery": delivery,
            "overdue": overdue,
            "return_cohorts": returns,
        }


if __name__ == "__main__":
    print(json.dumps(run_demo(), sort_keys=True))
