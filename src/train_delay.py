from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import make_column_transformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier
from db import engine

SQL = """
SELECT o.order_id, o.order_purchase_timestamp AS purchased_at,
  MIN(i.seller_id) AS seller_id, o.order_approved_at AS approved_at,
  o.order_delivered_customer_date AS delivered_at,
  c.customer_state, MIN(s.seller_state) AS seller_state,
  COUNT(*) AS items, SUM(i.price) AS price, SUM(i.freight_value) AS freight,
  COALESCE(SUM(p.product_weight_g), 0) AS weight,
  o.order_estimated_delivery_date::date - o.order_approved_at::date AS promised_days,
  EXTRACT(EPOCH FROM o.order_approved_at - o.order_purchase_timestamp)/3600 AS approval_hours,
  (o.order_delivered_customer_date::date > o.order_estimated_delivery_date::date)::int AS is_late
FROM olist.orders o
JOIN olist.customers c USING (customer_id)
JOIN olist.order_items i USING (order_id)
JOIN olist.sellers s USING (seller_id)
JOIN olist.products p USING (product_id)
WHERE o.order_status = 'delivered' AND o.order_approved_at IS NOT NULL
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY o.order_id, c.customer_state
ORDER BY purchased_at
"""
CATS = ["customer_state", "seller_state"]
NUMS = ["items", "price", "freight", "weight", "promised_days", "approval_hours"]

def add_history(df):
    prior = df.is_late[:int(len(df) * 0.70)].mean()
    df["past_orders"] = 0
    df["past_late_rate"] = prior
    for _, group in df.groupby("seller_id"):
        done = group.sort_values("delivered_at")
        late = [0] + done.is_late.cumsum().tolist()
        n = done.delivered_at.searchsorted(group.approved_at)
        df.loc[group.index, "past_orders"] = n
        df.loc[group.index, "past_late_rate"] = [
            (late[k] + 50 * prior) / (k + 50) for k in n]
    return df

def main():
    df = pd.read_sql(SQL, engine)
    a, b = int(len(df) * 0.70), int(len(df) * 0.85)
    train, val, test = df[:a], df[a:b], df[b:]

    models = {"logistic": LogisticRegression(max_iter=1000),
              "xgboost": XGBClassifier(n_estimators=200, max_depth=4,
                                       learning_rate=0.05)}
    best = None
    for name, model in models.items():
        prep = make_column_transformer(
            (OneHotEncoder(handle_unknown="ignore"), CATS),
            (StandardScaler(), NUMS))
        pipe = make_pipeline(prep, model).fit(train[CATS + NUMS], train.is_late)
        prob = pipe.predict_proba(val[CATS + NUMS])[:, 1]
        score = average_precision_score(val.is_late, prob)
        print(name, "validation PR-AUC:", round(score, 3))
        if best is None or score > best[0]:
            cut = max((t / 100 for t in range(2, 60)),
                      key=lambda t: f1_score(val.is_late, prob >= t))
            best = (score, name, pipe, cut)

    _, name, pipe, cut = best
    prob = pipe.predict_proba(test[CATS + NUMS])[:, 1]
    flagged = prob >= cut
    print("\nChosen:", name, "| threshold:", cut)
    print("Test period:", test.purchased_at.min(), "to", test.purchased_at.max())
    print("Late rate (no-skill PR-AUC):", round(test.is_late.mean(), 3))
    print("PR-AUC:", round(average_precision_score(test.is_late, prob), 3))
    print("ROC-AUC:", round(roc_auc_score(test.is_late, prob), 3))
    print("Precision:", round(precision_score(test.is_late, flagged), 3))
    print("Recall:", round(recall_score(test.is_late, flagged), 3))
    print("F1:", round(f1_score(test.is_late, flagged), 3))

    Path("models").mkdir(exist_ok=True)
    joblib.dump({"model": pipe, "cut": cut, "features": CATS + NUMS,
                 "test_start": test.purchased_at.min()}, "models/delay.joblib")

if __name__ == "__main__":
    main()