# Marketplace Operations Intelligence

I used the Olist Brazilian e-commerce data to find out why deliveries were late.
I used PostgreSQL, Python, Power BI, machine learning and a local AI model.

## What I found
From June to August 2018, the late rate went up from 1.2% to 6.2%, even though
delivery became faster. In SP, it went from 3.7% in July to 9.0% in August.
At the same time, the promised delivery time in SP fell from 15.7 to 11.4 days.
I think the shorter promise is one likely reason, but I have not proved it.

More details are in my [decision memo](docs/decision_memo.md).

## Dashboard
![Executive Overview](docs/images/overview.png)
![Seller Intelligence](docs/images/seller.png)
![Regional Analysis](docs/images/regional.png)
![App](docs/images/app.png)
![App](docs/images/app-1.png)
![App](docs/images/app-2.png)
## What I built
- A PostgreSQL database, data loader, KPI views and data tests
- A three-page Power BI dashboard
- A [delay prediction model](docs/model_results.md). It is only slightly better than guessing
- A [late-rate anomaly detector](docs/anomaly_results.md) to find unusual weeks
- AI agents for SQL, investigation, prediction and reports
- An orchestrator that sends each question to the right agent
- A Streamlit app where I approve or reject each report

## How I tested the AI
- Routing: 10 out of 10 sample questions went to the right agent.
- SQL: on 10 new questions, the score went from 5/10 to 9/10 after I improved the prompt.
- On the first 25 questions, it went from 20 to 23. Two questions that passed before now fail.
- Reports: the model copied my instructions into one report, so Python now decides
  the finding and action. The model only describes the evidence.

These are small tests, so they do not prove the agents are always right.

## Not done yet
Document search (RAG), seller investigation and what-if analysis.

## How to run
1. Create a PostgreSQL database called `marketplace`.
2. Put the Olist CSV files in `data/raw/`.
3. Create a read-only database user.
4. Add `DATABASE_URL` and `READER_URL` to a `.env` file.
5. Install Ollama and download `qwen3:8b`.
6. Run:

       pip install -r requirements.txt
       python src/db.py sql/01_schema.sql
       python src/load.py
       python src/db.py sql/02_views.sql
       python src/db.py sql/05_seller_retention.sql
       python src/train_delay.py
       streamlit run app.py

## Data
Brazilian E-Commerce Public Dataset by Olist (Kaggle), CC BY-NC-SA 4.0.
The raw CSV files are not included. The Power BI file has a copy of the data.