CREATE OR REPLACE VIEW olist.seller_scorecard AS
WITH seller_orders AS (
  SELECT DISTINCT i.seller_id, f.order_id, f.is_late, f.review_score
  FROM olist.order_items i
  JOIN olist.order_facts f USING (order_id)
  WHERE f.is_late IS NOT NULL),
overall AS (SELECT AVG(is_late) AS rate FROM olist.order_facts)
SELECT seller_id,
       COUNT(*) AS delivered_orders,
       ROUND(AVG(is_late), 4) AS late_rate,
       ROUND((SUM(is_late) + 50 * o.rate) / (COUNT(*) + 50), 4) AS adjusted_late_rate,
       ROUND(AVG(review_score), 2) AS avg_review
FROM seller_orders CROSS JOIN overall o
GROUP BY seller_id, o.rate;

CREATE OR REPLACE VIEW olist.retention AS
WITH per_customer AS (
  SELECT customer_unique_id, COUNT(*) AS orders
  FROM olist.order_facts
  WHERE order_status = 'delivered'
  GROUP BY 1)
SELECT COUNT(*) AS customers,
       COUNT(*) FILTER (WHERE orders > 1) AS repeat_customers,
       ROUND(100.0 * COUNT(*) FILTER (WHERE orders > 1) / COUNT(*), 1) AS repeat_pct
FROM per_customer;