import sys
import pandas as pd
from sqlalchemy import text
from db import engine

PERIOD = "CASE WHEN {col} >= CAST(:m AS date) THEN 'current' ELSE 'previous 3 months' END AS period"
WINDOW = """{col} >= CAST(:m AS date) - INTERVAL '3 months'
AND {col} < CAST(:m AS date) + INTERVAL '1 month'"""

def queries():
    a = "purchased_at"
    b = "order_purchase_timestamp"
    return {
        "Overall": f"""
            SELECT {PERIOD.format(col=a)}, COUNT(is_late) AS orders,
                   ROUND(100 * AVG(is_late), 1) AS late_pct
            FROM olist.order_facts
            WHERE {WINDOW.format(col=a)}
            GROUP BY 1""",
        "Delivery stages (average days)": f"""
            SELECT {PERIOD.format(col=b)},
                   ROUND(AVG(order_estimated_delivery_date::date - {b}::date), 1) AS promised,
                   ROUND(AVG(EXTRACT(EPOCH FROM order_delivered_carrier_date - order_approved_at) / 86400), 1) AS seller_handling,
                   ROUND(AVG(EXTRACT(EPOCH FROM order_delivered_customer_date - order_delivered_carrier_date) / 86400), 1) AS carrier_transit
            FROM olist.orders
            WHERE order_status = 'delivered' AND {WINDOW.format(col=b)}
            GROUP BY 1""",
        "States with most late orders this month": """
            SELECT customer_state, COUNT(is_late) AS orders, SUM(is_late) AS late
            FROM olist.order_facts
            WHERE purchased_at >= CAST(:m AS date)
              AND purchased_at < CAST(:m AS date) + INTERVAL '1 month'
            GROUP BY 1 ORDER BY late DESC NULLS LAST LIMIT 5""",
    }

def investigate(month):
    parts = []
    with engine.connect() as conn:
        for title, query in queries().items():
            table = pd.read_sql(text(query), conn, params={"m": month})
            parts.append(title + ":\n" + table.to_string(index=False))
    return "\n\n".join(parts)

if __name__ == "__main__":
    print(investigate(sys.argv[1]))