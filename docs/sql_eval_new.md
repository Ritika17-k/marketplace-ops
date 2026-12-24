# SQL agent evaluation

Score: 9/10 on 2026-12-24

A pass means the first column of the reference result matches a column the agent returned, in the same order.

| Question | Result | Note | Agent SQL |
|---|---|---|---|
| What was the average review score in November 2017? | Pass |  | `SELECT avg_review FROM olist.kpi_monthly WHERE month = '2017-11-01' ORDER BY month DESC NULLS LAST LIMIT 1` |
| Which state has the highest average review score? | Pass |  | `SELECT customer_state, avg_review FROM olist.kpi_state ORDER BY avg_review DESC NULLS LAST LIMIT 1` |
| Which state has the lowest late rate? | Pass |  | `SELECT customer_state FROM olist.kpi_state ORDER BY late_rate ASC NULLS LAST LIMIT 1` |
| Which month in 2017 had the most orders? | Pass |  | `SELECT month, orders FROM olist.kpi_monthly WHERE EXTRACT(YEAR FROM month) = 2017 ORDER BY orders DESC LIMIT 1` |
| What is the late rate in BA? | Pass |  | `SELECT late_rate FROM olist.kpi_state WHERE customer_state = 'BA' ORDER BY customer_state NULLS LAST` |
| How many delivered orders were on time? | Pass |  | `SELECT COUNT(*) AS on_time_delivered_orders FROM olist.order_facts WHERE order_status = 'delivered' AND is_late = 0` |
| How many late orders were there in SP? | Pass |  | `SELECT COUNT(*) AS late_orders FROM olist.order_facts WHERE customer_state = 'SP' AND is_late = 1` |
| How many orders were delivered to customers in MG? | Fail | column "order_status" does not exist | `SELECT COUNT(*) AS delivered_orders FROM olist.kpi_state WHERE customer_state = 'MG' AND order_status = 'delivered'` |
| How many sellers have a late rate of zero? | Pass |  | `SELECT COUNT(DISTINCT seller_id) FROM olist.seller_scorecard WHERE late_rate = 0` |
| What was delivered revenue in January 2018? | Pass |  | `SELECT delivered_revenue FROM olist.kpi_monthly WHERE month = '2018-01-01' ORDER BY month DESC NULLS LAST LIMIT 1` |
