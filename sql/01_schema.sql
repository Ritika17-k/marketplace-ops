DROP SCHEMA IF EXISTS olist CASCADE;
CREATE SCHEMA olist;
SET search_path TO olist;

CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY , customer_unique_id TEXT NOT NULL,
    customer_zip_code_prefix TEXT, customer_city TEXT , customer_state CHAR(2));

CREATE TABLE sellers (
    seller_id TEXT PRIMARY KEY, seller_zip_code_prefix TEXT,
    seller_city TEXT, seller_state CHAR(2));

CREATE TABLE category_translation (
    product_category_name TEXT PRIMARY KEY, product_category_name_english TEXT);

CREATE TABLE products (
  product_id TEXT PRIMARY KEY, product_category_name TEXT,
  product_name_lenght INT, product_description_lenght INT, product_photos_qty INT,
  product_weight_g NUMERIC, product_length_cm NUMERIC,
  product_height_cm NUMERIC, product_width_cm NUMERIC);

CREATE TABLE orders (
  order_id TEXT PRIMARY KEY, customer_id TEXT REFERENCES customers,
  order_status TEXT, order_purchase_timestamp TIMESTAMP,
  order_approved_at TIMESTAMP, order_delivered_carrier_date TIMESTAMP,
  order_delivered_customer_date TIMESTAMP, order_estimated_delivery_date TIMESTAMP);

CREATE TABLE order_items (
  order_id TEXT REFERENCES orders, order_item_id INT,
  product_id TEXT REFERENCES products, seller_id TEXT REFERENCES sellers,
  shipping_limit_date TIMESTAMP, price NUMERIC(12,2), freight_value NUMERIC(12,2),
  PRIMARY KEY (order_id, order_item_id));

CREATE TABLE order_payments (
  order_id TEXT REFERENCES orders, payment_sequential INT, payment_type TEXT,
  payment_installments INT, payment_value NUMERIC(12,2),
  PRIMARY KEY (order_id, payment_sequential));

CREATE TABLE order_reviews (
  review_id TEXT, order_id TEXT REFERENCES orders, review_score INT,
  review_comment_title TEXT, review_comment_message TEXT,
  review_creation_date TIMESTAMP, review_answer_timestamp TIMESTAMP,
  PRIMARY KEY (review_id, order_id));