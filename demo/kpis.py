"""Run the fixture mart SQL against canonical SQLite rows."""

import json
import re
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path


MODELS = Path(__file__).resolve().parents[1] / "dbt" / "models"


def model_sql(path):
    return re.sub(r"{{ ref\('([a-z_]+)'\) }}", r"\1", (MODELS / path).read_text())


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
