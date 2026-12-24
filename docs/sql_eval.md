# SQL agent evaluation

Score: 23/25 on 2026-12-24

A pass means the first column of the reference result matches a column the agent returned, in the same order.

| Question | Result | Note | Agent SQL |
|---|---|---|---|
| How many orders were placed in March 2018? | Pass |  | `SELECT COUNT(*) AS order_count FROM olist.order_facts WHERE purchased_at >= '2018-03-01' AND purchased_at < '2018-04-01'` |
| How many orders were placed in November 2017? | Pass |  | `SELECT COUNT(*) FROM olist.order_facts WHERE purchased_at >= '2017-11-01' AND purchased_at < '2017-12-01'` |
| What was delivered revenue in August 2018? | Pass |  | `SELECT delivered_revenue FROM olist.kpi_monthly WHERE month = '2018-08-01' ORDER BY month DESC NULLS LAST LIMIT 1` |
| What was the late rate in August 2018? | Pass |  | `SELECT late_rate FROM olist.kpi_monthly WHERE month = '2018-08-01' ORDER BY month DESC NULLS LAST LIMIT 1` |
| What was the average review score in March 2018? | Pass |  | `SELECT avg_review FROM olist.kpi_monthly WHERE month = '2018-03-01' ORDER BY month DESC NULLS LAST LIMIT 1` |
| Which month in 2018 had the highest late rate? | Pass |  | `SELECT month, late_rate FROM olist.kpi_monthly WHERE EXTRACT(YEAR FROM month) = 2018 ORDER BY late_rate DESC NULLS LAST LIMIT 1` |
| Which month had the most orders? | Pass |  | `SELECT month, orders FROM olist.kpi_monthly ORDER BY orders DESC LIMIT 1` |
| What was total delivered revenue in 2017? | Fail | wrong result | `SELECT delivered_revenue FROM olist.kpi_monthly WHERE month BETWEEN '2017-01-01' AND '2017-12-31' ORDER BY month ASC NULLS LAST LIMIT 1` |
| Which five states have the highest late rate? | Pass |  | `SELECT customer_state, late_rate FROM olist.kpi_state ORDER BY late_rate DESC NULLS LAST LIMIT 5` |
| Which three states have the most delivered orders? | Pass |  | `SELECT customer_state, delivered_orders FROM olist.kpi_state ORDER BY delivered_orders DESC LIMIT 3` |
| What is the late rate in SP? | Pass |  | `SELECT late_rate FROM olist.kpi_state WHERE customer_state = 'SP' ORDER BY customer_state NULLS LAST` |
| What is the average review score in RJ? | Pass |  | `SELECT avg_review FROM olist.kpi_state WHERE customer_state = 'RJ' ORDER BY avg_review DESC NULLS LAST LIMIT 1` |
| Which state has the lowest average review score? | Pass |  | `SELECT customer_state FROM olist.kpi_state ORDER BY avg_review ASC NULLS LAST LIMIT 1` |
| How many states have a late rate above 10 percent? | Pass |  | `SELECT COUNT(DISTINCT customer_state) FROM olist.kpi_state WHERE late_rate > 0.1` |
| How many sellers are in the seller scorecard? | Pass |  | `SELECT COUNT(DISTINCT seller_id) FROM olist.seller_scorecard` |
| How many sellers have at least 100 delivered orders? | Pass |  | `SELECT COUNT(DISTINCT seller_id) FROM olist.seller_scorecard WHERE delivered_orders >= 100` |
| Which seller has the most delivered orders? | Pass |  | `SELECT seller_id, delivered_orders FROM olist.seller_scorecard ORDER BY delivered_orders DESC LIMIT 1` |
| Which five sellers have the highest adjusted late rate? | Pass |  | `SELECT seller_id, adjusted_late_rate FROM olist.seller_scorecard ORDER BY adjusted_late_rate DESC LIMIT 5` |
| How many repeat customers are there? | Fail | wrong result | `SELECT customers FROM olist.retention` |
| What percentage of customers are repeat customers? | Pass |  | `SELECT repeat_pct FROM olist.retention ORDER BY repeat_pct DESC NULLS LAST LIMIT 1` |
| How many orders were canceled? | Pass |  | `SELECT COUNT(*) AS canceled_orders FROM olist.order_facts WHERE order_status = 'canceled'` |
| How many delivered orders were late? | Pass |  | `SELECT COUNT(*) AS late_delivered_orders FROM olist.order_facts WHERE order_status = 'delivered' AND is_late = 1` |
| What is the total freight on delivered orders? | Pass |  | `SELECT SUM(freight) AS total_freight FROM olist.order_facts WHERE order_status = 'delivered'` |
| How many orders have a review score of 1? | Pass |  | `SELECT COUNT(*) FROM olist.order_facts WHERE review_score = 1` |
| What is the average revenue per delivered order? | Pass |  | `SELECT ROUND(AVG(revenue), 2) AS avg_revenue_per_delivered_order FROM olist.order_facts WHERE order_status = 'delivered'` |
