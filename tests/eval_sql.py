import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, "src")
from sql_agent import run_sql, write_sql

M = "FROM olist.kpi_monthly WHERE month"
S = "FROM olist.kpi_state"
C = "FROM olist.seller_scorecard"
F = "FROM olist.order_facts"

CASES = [
    ("How many orders were placed in March 2018?", f"SELECT orders {M} = '2018-03-01'"),
    ("How many orders were placed in November 2017?", f"SELECT orders {M} = '2017-11-01'"),
    ("What was delivered revenue in August 2018?", f"SELECT delivered_revenue {M} = '2018-08-01'"),
    ("What was the late rate in August 2018?", f"SELECT late_rate {M} = '2018-08-01'"),
    ("What was the average review score in March 2018?", f"SELECT avg_review {M} = '2018-03-01'"),
    ("Which month in 2018 had the highest late rate?",
     f"SELECT month {M} >= '2018-01-01' AND month < '2019-01-01' ORDER BY late_rate DESC NULLS LAST LIMIT 1"),
    ("Which month had the most orders?",
     "SELECT month FROM olist.kpi_monthly ORDER BY orders DESC LIMIT 1"),
    ("What was total delivered revenue in 2017?",
     f"SELECT SUM(delivered_revenue) {M} >= '2017-01-01' AND month < '2018-01-01'"),
    ("Which five states have the highest late rate?",
     f"SELECT customer_state {S} ORDER BY late_rate DESC NULLS LAST LIMIT 5"),
    ("Which three states have the most delivered orders?",
     f"SELECT customer_state {S} ORDER BY delivered_orders DESC LIMIT 3"),
    ("What is the late rate in SP?", f"SELECT late_rate {S} WHERE customer_state = 'SP'"),
    ("What is the average review score in RJ?", f"SELECT avg_review {S} WHERE customer_state = 'RJ'"),
    ("Which state has the lowest average review score?",
     f"SELECT customer_state {S} ORDER BY avg_review LIMIT 1"),
    ("How many states have a late rate above 10 percent?",
     f"SELECT COUNT(*) {S} WHERE late_rate > 0.10"),
    ("How many sellers are in the seller scorecard?", f"SELECT COUNT(*) {C}"),
    ("How many sellers have at least 100 delivered orders?",
     f"SELECT COUNT(*) {C} WHERE delivered_orders >= 100"),
    ("Which seller has the most delivered orders?",
     f"SELECT seller_id {C} ORDER BY delivered_orders DESC LIMIT 1"),
    ("Which five sellers have the highest adjusted late rate?",
     f"SELECT seller_id {C} ORDER BY adjusted_late_rate DESC NULLS LAST LIMIT 5"),
    ("How many repeat customers are there?", "SELECT repeat_customers FROM olist.retention"),
    ("What percentage of customers are repeat customers?", "SELECT repeat_pct FROM olist.retention"),
    ("How many orders were canceled?", f"SELECT COUNT(*) {F} WHERE order_status = 'canceled'"),
    ("How many delivered orders were late?", f"SELECT COUNT(*) {F} WHERE is_late = 1"),
    ("What is the total freight on delivered orders?",
     f"SELECT SUM(freight) {F} WHERE order_status = 'delivered'"),
    ("How many orders have a review score of 1?", f"SELECT COUNT(*) {F} WHERE review_score = 1"),
    ("What is the average revenue per delivered order?",
     f"SELECT AVG(revenue) {F} WHERE order_status = 'delivered'"),
]


def same_value(expected, actual):
    try:
        e, a = float(expected), float(actual)
    except (TypeError, ValueError):
        return str(expected)[:10] == str(actual)[:10]
    targets = [e, e * 100] if 0 < e < 1 else [e]
    return any(abs(a - t) <= 0.005 * abs(t) for t in targets)


def matches(expected, actual):
    if len(expected) != len(actual):
        return False
    wanted = list(expected.iloc[:, 0])
    return any(all(same_value(e, a) for e, a in zip(wanted, actual[column]))
               for column in actual.columns)


def main(cases=CASES, path="docs/sql_eval.md"):
    rows, passed = [], 0
    for question, reference in cases:
        expected = run_sql(reference)
        sql = ""
        try:
            sql = write_sql(question)
            ok = matches(expected, run_sql(sql))
            note = "" if ok else "wrong result"
        except OSError:
            sys.exit("Ollama is not reachable. No score saved.")
        except Exception as error:
            ok, note = False, str(error).splitlines()[0]
        passed += ok
        print("PASS" if ok else "FAIL", question)
        clean = " ".join(sql.split()).replace("|", "\\|")
        rows.append(f"| {question} | {'Pass' if ok else 'Fail'} | {note.replace('|', ' ')} | `{clean}` |")

    score = f"{passed}/{len(cases)}"
    Path(path).write_text(
        f"# SQL agent evaluation\n\nScore: {score} on {datetime.now():%Y-%m-%d}\n\n"
        "A pass means the first column of the reference result matches a column the agent returned, "
        "in the same order.\n\n"
        "| Question | Result | Note | Agent SQL |\n|---|---|---|---|\n" + "\n".join(rows) + "\n",
        encoding="utf-8")
    print("\nScore:", score)


if __name__ == "__main__":
    main()