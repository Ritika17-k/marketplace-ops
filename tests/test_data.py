import sys
import pytest
from sqlalchemy import text

sys.path.insert(0, "src")   # lets the test import db.py
from db import engine

CHECKS = {
    "negative_price":
        "SELECT COUNT(*) FROM olist.order_items WHERE price < 0",
    "bad_review_score":
        "SELECT COUNT(*) FROM olist.order_reviews WHERE review_score NOT BETWEEN 1 AND 5",
    "duplicated_orders":
        "SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM olist.order_facts",
    "delivered_before_purchase":
        """SELECT COUNT(*) FROM olist.orders
           WHERE order_delivered_customer_date < order_purchase_timestamp""",
}

@pytest.mark.parametrize("name", CHECKS)
def test_data(name):
    with engine.connect() as conn:
        bad_rows = conn.execute(text(CHECKS[name])).scalar()
    assert bad_rows == 0, f"{name}: {bad_rows} bad rows"