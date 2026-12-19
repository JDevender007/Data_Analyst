"""Project 03 - step 2: build the SKU inventory master.

Input : Dataset/cleaned_transactions.csv
Output: Dataset/inventory_master.csv      (one row per SKU)
        Dataset/monthly_demand.csv        (period totals for the dashboard)
        Dataset/abc_xyz_summary.csv

Inventory model assumptions (documented for the business user):
- Lead time          : 30 days (assumed supplier lead time)
- Service level      : 95%  (z = 1.65)
- Holding rate       : 20% of unit price per year
- Order cost         : 50 GBP per purchase order
- daily std demand   : monthly std / sqrt(30)  (Poisson-style monthly aggregation)
- Reorder point      : mean daily demand * lead time + z * daily std * sqrt(lead time)
- EOQ                : sqrt(2 * annual demand * order cost / (holding rate * unit price))

Run: python Python/02_build_inventory_master.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "Dataset" / "cleaned_transactions.csv"

LEAD_TIME_DAYS = 30
Z = 1.65
HOLDING_RATE = 0.20
ORDER_COST = 50.0
PERIOD_DAYS = 365 * 2 + 10  # 2009-12-01 .. 2011-12-09


def main() -> None:
    df = pd.read_csv(CLEAN, parse_dates=["invoice_date"])
    end = df["invoice_date"].max()

    # monthly units per SKU over the complete month range (zeros included)
    df["month"] = df["invoice_date"].dt.to_period("M")
    months = pd.period_range(df["month"].min(), df["month"].max(), freq="M")
    monthly = (df.groupby(["stock_code", "month"])["quantity"].sum()
                 .unstack(fill_value=0)
                 .reindex(columns=months, fill_value=0))

    # one aggregation pass for the SKU attributes (no per-SKU filtering)
    agg = df.groupby("stock_code").agg(
        description=("description", lambda s: s.mode().iat[0] if not s.empty else ""),
        total_units=("quantity", "sum"),
        total_revenue=("revenue", "sum"),
        orders=("invoice", "nunique"),
        customers=("customer_id", "nunique"),
        first_sale=("invoice_date", "min"),
        last_sale=("invoice_date", "max"),
    )

    # demand statistics, vectorised over the monthly matrix
    units = monthly.values.astype(float)
    mean_m = units.mean(axis=1)
    std_m = units.std(axis=1, ddof=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        cv = np.where(mean_m > 0, std_m / mean_m, np.nan)
    mean_daily = mean_m / 30.0
    safety = Z * (std_m / np.sqrt(30.0)) * np.sqrt(LEAD_TIME_DAYS)  # = Z * std_m
    rop = mean_daily * LEAD_TIME_DAYS + safety
    annual = units.sum(axis=1) * 365.0 / PERIOD_DAYS
    price = (agg["total_revenue"] / agg["total_units"]).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        eoq = np.sqrt(2 * annual * ORDER_COST / (HOLDING_RATE * price))

    stats = pd.DataFrame({
        "mean_monthly_units": mean_m.round(1),
        "std_monthly_units": std_m.round(1),
        "cv": np.round(cv, 3),
        "mean_daily_units": mean_daily.round(2),
        "safety_stock": np.round(safety, 1),
        "reorder_point": np.round(rop, 1),
        "eoq": np.round(eoq, 0),
        "active_months": (units > 0).sum(axis=1),
    }, index=monthly.index)

    master = agg.join(stats).reset_index()
    master["months_in_period"] = len(months)
    master["avg_unit_price"] = (master["total_revenue"] / master["total_units"]).round(2)
    master["days_since_last_sale"] = (end - master["last_sale"]).dt.days
    master["first_sale"] = master["first_sale"].dt.date.astype(str)
    master["last_sale"] = master["last_sale"].dt.date.astype(str)
    master = master.sort_values("total_revenue", ascending=False)

    # ABC classification on revenue (80 / 95 cut-offs)
    master["revenue_share"] = master["total_revenue"] / master["total_revenue"].sum()
    master["cum_share"] = master["revenue_share"].cumsum()
    master["abc"] = np.where(master["cum_share"] <= 0.80, "A",
                     np.where(master["cum_share"] <= 0.95, "B", "C"))

    # XYZ classification on demand variability
    master["xyz"] = pd.cut(master["cv"], bins=[-1, 0.5, 1.0, np.inf], labels=["X", "Y", "Z"]).astype(str)
    master["segment"] = master["abc"] + master["xyz"]

    # dead stock: no sales for the last 180 days of the period
    master["dead_stock"] = master["days_since_last_sale"] > 180
    master["reorder_flag"] = (~master["dead_stock"]) & (master["mean_daily_units"] > 0)

    master.to_csv(ROOT / "Dataset" / "inventory_master.csv", index=False)

    monthly_out = df.groupby("month").agg(units=("quantity", "sum"),
                                         revenue=("revenue", "sum"),
                                         orders=("invoice", "nunique"),
                                         active_skus=("stock_code", "nunique")).reset_index()
    monthly_out["month"] = monthly_out["month"].astype(str)
    monthly_out.to_csv(ROOT / "Dataset" / "monthly_demand.csv", index=False)

    summary = (master.groupby(["abc", "xyz"])
                     .agg(skus=("stock_code", "count"),
                          revenue=("total_revenue", "sum"),
                          units=("total_units", "sum"))
                     .reset_index())
    summary.to_csv(ROOT / "Dataset" / "abc_xyz_summary.csv", index=False)

    print(f"SKUs: {len(master):,}")
    print(f"total revenue: {master['total_revenue'].sum():,.2f}")
    print("\nABC-XYZ summary:")
    print(summary.to_string(index=False))
    print(f"\ndead stock SKUs: {int(master['dead_stock'].sum()):,}")
    print(master[["stock_code", "description", "total_revenue", "abc", "xyz", "reorder_point"]].head(10).to_string(index=False))


if __name__ == "__main__":
    main()
