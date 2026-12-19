-- Banking database schema (SQLite; portable to PostgreSQL / SQL Server)
-- Synthetic data (fixed seed 7), clearly labelled in the README.

DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS accounts;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    city        TEXT NOT NULL,
    segment     TEXT CHECK (segment IN ('Retail', 'Premium', 'Business')),
    birth_year  INTEGER
);

CREATE TABLE accounts (
    account_id   INTEGER PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(customer_id),
    account_type TEXT CHECK (account_type IN ('Savings', 'Current')),
    opened_date  TEXT NOT NULL,
    status       TEXT CHECK (status IN ('Active', 'Dormant'))
);

CREATE TABLE transactions (
    transaction_id INTEGER PRIMARY KEY,
    account_id     INTEGER NOT NULL REFERENCES accounts(account_id),
    ts             TEXT NOT NULL,
    txn_type       TEXT NOT NULL,
    amount         REAL NOT NULL CHECK (amount >= 0),
    channel        TEXT,
    counterparty   TEXT,
    balance_after  REAL
);

CREATE INDEX idx_txn_account ON transactions(account_id);
CREATE INDEX idx_txn_ts      ON transactions(ts);
CREATE INDEX idx_acct_cust   ON accounts(customer_id);
