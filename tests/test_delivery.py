"""Validate delivery model logic offline using deterministic staging rows."""

import re
import sqlite3
import unittest
from pathlib import Path


MODELS = Path(__file__).resolve().parents[1] / "dbt" / "models"


def model_sql(path):
    return re.sub(r"{{ ref\('([a-z_]+)'\) }}", r"\1", (MODELS / path).read_text())


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.executescript("""
            create table stg_orders(order_id text, ordered_at text, promised_at text);
            insert into stg_orders values
                ('a', '2026-11-01', '2026-11-04'),
                ('a', '2026-11-01', '2026-11-05'),
                ('b', '2026-11-01', '2026-11-02'),
                ('c', '2026-11-02', null),
                ('d', '2026-11-01', '2026-11-02');
            create table stg_carrier(order_id text, event_type text, occurred_at text);
            insert into stg_carrier values
                ('a', 'shipment_delivered', '2026-11-02'),
                ('a', 'order_delivered', '2026-10-31'),
                ('a', 'order_delivered', '2026-11-04'),
                ('a', 'order_delivered', '2026-11-05'),
                ('b', 'order_delivered', '2026-11-04'),
                ('c', 'order_delivered', '2026-11-04'),
                ('d', 'shipment_delivered', '2026-11-02');
        """)
        fact = model_sql("intermediate/int_order_delivery.sql")
        self.db.execute("create view int_order_delivery as " + fact)

    def test_full_order_completion_and_promise_eligibility(self):
        rows = self.db.execute("""
            select order_id, delivered_at, is_on_time
            from int_order_delivery order by order_id
        """).fetchall()
        self.assertEqual(rows, [
            ("a", "2026-11-04", 1),
            ("b", "2026-11-04", 0),
            ("c", "2026-11-04", None),
            ("d", None, None),
        ])

    def test_daily_metrics_exclude_unknown_promises_from_rate(self):
        from datetime import datetime

        self.db.create_function(
            "timestamp_diff", 3,
            lambda end, start, unit: int(
                (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds()
            ),
        )
        self.db.execute("update stg_carrier set occurred_at = '2026-11-03' where order_id = 'c'")
        mart = model_sql("marts/mart_daily_delivery.sql").replace(
            ", second)", ", 'second')"
        )
        self.assertEqual(self.db.execute(mart + " order by delivery_date").fetchall(), [
            ("2026-11-03", 1, 0, 0, None, 86400.0),
            ("2026-11-04", 2, 2, 1, 0.5, 259200.0),
        ])

    def test_overdue_orders_respect_cutoff_boundaries(self):
        model = model_sql("marts/mart_overdue_orders.sql")
        for cutoff, expected in [
            ("2026-11-02", []),
            ("2026-11-03", ["b", "d"]),
            ("2026-11-04", ["d"]),
        ]:
            with self.subTest(cutoff=cutoff):
                query = model.replace("{{ fulfillment_as_of() }}", "?")
                rows = self.db.execute(query + " order by order_id", (cutoff,)).fetchall()
                self.assertEqual([row[0] for row in rows], expected)
