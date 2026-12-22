import pandas as pd
from db import engine

FILES = { 
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
    "products": "olist_products_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
}
ZIPS = {"customer_zip_code_prefix": str, "seller_zip_code_prefix": str}

with engine.begin() as conn: 
    for table, file in FILES.items():
        df = pd.read_csv(f"data/raw/{file}", dtype=ZIPS, encoding="utf-8-sig")
        df.to_sql(table, conn, schema="olist", if_exists="append",
                  index=False, chunksize=5000, method="multi")
        print(f"{table}: {len(df):,} rows")