"""Reconcile offline KPI rows after full load, incremental load and replay."""

import json
import sqlite3
import unittest
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from ingestion.fixtures import generate
from ingestion.load import load
from test_delivery import model_sql


def kpis(database, cutoff):
    with closing(sqlite3.connect(database)) as db:
        for source, columns in (
            ("orders", "order_id line_id product_id ordered_at promised_at ordered_qty"),
            ("carrier", "order_id event_type occurred_at"),
            ("returns", "order_id line_id received_at returned_qty"),
        ):
            fields = columns.split()
            db.execute(f"create temp table stg_{source} ({', '.join(fields)})")
            payloads = db.execute("select payload from records where source = ?", (source,))
            db.executemany(
                f"insert into stg_{source} values ({', '.join('?' for _ in fields)})",
                ([row[field] for field in fields] for (payload,) in payloads
                 for row in (json.loads(payload),)),
            )

        db.create_function("timestamp_diff", 3, lambda end, start, _:
                           int((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds()))
        db.create_function("return_window_end", 1, lambda start:
                           (datetime.fromisoformat(start) + timedelta(days=30))
                           .isoformat().replace("+00:00", "Z"))
        db.execute("create temp view int_order_delivery as "
                   + model_sql("intermediate/int_order_delivery.sql"))
        delivery = model_sql("marts/mart_daily_delivery.sql").replace(", second)", ", 'second')")
        overdue = model_sql("marts/mart_overdue_orders.sql").replace("{{ fulfillment_as_of() }}", "?")
        returns = model_sql("marts/mart_return_cohorts.sql").replace(
            "{{ fulfillment_as_of() }}", "?"
        ).replace("timestamp_add(orders.ordered_at, interval 30 day)",
                  "return_window_end(orders.ordered_at)")
        return (
            db.execute(delivery + " order by delivery_date").fetchall(),
            db.execute(overdue + " order by order_id", (cutoff,)).fetchall(),
            db.execute(returns + " order by cohort_date, product_id", (cutoff,)).fetchall(),
        )


class PipelineReconciliationTests(unittest.TestCase):
    def test_full_incremental_and_replay_match_expected_kpis(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for window in ("full", "history", "incremental"):
                generate(root / window, 42, window)
            full, split = root / "full.db", root / "split.db"
            load(root / "full", full, "full")
            load(root / "history", split, "history")
            load(root / "incremental", split, "delta", 3)

            cutoff = "2026-12-01T09:00:00Z"
            expected = (
                [("2026-11-03", 1, 1, 1, 1.0, 176400.0)],
                [],
                [("2026-11-01", "P654", cutoff, 4, 1, 0.25)],
            )
            self.assertEqual(kpis(full, cutoff), expected)
            self.assertEqual(kpis(split, cutoff), expected)
            load(root / "incremental", split, "delta", 3)
            self.assertEqual(kpis(split, cutoff), expected)
