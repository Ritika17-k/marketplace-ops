CREATE OR REPLACE VIEW olist.order_facts AS
WITH items AS (
  SELECT order_id, SUM(price) AS revenue, SUM(freight_value) AS freight
  FROM olist.order_items GROUP BY order_id),
reviews AS (
  SELECT order_id, AVG(review_score) AS review_score
  FROM olist.order_reviews GROUP BY order_id)
SELECT o.order_id, c.customer_unique_id, c.customer_state, o.order_status,
       o.order_purchase_timestamp AS purchased_at,
       i.revenue, i.freight, r.review_score,
       CASE WHEN o.order_status = 'delivered'
             AND o.order_delivered_customer_date IS NOT NULL
            THEN (o.order_delivered_customer_date::date
                  > o.order_estimated_delivery_date::date)::int
       END AS is_late
FROM olist.orders o
JOIN olist.customers c USING (customer_id)
LEFT JOIN items i USING (order_id)
LEFT JOIN reviews r USING (order_id);

CREATE OR REPLACE VIEW olist.kpi_monthly AS
SELECT date_trunc('month', purchased_at)::date AS month,
       COUNT(*) AS orders,
       SUM(revenue) FILTER (WHERE order_status = 'delivered') AS delivered_revenue,
       AVG(is_late) AS late_rate,
       AVG(review_score) AS avg_review
FROM olist.order_facts GROUP BY 1;

CREATE OR REPLACE VIEW olist.kpi_state AS
SELECT customer_state, COUNT(is_late) AS delivered_orders,
       AVG(is_late) AS late_rate, AVG(review_score) AS avg_review
FROM olist.order_facts GROUP BY 1;