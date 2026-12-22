SELECT month, late_rate FROM olist.kpi_monthly ORDER BY month;

SELECT date_trunc('month', order_purchase_timestamp)::date AS month,
  ROUND(AVG(order_estimated_delivery_date::date
            - order_purchase_timestamp::date), 1) AS promised_days,
  ROUND(AVG(order_delivered_customer_date::date
            - order_purchase_timestamp::date), 1) AS actual_days,
  ROUND(100.0 * AVG((order_delivered_customer_date::date
            - order_purchase_timestamp::date > 15)::int), 1) AS over_15_days_pct
FROM olist.orders
WHERE order_status = 'delivered'
  AND order_delivered_customer_date IS NOT NULL
  AND order_purchase_timestamp >= '2018-01-01'
GROUP BY 1
ORDER BY 1;