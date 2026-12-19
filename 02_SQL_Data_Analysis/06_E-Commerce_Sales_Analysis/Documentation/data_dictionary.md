# Data Dictionary — E-Commerce Database

Database: `Database/ecommerce.db` (SQLite) · Source: Olist Brazilian e-commerce public dataset

## customers (99,441 rows)
| Column | Type | Description |
|---|---|---|
| customer_id | TEXT PK | Per-order customer key |
| customer_unique_id | TEXT | Person-level key (use this for repeat analysis) |
| zip_code_prefix | INTEGER | Postal prefix |
| city | TEXT | City |
| state | TEXT | 2-letter federation unit |

## orders (99,441 rows)
| Column | Type | Description |
|---|---|---|
| order_id | TEXT PK | Order |
| customer_id | TEXT FK | → customers |
| order_status | TEXT | delivered / shipped / canceled / unavailable / invoiced / processing / created / approved |
| purchase_ts | TEXT | Purchase timestamp (ISO) |
| approved_ts | TEXT | Payment approval |
| delivered_carrier_ts | TEXT | Handed to carrier |
| delivered_customer_ts | TEXT | Delivered to customer |
| estimated_delivery_ts | TEXT | Promised delivery |

## order_items (112,650 rows)
| Column | Type | Description |
|---|---|---|
| order_id | TEXT FK | → orders |
| order_item_id | INTEGER | Line number (PK with order_id) |
| product_id | TEXT FK | → products |
| seller_id | TEXT | Seller (no dimension table in this source) |
| shipping_limit_ts | TEXT | Seller shipping deadline |
| price | REAL | Item price (BRL) |
| freight_value | REAL | Freight (BRL) |

## payments (103,886 rows)
| Column | Type | Description |
|---|---|---|
| order_id | TEXT FK | → orders |
| payment_sequential | INTEGER | PK with order_id |
| payment_type | TEXT | credit_card / boleto / voucher / debit_card / not_defined |
| installments | INTEGER | Number of instalments |
| payment_value | REAL | Amount paid |

## reviews (99,224 rows)
| Column | Type | Description |
|---|---|---|
| review_id | TEXT | Review id (not unique in the source) |
| order_id | TEXT FK | → orders |
| score | INTEGER | 1–5 stars |
| creation_ts | TEXT | Review creation |
| answer_ts | TEXT | Survey answer |

## products (32,951 rows)
| Column | Type | Description |
|---|---|---|
| product_id | TEXT PK | Product |
| category_pt | TEXT | Category (Portuguese) |
| category_en | TEXT | Category (English) |
| name_length, description_length, photos_qty | INTEGER | Listing metadata |
| weight_g, length_cm, height_cm, width_cm | REAL | Physical dimensions |

## Relationships

```text
customers 1 ──── * orders 1 ──── * order_items * ──── 1 products
                        │
                        ├──── * payments
                        └──── * reviews
```

## Portability notes (MySQL / PostgreSQL)

- TEXT keys stay VARCHAR/TEXT; REAL → DECIMAL(10,2) or NUMERIC.
- `strftime('%Y-%m', ts)` → `DATE_FORMAT(ts, '%Y-%m')` (MySQL) or `to_char(ts, 'YYYY-MM')` (PostgreSQL); in PostgreSQL use a real `timestamp` column type.
- `julianday()` → `DATEDIFF` (MySQL) / date subtraction (PostgreSQL).
- `NTILE`, `ROW_NUMBER`, `LAG` are identical in all three engines.
- `EXPLAIN QUERY PLAN` → `EXPLAIN` (MySQL/PostgreSQL).
