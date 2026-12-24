import os
import re
import sys
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from llm import ask

load_dotenv()

SCHEMA = """PostgreSQL views in schema olist:
order_facts(order_id, customer_unique_id, customer_state, order_status,
  purchased_at, revenue, freight, review_score, is_late)
kpi_monthly(month, orders, delivered_revenue, late_rate, avg_review)
kpi_state(customer_state, delivered_orders, late_rate, avg_review)
seller_scorecard(seller_id, delivered_orders, late_rate, adjusted_late_rate, avg_review)
retention(customers, repeat_customers, repeat_pct)
late_rate is a fraction from 0 to 1. is_late is 0, 1 or NULL.
month is a date on the first day of the month."""

RULES = RULES = """Return exactly one PostgreSQL SELECT query and nothing else.
Prefix every view with olist. Use NULLS LAST when sorting descending.
review_score exists only in order_facts. The kpi views use avg_review.
kpi views are already aggregated, so do not average or count their rows for order totals.
To count orders by status or lateness, use order_facts.
Sort ascending for lowest and descending for highest.
When the question asks which one, add LIMIT 1."""

def write_sql(question):
    reply = ask(RULES + "\n" + SCHEMA, question)
    sql = re.sub(r"```(sql)?", "", reply).strip().rstrip(";")
    if ";" in sql or not sql.lower().startswith(("select", "with")):
        raise ValueError("Rejected: " + sql)
    return sql

def run_sql(sql):
    conn = create_engine(os.environ["READER_URL"]).raw_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SET TRANSACTION READ ONLY; SET LOCAL statement_timeout = 10000")
        cursor.execute(sql)
        columns = [c[0] for c in cursor.description]
        return pd.DataFrame(cursor.fetchmany(20), columns=columns)
    finally:
        conn.close()

if __name__ == "__main__":
    sql = write_sql(sys.argv[1])
    print(sql, "\n")
    print(run_sql(sql).to_string(index=False))