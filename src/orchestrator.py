import json
import re
import sys
from datetime import datetime
from pathlib import Path

from llm import ask

LOG = Path("logs/runs.jsonl")
ROUTES = ("data", "investigate", "predict", "scan")
MIN_ORDERS = 100

ROUTER_RULES = """Classify the manager's question. Reply with one word only.
data: asks for a number, list, ranking or comparison.
investigate: asks why something happened, or for a report or explanation.
predict: asks which orders are likely or at risk to be late.
scan: asks to find unusual weeks, spikes or anomalies."""

KEYWORDS = {
    "predict": r"predict|risk|likely to|will .* late",
    "scan": r"anomal|unusual|spike|alert",
    "investigate": r"\bwhy\b|investigat|explain|root cause|report|deteriorat|worse",
}

MONTHS = ["jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec"]
MONTH_WORD = (r"(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|"
              r"aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)")


def find_months(question):
    q = question.lower()
    found = [(m.start(), int(m[1]), int(m[2]))
             for m in re.finditer(r"\b(20\d\d)-(0[1-9]|1[0-2])\b", q)]
    found += [(m.start(), int(m[2]), MONTHS.index(m[1][:3]) + 1)
              for m in re.finditer(rf"\b{MONTH_WORD}\s+(20\d\d)\b", q)]
    return [f"{year}-{month:02d}-01" for _, year, month in sorted(found)]


def names_a_month(question):
    q = question.lower()
    words = MONTH_WORD.replace("|may|", "|")
    return bool(re.search(rf"\b{words}\b|\b(?:in|for) may\b|\b(?:this|last) month\b", q))


def route(question, model=ask):
    try:
        reply = model(ROUTER_RULES, question).strip().lower().strip(".'\"` ")
        if reply in ROUTES:
            return reply, "model"
    except OSError:
        pass
    for name, pattern in KEYWORDS.items():
        if re.search(pattern, question.lower()):
            return name, "keywords"
    return "data", "keywords"


def flagged_weeks():
    import pandas as pd
    from anomaly import SQL, detect
    from db import engine
    df = pd.read_sql(SQL, engine)
    flags, _ = detect(df)
    return df[flags]


def purchase_month(week):
    from sqlalchemy import text
    from db import engine
    query = text("""
        SELECT date_trunc('month', order_purchase_timestamp)::date
        FROM olist.orders
        WHERE order_status = 'delivered'
          AND date_trunc('week', order_estimated_delivery_date)::date = :week
          AND order_delivered_customer_date::date > order_estimated_delivery_date::date
        GROUP BY 1 ORDER BY COUNT(*) DESC, 1 DESC LIMIT 1""")
    with engine.connect() as conn:
        return str(conn.execute(query, {"week": week}).scalar())


def delivered_orders(month):
    from sqlalchemy import text
    from db import engine
    query = text("""
        SELECT COUNT(is_late) FROM olist.order_facts
        WHERE purchased_at >= CAST(:m AS date)
          AND purchased_at < CAST(:m AS date) + INTERVAL '1 month'""")
    with engine.connect() as conn:
        return conn.execute(query, {"m": month}).scalar()


def run_data(question, trace):
    from sql_agent import run_sql, write_sql
    prompt = question
    for attempt in (1, 2):
        sql = None
        try:
            sql = write_sql(prompt)
            table = run_sql(sql)
        except OSError:
            return "The local model is not reachable. Start Ollama and try again."
        except Exception as error:
            message = str(error).splitlines()[0]
            trace["steps"].append({"attempt": attempt, "sql": sql, "error": message})
            prompt = f"{question}\nYour last query failed: {message}\nFix it."
            continue
        trace["steps"].append({"attempt": attempt, "sql": sql, "rows": len(table)})
        result = "No rows." if table.empty else table.to_string(index=False)
        return f"{result}\n\nQuery used (first 20 rows shown):\n{sql}"
    return "I could not write a working query. Please rephrase the question."


def run_scan(trace):
    weeks = flagged_weeks()
    trace["steps"].append({"agent": "anomaly", "flagged": len(weeks)})
    if weeks.empty:
        return "No unusual weeks found."
    return ("Weeks flagged by promised delivery date (a screening aid, not proof):\n"
            + weeks.tail(5).to_string(index=False))

def run_investigation(month, note, trace, approve):
    from investigation_agent import investigate, queries
    from reporting_agent import save_report, write_report
    count = delivered_orders(month)
    if count < MIN_ORDERS:
        return (f"Only {count} delivered orders for {month[:7]}. "
                f"I need at least {MIN_ORDERS} to investigate.")
    evidence = investigate(month)
    trace["month"] = month
    trace["evidence"] = note + evidence
    trace["steps"].append({"agent": "investigation", "queries": queries()})
    print(f"{note}{evidence}\n")
    try:
        report = write_report(evidence)
    except OSError:
        return "Evidence is shown above. No report: the local model is not reachable."
    trace["report"] = report
    print(f"----------\n\n{report}\n")
    if approve is None:
        return "Report is waiting for approval."
    trace["approved"] = approve("Approve this report? (y/n) ").strip().lower() == "y"
    if not trace["approved"]:
        return "Report not saved."
    path = save_report(month, report, note + evidence)
    trace["saved"] = str(path)
    return f"Saved {path}"


def log(trace):
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as file:
        file.write(json.dumps(trace, default=str) + "\n")


def handle(question, approve=input, trace=None):
    name, how = route(question)
    months = find_months(question)
    trace = {} if trace is None else trace
    trace.update({"time": datetime.now().isoformat(timespec="seconds"),
                  "question": question, "route": name, "routed_by": how,
                  "months": months, "steps": []})
    print(f"[{name} agent, chosen by {how}]")
    try:
        if name == "data":
            answer = run_data(question, trace)
        elif name == "scan":
            answer = run_scan(trace)
        elif len(months) > 1:
            answer = "Please ask about one month at a time."
        elif not months and (name == "predict" or names_a_month(question)):
            answer = "Which month and year? For example: August 2018."
        elif name == "predict":
            from prediction_agent import predict
            trace["steps"].append({"agent": "prediction"})
            answer = predict(months[0])
        elif months:
            answer = run_investigation(months[0], "", trace, approve)
        else:
            weeks = flagged_weeks()
            if weeks.empty:
                answer = "No unusual weeks found. Name a month to investigate."
            else:
                week = weeks.week.iloc[-1]
                month = purchase_month(week)
                note = (f"Starting point: the latest flagged promise week is {week}. "
                        f"Most of its late orders were bought in {month[:7]}.\n\n")
                trace["steps"].append({"agent": "anomaly", "week": week, "month": month})
                answer = run_investigation(month, note, trace, approve)
    except Exception as error:
        trace["error"] = f"{type(error).__name__}: {error}"
        answer = "Something failed: " + str(error).splitlines()[0]
    trace["answer"] = answer
    log(trace)
    return answer
if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(handle(" ".join(sys.argv[1:])))
    else:
        while question := input("\nQuestion (Enter to quit): ").strip():
            print(handle(question))