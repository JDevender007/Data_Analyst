"""Cleaning rules for the customer-order extract (every rule is logged)."""
import pandas as pd

# statuses that represent a real, completed commercial order
VALID_STATUSES = {"delivered", "shipped", "invoiced", "processing", "approved"}


def clean_orders(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Return the cleaned dataframe and a log of what changed."""
    log: dict[str, object] = {"raw_rows": len(df)}
    out = df.copy()

    out["purchase_ts"] = pd.to_datetime(out["purchase_ts"], errors="coerce")
    n_bad_ts = int(out["purchase_ts"].isna().sum())
    out = out.dropna(subset=["purchase_ts"])

    before = len(out)
    out = out.drop_duplicates(subset=["order_id"])
    log["duplicate_orders_removed"] = before - len(out)

    before = len(out)
    out = out[out["order_status"].isin(VALID_STATUSES)]
    log["invalid_status_removed"] = before - len(out)

    before = len(out)
    out = out[out["customer_unique_id"].notna() & (out["customer_unique_id"] != "")]
    log["missing_customer_removed"] = before - len(out)

    # orders without payment rows keep items info but no value -> monetary unknown
    out["order_value"] = pd.to_numeric(out["order_value"], errors="coerce")
    log["orders_without_value"] = int(out["order_value"].isna().sum())
    out = out.dropna(subset=["order_value"])
    out = out[out["order_value"] >= 0]

    out["year_month"] = out["purchase_ts"].dt.strftime("%Y-%m")
    out["main_category"] = out["main_category"].fillna("unknown")
    out["review_score"] = pd.to_numeric(out["review_score"], errors="coerce")

    log["clean_rows"] = len(out)
    log["customers"] = int(out["customer_unique_id"].nunique())
    log["bad_timestamps_removed"] = n_bad_ts
    log["revenue"] = round(float(out["order_value"].sum()), 2)
    return out.reset_index(drop=True), log
