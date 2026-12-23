# Marketplace Operations Intelligence

Investigating delivery performance in the Olist Brazilian e-commerce dataset
with PostgreSQL, SQL and Python.

## Key finding
From June to August 2018, average delivery time fell from 9.2 to 7.7 days,
yet the late rate rose from 1.2% to 6.2%. The promised delivery window
shrank from 28.4 to 15.8 days, a likely contributing factor.

See the [decision memo](docs/decision_memo.md) and its
[queries](sql/04_memo_queries.sql).

## Built so far
- PostgreSQL schema and data loader (8 tables)
- Views for order-level, monthly and state KPIs
- First decision memo

## Planned
Data tests, anomaly detection, delay prediction, AI agents and dashboards.

## Run it
1. Create a PostgreSQL database named `marketplace`.
2. Put the dataset CSVs in `data/raw/`.
3. Add `DATABASE_URL` to a `.env` file.
4. Run:

       pip install -r requirements.txt
       python src/db.py sql/01_schema.sql
       python src/load.py
       python src/db.py sql/02_views.sql

## Data
Brazilian E-Commerce Public Dataset by Olist (Kaggle), CC BY-NC-SA 4.0.
The data is not included in this repository.


## Dashboard
![Executive Overview](docs/images/overview.png)
![Seller Intelligence](docs/images/sellers.png)
