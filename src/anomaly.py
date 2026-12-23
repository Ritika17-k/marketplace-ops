import numpy as np
import pandas as pd

SQL = """
SELECT date_trunc('week', order_estimated_delivery_date)::date AS week,
       COUNT(*) AS n,
       SUM((order_delivered_customer_date::date
            > order_estimated_delivery_date::date)::int) AS late
FROM olist.orders
WHERE order_status = 'delivered' AND order_delivered_customer_date IS NOT NULL
GROUP BY 1 ORDER BY 1
"""
def detect(df, z=2.0, window=8, min_n=100):
    past = df.shift(1).rolling(window)
    base = past["late"].sum() / past["n"].sum()
    spread = (df["late"] / df["n"]).shift(1).rolling(window).std()
    noise = np.sqrt(base * (1 - base) / df["n"])
    score = (df["late"] / df["n"] - base) / np.maximum(spread, noise)
    eligible = (df["n"] >= min_n) & score.notna()
    return (score > z) & eligible, eligible

def backtest(df, z, lift, weeks):
    flags, eligible = detect(df, z)
    targets = [i for i in weeks if eligible.iloc[i] and not flags.iloc[i]]
    caught = 0
    for i in targets:
        test = df.copy()
        total = test["n"].iloc[i]
        late = min(total, test["late"].iloc[i] + round(lift * total))
        test.loc[test.index[i], "late"] = late
        caught += bool(detect(test, z)[0].iloc[i])
    checked = eligible.iloc[weeks].sum()
    return {"z": z, "lift": lift, "tested": len(targets),
            "recall": round(caught / len(targets), 2) if targets else None,
            "alert_rate": round(flags.iloc[weeks].sum() / checked, 2) if checked else None}

def main():
    from db import engine
    df = pd.read_sql(SQL, engine)
    cut = int(len(df) * 0.6)
    for name, weeks in [("TUNE", range(cut)), ("HOLDOUT", range(cut, len(df)))]:
        rows = [backtest(df, z, lift, list(weeks))
                for z in (2, 2.5, 3) for lift in (0.03, 0.05, 0.10)]
        print("\n" + name)
        print(pd.DataFrame(rows).to_string(index=False))
    flags, _ = detect(df)
    print("\nFlagged weeks at z = 2")
    print(df[flags].to_string(index=False))

if __name__ == "__main__":
    main()