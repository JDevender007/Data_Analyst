# Data Dictionary — Product Performance Database

Database: `Database/products.db` (SQLite subset of Olist)

## products (32,951)
product_id TEXT PK · category_pt TEXT · category_en TEXT · name_length · description_length · photos_qty · weight_g · length_cm · height_cm · width_cm

## orders (99,441)
order_id TEXT PK · order_status TEXT · purchase_ts TEXT (ISO)

## order_items (112,650)
order_id TEXT FK · order_item_id · product_id TEXT FK · seller_id TEXT · price REAL · freight_value REAL · PK(order_id, order_item_id)

## Views

- `vw_product_performance`: per product - category, units, revenue, avg price, first/last sale.
- `vw_category_performance`: per category - products, units, revenue, revenue per unit.

## Definitions

- Revenue = `SUM(price)` on order items (excludes freight).
- Growth comparison windows: H2 2017 = 2017-07-01..2017-12-31, H1 2018 = 2018-01-01..2018-06-30.
- Pareto share computed on cumulative revenue ordered descending.

## Portability

Window functions (RANK, ROW_NUMBER, SUM OVER) are identical in MySQL 8+ and PostgreSQL; `strftime` → `DATE_FORMAT`/`to_char`.
