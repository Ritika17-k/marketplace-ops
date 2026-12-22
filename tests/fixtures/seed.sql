INSERT INTO olist.customers VALUES
 ('c1','u1','400001','mumbai','SP'), ('c2','u2','400002','mumbai','SP');
INSERT INTO olist.sellers VALUES ('s1','400001','mumbai','SP');
INSERT INTO olist.products (product_id) VALUES ('p1');
INSERT INTO olist.orders VALUES
 ('t1','c1','delivered','2018-01-01',NULL,NULL,'2018-01-10 15:00','2018-01-10'),
 ('t2','c2','delivered','2018-01-01',NULL,NULL,'2018-01-11 09:00','2018-01-10');
INSERT INTO olist.order_items VALUES
 ('t1',1,'p1','s1',NULL,10,1), ('t1',2,'p1','s1',NULL,20,1);
INSERT INTO olist.order_reviews (review_id, order_id, review_score) VALUES
 ('r1','t1',4), ('r2','t1',2);