# Data Dictionary — Retention Database

Database: `Database/retention.db` (SQLite subset of Olist)

## customers (99,441)
customer_id TEXT PK · customer_unique_id TEXT (person key) · city TEXT · state TEXT

## orders (99,441)
order_id TEXT PK · customer_id TEXT FK · order_status TEXT · purchase_ts TEXT (ISO)

## order_items (112,650)
order_id TEXT FK · order_item_id INTEGER · product_id TEXT · price REAL · freight_value REAL
PK(order_id, order_item_id)

## payments (103,886)
order_id TEXT FK · payment_sequential INTEGER · payment_type TEXT · payment_value REAL
PK(order_id, payment_sequential)

## Views

`vw_customer_lifecycle`: one row per person with state, first/last order timestamp, order count, lifetime value, recency in days and a churned flag (recency > 180 days).

## Definitions

- **Customer** = `customer_unique_id` (a person), not `customer_id` (one per order).
- **Repeat customer** = person with 2+ orders.
- **Churn** = last order more than 180 days before the dataset's last order.
- **CLV (historical)** = total `payment_value` per person.

## Portability (MySQL / PostgreSQL)

`julianday(a) - julianday(b)` → `DATEDIFF(a, b)` (MySQL) / `a::date - b::date` (PostgreSQL); `strftime` → `DATE_FORMAT` / `to_char`; NTILE/ROW_NUMBER identical.
