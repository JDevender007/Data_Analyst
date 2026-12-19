-- ============================================================
-- 04 · Sales analysis
-- Business question: how is revenue evolving, and how do
--                    customers pay?
-- Definition: revenue = item price (excl. freight), delivered and
--             non-cancelled orders, by purchase month.
-- ============================================================

-- 4.1 Monthly revenue and orders
SELECT strftime('%Y-%m', o.purchase_ts) AS month,
       COUNT(DISTINCT o.order_id)      AS orders,
       ROUND(SUM(oi.price), 2)         AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status NOT IN ('canceled', 'unavailable')
GROUP BY 1
ORDER BY 1;

-- 4.2 Month-over-month growth (window function LAG)
WITH m AS (
    SELECT strftime('%Y-%m', o.purchase_ts) AS month, SUM(oi.price) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY 1
)
SELECT month, ROUND(revenue, 2) AS revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 1) AS mom_growth_pct
FROM m
ORDER BY month;

-- 4.3 Average order value by month
SELECT strftime('%Y-%m', o.purchase_ts) AS month,
       ROUND(AVG(order_total), 2)      AS avg_order_value
FROM (
    SELECT o.order_id, o.purchase_ts, SUM(oi.price + oi.freight_value) AS order_total
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY o.order_id
) o
GROUP BY 1
ORDER BY 1;

-- 4.4 Payment type mix
SELECT payment_type,
       COUNT(*)                        AS payments,
       ROUND(SUM(payment_value), 2)    AS value,
       ROUND(AVG(payment_value), 2)    AS avg_value
FROM payments
GROUP BY payment_type
ORDER BY value DESC;

-- 4.5 Do instalments raise the basket?
SELECT MIN(installments, 12) AS installments_up_to_12,
       COUNT(*)               AS payments,
       ROUND(AVG(payment_value), 2) AS avg_payment
FROM payments
GROUP BY 1
ORDER BY 1;

-- 4.6 Freight as a share of what customers spend
SELECT ROUND(SUM(freight_value), 2)                              AS freight,
       ROUND(SUM(price), 2)                                      AS item_value,
       ROUND(100.0 * SUM(freight_value) / SUM(price), 2)         AS freight_pct_of_items
FROM order_items;
