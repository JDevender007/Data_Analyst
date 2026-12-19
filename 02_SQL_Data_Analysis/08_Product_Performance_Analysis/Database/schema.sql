-- Product performance database schema (SQLite)
-- Subset of the Olist dataset focused on the product catalogue.
-- Portability: TEXT -> VARCHAR, REAL -> DECIMAL in MySQL/PostgreSQL.

DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;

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
    order_id    TEXT PRIMARY KEY,
    order_status TEXT NOT NULL,
    purchase_ts TEXT
);

CREATE TABLE order_items (
    order_id      TEXT NOT NULL REFERENCES orders(order_id),
    order_item_id INTEGER NOT NULL,
    product_id    TEXT REFERENCES products(product_id),
    seller_id     TEXT,
    price         REAL NOT NULL,
    freight_value REAL NOT NULL,
    PRIMARY KEY (order_id, order_item_id)
);

CREATE INDEX idx_items_product ON order_items(product_id);
CREATE INDEX idx_items_order   ON order_items(order_id);
CREATE INDEX idx_orders_ts     ON orders(purchase_ts);
