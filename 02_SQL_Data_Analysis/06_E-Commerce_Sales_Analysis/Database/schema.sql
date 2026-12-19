-- E-Commerce database schema (SQLite)
-- Source: Olist Brazilian e-commerce public dataset (9 tables)
-- Design: 6 normalized tables with primary and foreign keys.
-- Timestamps are stored as ISO-8601 TEXT (SQLite convention; comparable as strings).
-- Portability: this DDL runs on MySQL/PostgreSQL with minor type changes
--   (TEXT -> VARCHAR, INTEGER -> INT, REAL -> DECIMAL/NUMERIC), documented in README.

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id        TEXT PRIMARY KEY,
    customer_unique_id TEXT NOT NULL,
    zip_code_prefix    INTEGER,
    city               TEXT,
    state              TEXT
);

CREATE TABLE products (
    product_id          TEXT PRIMARY KEY,
    category_pt         TEXT,
    category_en         TEXT,
    name_length         INTEGER,
    description_length  INTEGER,
    photos_qty          INTEGER,
    weight_g            REAL,
    length_cm           REAL,
    height_cm           REAL,
    width_cm            REAL
);

CREATE TABLE orders (
    order_id                TEXT PRIMARY KEY,
    customer_id             TEXT NOT NULL REFERENCES customers(customer_id),
    order_status            TEXT NOT NULL,
    purchase_ts             TEXT,
    approved_ts             TEXT,
    delivered_carrier_ts    TEXT,
    delivered_customer_ts   TEXT,
    estimated_delivery_ts   TEXT
);

CREATE TABLE order_items (
    order_id           TEXT NOT NULL REFERENCES orders(order_id),
    order_item_id      INTEGER NOT NULL,
    product_id         TEXT REFERENCES products(product_id),
    seller_id          TEXT,
    shipping_limit_ts  TEXT,
    price              REAL NOT NULL,
    freight_value      REAL NOT NULL,
    PRIMARY KEY (order_id, order_item_id)
);

CREATE TABLE payments (
    order_id            TEXT NOT NULL REFERENCES orders(order_id),
    payment_sequential  INTEGER NOT NULL,
    payment_type        TEXT,
    installments        INTEGER,
    payment_value       REAL NOT NULL,
    PRIMARY KEY (order_id, payment_sequential)
);

CREATE TABLE reviews (
    review_id    TEXT,
    order_id     TEXT NOT NULL REFERENCES orders(order_id),
    score        INTEGER,
    creation_ts  TEXT,
    answer_ts    TEXT
);

CREATE INDEX idx_orders_customer  ON orders(customer_id);
CREATE INDEX idx_orders_purchase  ON orders(purchase_ts);
CREATE INDEX idx_items_product    ON order_items(product_id);
CREATE INDEX idx_items_order      ON order_items(order_id);
CREATE INDEX idx_payments_order   ON payments(order_id);
CREATE INDEX idx_reviews_order    ON reviews(order_id);
CREATE INDEX idx_customers_state  ON customers(state);
