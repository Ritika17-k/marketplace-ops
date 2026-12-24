import sys
import joblib
import pandas as pd
from db import engine
from train_delay import SQL

def predict(month):
    bundle = joblib.load("models/delay.joblib")
    start = pd.Timestamp(month)
    if start < bundle["test_start"]:
        return f"No prediction: choose a month after {bundle['test_start']:%Y-%m-%d}."
    df = pd.read_sql(SQL, engine)
    end = start + pd.offsets.MonthBegin(1)
    df = df[(df.purchased_at >= start) & (df.purchased_at < end)]
    if df.empty:
        return "No orders in this month."
    df = df.assign(risk=bundle["model"].predict_proba(df[bundle["features"]])[:, 1])
    flagged = df[df.risk >= bundle["cut"]]
    top = df.nlargest(5, "risk")[["order_id", "customer_state", "promised_days", "risk"]]
    lines = [
        f"Precision: {flagged.is_late.mean():.1%} vs month late rate {df.is_late.mean():.1%}",
        "Warning: weak model. Do not act on these flags.",
    ]
    return "\n".join(lines)

if __name__ == "__main__":
    print(predict(sys.argv[1]))