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
ORDER BY purchased_at, order_id
"""
CATS = ["customer_state", "seller_state"]
NUMS = ["items", "price", "freight", "weight", "promised_days", "approval_hours"]
FEATURES = CATS + NUMS

def build(model):
    prep = make_column_transformer(
        (OneHotEncoder(handle_unknown="ignore"), CATS),
        (StandardScaler(), NUMS))
    return make_pipeline(prep, model)

def pick_threshold(actual, prob):
    return max((t / 100 for t in range(2, 60)),
               key=lambda t: f1_score(actual, prob >= t))

def main():
    df = pd.read_sql(SQL, engine)
    a, b = int(len(df) * 0.70), int(len(df) * 0.85)
    train, val, test = df[:a], df[a:b], df[b:]

    models = {"logistic": LogisticRegression(max_iter=1000),
              "xgboost": XGBClassifier(n_estimators=200, max_depth=4,
                                       learning_rate=0.05, random_state=42)}
    results = {}
    for name, model in models.items():
        pipe = build(model).fit(train[FEATURES], train.is_late)
        prob = pipe.predict_proba(val[FEATURES])[:, 1]
        results[name] = (average_precision_score(val.is_late, prob), pipe, prob)
        print(name, "validation PR-AUC:", round(results[name][0], 3))

    name = max(results, key=lambda n: results[n][0])
    _, pipe, val_prob = results[name]
    cut = pick_threshold(val.is_late, val_prob)

    prob = pipe.predict_proba(test[FEATURES])[:, 1]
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
    joblib.dump({"model": pipe, "cut": cut, "features": FEATURES,
                 "test_start": test.purchased_at.min()}, "models/delay.joblib")

if __name__ == "__main__":
    main()