# Marketplace Operations Intelligence

Investigating delivery performance in the Olist Brazilian e-commerce dataset
using PostgreSQL, Python, Power BI, machine learning and a local AI model.

## Key finding
From June to August 2018, the late rate rose from 1.2% to 6.2% while average
delivery got faster. In SP, the late rate jumped from 3.7% in July to 9.0% in
August as the promised delivery window fell from 15.7 to 11.4 days. Shorter
promises are a likely contributing factor, not a proven cause.

See the [decision memo](docs/decision_memo.md).

## Dashboard
![Executive Overview](docs/images/overview.png)
![Seller Intelligence](docs/images/seller.png)
![Regional Analysis](docs/images/regional.png)

## What is built
- PostgreSQL schema, data loader, KPI views and data tests
- Three-page Power BI dashboard
- [Delay prediction model](docs/model_results.md), only slightly better than no skill
- [Late-rate anomaly detector](docs/anomaly_results.md), a screening aid
- SQL Analyst and Investigation agents using a local model (Ollama)
- Routing check: `qwen3:8b` sent 10 of 10 sample questions to the right agent (a small test set)
- [SQL agent evaluation](docs/sql_eval.md): prompt rules raised 10 new questions from 5/10 to 9/10 (small test set, first attempt only)

## In progress
Reporting, Prediction and Orchestrator agents, document search and a web app.

## Run it
1. Create a PostgreSQL database named `marketplace`.
2. Put the dataset CSVs in `data/raw/`.
3. Add `DATABASE_URL` to a `.env` file.
4. Run:

       pip install -r requirements.txt
       python src/db.py sql/01_schema.sql
       python src/load.py
       python src/db.py sql/02_views.sql
       python src/db.py sql/05_seller_retention.sql

The SQL Analyst agent also needs Ollama with `qwen3:8b`, a read-only database
user and `READER_URL` in `.env`.

## Data
Brazilian E-Commerce Public Dataset by Olist (Kaggle), CC BY-NC-SA 4.0.
Raw CSVs are not included. The Power BI file contains an imported copy.