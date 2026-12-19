-- ============================================================
-- 06 · Reusable views
-- Views keep business logic in one place so reports stay consistent.
-- ============================================================

DROP VIEW IF EXISTS vw_order_facts;
CREATE VIEW vw_order_facts AS
SELECT o.order_id,
       o.order_status,
       o.purchase_ts,
       strftime('%Y-%m', o.purchase_ts)                                   AS purchase_month,
       c.customer_unique_id,
       c.state,
       ROUND(SUM(oi.price), 2)                                            AS item_value,
       ROUND(SUM(oi.freight_value), 2)                                    AS freight,
       ROUND(SUM(oi.price + oi.freight_value), 2)                         AS order_total,
       COUNT(*)                                                          AS items,
       ROUND((julianday(o.delivered_customer_ts) - julianday(o.purchase_ts)), 1) AS delivery_days,
       CASE WHEN o.delivered_customer_ts > o.estimated_delivery_ts THEN 1 ELSE 0 END AS late_flag
FROM orders o
JOIN customers c     ON c.customer_id = o.customer_id
JOIN order_items oi  ON oi.order_id = o.order_id
GROUP BY o.order_id;

DROP VIEW IF EXISTS vw_monthly_sales;
CREATE VIEW vw_monthly_sales AS
SELECT purchase_month,
       COUNT(*)      AS orders,
       ROUND(SUM(item_value), 2) AS item_revenue,
       ROUND(AVG(order_total), 2) AS avg_order_value
FROM vw_order_facts
WHERE order_status NOT IN ('canceled', 'unavailable')
GROUP BY purchase_month;

-- Example: the view is immediately usable
SELECT * FROM vw_monthly_sales ORDER BY purchase_month LIMIT 6;

-- Example: late orders share
SELECT late_flag, COUNT(*) AS orders, ROUND(AVG(delivery_days), 1) AS avg_days
FROM vw_order_facts
WHERE delivery_days IS NOT NULL
GROUP BY late_flag;
