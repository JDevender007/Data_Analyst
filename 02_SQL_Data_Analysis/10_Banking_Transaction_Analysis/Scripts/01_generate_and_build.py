"""Project 10 - generate a realistic synthetic banking database.

WHY SYNTHETIC: real banking transactions are personal financial information and
must not be used. The roadmap explicitly allows synthetic data. Generation uses a
FIXED SEED (7) so the database is fully reproducible.

The generator deliberately plants a few "unusual" behaviours (structuring-like
round cash deposits, sudden large transfers) that are NOT labelled in the data -
the anomaly-detection SQL has to find them.

Outputs: Dataset/*.csv and Database/bank.db
Run: python Scripts/01_generate_and_build.py
"""
from pathlib import Path
import random
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "Dataset"
DB = ROOT / "Database" / "bank.db"
SCHEMA = ROOT / "Database" / "schema.sql"

random.seed(7)
START = pd.Timestamp("2023-01-01")
END = pd.Timestamp("2024-12-31")
CITIES = ["Mumbai", "Delhi", "Bengaluru", "Chennai", "Pune", "Hyderabad"]
SEGMENTS = ["Retail", "Premium", "Business"]
FIRST = ["Aarav", "Priya", "Rohan", "Sneha", "Vikram", "Ananya", "Karan", "Meera", "Arjun", "Divya"]
LAST = ["Sharma", "Patel", "Kumar", "Singh", "Iyer", "Reddy"]


def main() -> None:
    DATA.mkdir(exist_ok=True)

    customers = []
    for cid in range(1, 301):
        customers.append({
            "customer_id": cid,
            "name": f"{random.choice(FIRST)} {random.choice(LAST)}",
            "city": random.choice(CITIES),
            "segment": random.choices(SEGMENTS, weights=[70, 20, 10])[0],
            "birth_year": random.randint(1960, 2000),
        })
    cust = pd.DataFrame(customers)

    accounts = []
    for aid in range(1, 401):
        cust_id = random.randint(1, 300)
        op = START - pd.Timedelta(days=random.randint(0, 3000))
        accounts.append({
            "account_id": aid,
            "customer_id": cust_id,
            "account_type": random.choices(["Savings", "Current"], weights=[70, 30])[0],
            "opened_date": op.date().isoformat(),
            "status": "Active" if random.random() > 0.08 else "Dormant",
        })
    acct = pd.DataFrame(accounts)

    # balances start positive
    balance = {aid: round(random.uniform(5_000, 250_000), 2) for aid in acct.account_id}
    initial_balance = dict(balance)

    txns = []
    tid = 1

    def add(ts, account_id, ttype, amount, channel, counterparty):
        nonlocal tid
        signed = amount if ttype in ("Deposit", "Transfer In", "Interest") else -abs(amount)
        balance[account_id] = round(balance[account_id] + signed, 2)
        txns.append({
            "transaction_id": tid, "account_id": account_id, "ts": ts.isoformat(sep=" "),
            "txn_type": ttype, "amount": round(abs(amount), 2), "channel": channel,
            "counterparty": counterparty, "balance_after": balance[account_id],
        })
        tid += 1

    active_accounts = acct[acct.status == "Active"].account_id.tolist()
    for aid in active_accounts:
        # monthly salary deposit + routine spending across two years
        for month in pd.period_range("2023-01", "2024-12", freq="M"):
            salary_day = pd.Timestamp(month.year, month.month, random.randint(1, 5))
            add(salary_day, aid, "Deposit", random.uniform(25_000, 90_000), "Transfer", "Employer Payroll")
            for _ in range(random.randint(3, 9)):
                day = pd.Timestamp(month.year, month.month, random.randint(1, 28))
                kind = random.choices(
                    ["Withdrawal", "Payment", "Transfer Out"], weights=[30, 50, 20])[0]
                amount = random.uniform(200, 12_000)
                channel = random.choices(["ATM", "Online", "Branch", "UPI"], weights=[25, 35, 10, 30])[0]
                cp = {"ATM": "ATM Cash", "Online": "Online Merchant", "Branch": "Branch Counter", "UPI": "UPI Merchant"}[channel]
                add(day, aid, kind, amount, channel, cp)
            if month.month in (3, 6, 9, 12):
                add(pd.Timestamp(month.year, month.month, 28), aid, "Interest",
                    round(balance[aid] * 0.02 / 4, 2), "System", "Bank Interest")
                add(pd.Timestamp(month.year, month.month, 28), aid, "Fee",
                    50 + random.choice([0, 25, 50]), "System", "Account Charges")

    # planted anomalies (NOT labelled): 3 accounts with structuring-like round cash deposits
    anomalies = random.sample(active_accounts, 3)
    for aid in anomalies:
        for k in range(6):
            day = pd.Timestamp("2024-06-01") + pd.Timedelta(days=k * 3 + random.randint(0, 2))
            add(day, aid, "Deposit", 49_000, "Branch", "Cash Deposit")
    # one account with a sudden huge transfer-in followed by outflows
    big = random.choice([a for a in active_accounts if a not in anomalies])
    add(pd.Timestamp("2024-09-15"), big, "Transfer In", 1_500_000, "Online", "Unknown Remitter")
    for k in range(3):
        add(pd.Timestamp("2024-09-16") + pd.Timedelta(hours=k), big, "Transfer Out", 480_000, "Online", "Unknown Beneficiary")

    txn = pd.DataFrame(txns)
    # recompute balance_after in true chronological order per account
    txn = txn.sort_values(["account_id", "ts"]).reset_index(drop=True)
    signed = txn["amount"].where(txn["txn_type"].isin(["Deposit", "Transfer In", "Interest"]), -txn["amount"])
    txn["balance_after"] = (signed.groupby(txn["account_id"]).cumsum()
                            + txn["account_id"].map(initial_balance)).round(2)
    txn = txn.sort_values("ts").reset_index(drop=True)

    cust.to_csv(DATA / "customers.csv", index=False)
    acct.to_csv(DATA / "accounts.csv", index=False)
    txn.to_csv(DATA / "transactions.csv", index=False)
    print(f"generated: {len(cust)} customers, {len(acct)} accounts, {len(txn):,} transactions")
    print(f"planted anomaly accounts (not labelled in the data): {anomalies + [big]}")

    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    try:
        con.executescript(SCHEMA.read_text(encoding="utf-8"))
        for name in ("customers", "accounts", "transactions"):
            pd.read_csv(DATA / f"{name}.csv").to_sql(name, con, if_exists="append", index=False)
        con.commit()
        for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
            n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            print(f"{t:14} {n:>8,}")
        print("integrity:", con.execute("PRAGMA integrity_check").fetchone()[0])
        bad = con.execute("""
            SELECT COUNT(*) FROM transactions t
            LEFT JOIN accounts a ON a.account_id = t.account_id
            WHERE a.account_id IS NULL""").fetchone()[0]
        print("transactions without account (should be 0):", bad)
    finally:
        con.close()
    print(f"database ready: {DB}")


if __name__ == "__main__":
    main()
