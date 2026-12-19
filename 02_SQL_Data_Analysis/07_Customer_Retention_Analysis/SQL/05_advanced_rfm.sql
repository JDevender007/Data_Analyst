-- ============================================================
-- 05 · Advanced: RFM segments and the first-order value effect
-- ============================================================

-- 5.1 RFM segments
WITH ref AS (SELECT MAX(purchase_ts) AS max_ts FROM orders),
per_customer AS (
    SELECT c.customer_unique_id,
           julianday((SELECT max_ts FROM ref)) - julianday(MAX(o.purchase_ts)) AS recency,
           COUNT(DISTINCT o.order_id) AS frequency,
           SUM(p.payment_value)      AS monetary
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN payments p  ON p.order_id = o.order_id
    GROUP BY c.customer_unique_id
),
scored AS (
    SELECT *, NTILE(5) OVER (ORDER BY recency DESC) AS r,
              NTILE(5) OVER (ORDER BY frequency)     AS f,
              NTILE(5) OVER (ORDER BY monetary)      AS m
    FROM per_customer
)
SELECT r || f || m AS rfm_code, COUNT(*) AS customers,
       ROUND(AVG(monetary), 2) AS avg_value
FROM scored
GROUP BY rfm_code
ORDER BY customers DESC
LIMIT 15;

-- 5.2 Does a bigger first order predict a return?
WITH first_order AS (
    SELECT c.customer_unique_id, o.order_id,
           SUM(oi.price + oi.freight_value) AS first_value,
           ROW_NUMBER() OVER (PARTITION BY c.customer_unique_id ORDER BY o.purchase_ts) AS rn
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY c.customer_unique_id, o.order_id, o.purchase_ts
),
firsts AS (SELECT * FROM first_order WHERE rn = 1),
orders_per_customer AS (
    SELECT c.customer_unique_id, COUNT(*) AS n
    FROM orders o JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
)
SELECT CASE WHEN first_value <= 100 THEN '0-100'
            WHEN first_value <= 200 THEN '101-200'
            WHEN first_value <= 500 THEN '201-500'
            ELSE '500+' END AS first_order_band,
       COUNT(*) AS customers,
       ROUND(100.0 * SUM(CASE WHEN n > 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS repeat_pct
FROM firsts f JOIN orders_per_customer o ON o.customer_unique_id = f.customer_unique_id
GROUP BY first_order_band
ORDER BY MIN(first_value);
