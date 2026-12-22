import os
import sys
import pytest
from sqlalchemy import text

sys.path.insert(0, "src")

pytestmark = pytest.mark.skipif(os.getenv("CI") != "true",
                                reason="needs the GitHub test data")

def test_order_facts():
    from db import engine
    query = "SELECT order_id, revenue, review_score, is_late FROM olist.order_facts"
    with engine.connect() as conn:
        rows = {r.order_id: r for r in conn.execute(text(query))}
    assert rows["t1"].is_late == 0       # same day counts as on time
    assert rows["t2"].is_late == 1
    assert rows["t1"].revenue == 30      # not doubled by two reviews
    assert rows["t1"].review_score == 3