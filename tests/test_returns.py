"""Reconcile mature return cohorts against order-line fixtures."""

import sqlite3
import unittest

from test_delivery import model_sql


class ReturnCohortTests(unittest.TestCase):
    def test_maturity_and_partial_returns_preserve_denominator(self):
        with sqlite3.connect(":memory:") as db:
            db.executescript("""
                create table stg_orders(
                    order_id text, line_id text, product_id text,
                    ordered_at text, ordered_qty integer
                );
                insert into stg_orders values
                    ('a', '1', 'p', '2026-11-01', 5),
                    ('a', '2', 'p', '2026-11-01', 3),
                    ('b', '1', 'q', '2026-11-02', 7);
                create table stg_returns(
                    order_id text, line_id text, received_at text, returned_qty integer
                );
                insert into stg_returns values
                    ('a', '1', '2026-11-02', 1),
                    ('a', '1', '2026-12-01', 2),
                    ('a', '1', '2026-12-02', 1),
                    ('a', '2', '2026-10-31', 1),
                    ('a', '3', '2026-11-08', 1),
                    ('b', '1', '2026-11-08', 4);
            """)
            query = model_sql("marts/mart_return_cohorts.sql").replace(
                "{{ fulfillment_as_of() }}", "?"
            ).replace("timestamp_add(orders.ordered_at, interval 30 day)",
                      "date(orders.ordered_at, '+30 days')")
            for cutoff, expected in [
                ("2026-11-30", []),
                ("2026-12-01", [("2026-11-01", "p", "2026-12-01", 8, 3, 0.375)]),
            ]:
                with self.subTest(cutoff=cutoff):
                    self.assertEqual(db.execute(query, (cutoff,)).fetchall(), expected)
