# Data Dictionary — Banking Database

Database: `Database/bank.db` (SQLite) · Synthetic data (seed 7)

## customers (300)
customer_id INTEGER PK · name TEXT · city TEXT · segment ('Retail'/'Premium'/'Business', CHECK) · birth_year INTEGER

## accounts (400)
account_id INTEGER PK · customer_id FK → customers · account_type ('Savings'/'Current', CHECK) · opened_date TEXT · status ('Active'/'Dormant', CHECK)

## transactions (68,430)
transaction_id INTEGER PK · account_id FK → accounts · ts TEXT · txn_type (Deposit / Withdrawal / Transfer In / Transfer Out / Payment / Fee / Interest) · amount REAL (≥ 0, CHECK) · channel (ATM / Online / Branch / UPI / System / Transfer) · counterparty TEXT · balance_after REAL

Balance convention: `balance_after` = previous balance + signed amount (inflow: Deposit, Transfer In, Interest; outflow: everything else), computed in chronological order per account.

## Views
- `vw_monthly_activity`: month, txns, inflow, outflow.
- `vw_account_summary`: per account - owner, segment, txns, turnover, min/max balance.

## Analysis definitions
- Round-cash pattern: Deposit ≥ 10,000, Branch channel, amount multiple of 1,000, ≥ 3 occurrences per account.
- Large rapid flow: Transfer In ≥ 500,000 followed within 2 days by Transfer Out on the same account.
- Z-score: (amount − account mean) / account std, std computed as sqrt(E[x²] − E[x]²).

## Portability
PostgreSQL/MySQL/SQL Server have `STDDEV`; `strftime` → `to_char`/`DATE_FORMAT`/`FORMAT`.
