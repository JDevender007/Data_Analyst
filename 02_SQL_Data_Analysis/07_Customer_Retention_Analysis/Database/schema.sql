-- Customer retention database schema (SQLite)
-- Subset of the Olist e-commerce dataset focused on the customer lifecycle.
-- Portability: TEXT -> VARCHAR, REAL -> DECIMAL in MySQL/PostgreSQL.

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id        TEXT PRIMARY KEY,
    customer_unique_id TEXT NOT NULL,
    city               TEXT,
    state              TEXT
);

CREATE TABLE orders (
    order_id      TEXT PRIMARY KEY,
    customer_id   TEXT NOT NULL REFERENCES customers(customer_id),
    order_status  TEXT NOT NULL,
    purchase_ts   TEXT
);

CREATE TABLE order_items (
    order_id      TEXT NOT NULL REFERENCES orders(order_id),
    order_item_id INTEGER NOT NULL,
    product_id    TEXT,
    price         REAL NOT NULL,
    freight_value REAL NOT NULL,
    PRIMARY KEY (order_id, order_item_id)
);

CREATE TABLE payments (
    order_id           TEXT NOT NULL REFERENCES orders(order_id),
    payment_sequential INTEGER NOT NULL,
    payment_type       TEXT,
    payment_value      REAL NOT NULL,
    PRIMARY KEY (order_id, payment_sequential)
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_purchase ON orders(purchase_ts);
CREATE INDEX idx_items_order     ON order_items(order_id);
CREATE INDEX idx_payments_order  ON payments(order_id);
