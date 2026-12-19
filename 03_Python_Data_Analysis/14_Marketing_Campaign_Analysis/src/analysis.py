"""Campaign performance analysis."""
import pandas as pd


def overall_funnel(df: pd.DataFrame) -> dict:
    contacted = len(df)
    subscribed = int(df["subscribed"].sum())
    return {
        "contacted": contacted,
        "subscribed": subscribed,
        "conversion_pct": round(100 * subscribed / contacted, 2),
        "avg_contacts_per_customer": round(float(df["campaign"].mean()), 2),
        "median_call_minutes": round(float(df["duration_min"] .median()), 1),
    }


def conversion_by(df: pd.DataFrame, column: str, min_rows: int = 0) -> pd.DataFrame:
    """Rows, conversions and conversion rate per category, biggest first."""
    out = (df.groupby(column, observed=True)
           .agg(customers=("subscribed", "count"), converted=("subscribed", "sum"))
           .reset_index())
    out["conversion_pct"] = (100 * out["converted"] / out["customers"]).round(2)
    out = out[out["customers"] >= min_rows]
    return out.sort_values("conversion_pct", ascending=False).reset_index(drop=True)


def monthly_campaign(df: pd.DataFrame) -> pd.DataFrame:
    from .data_loader import MONTH_ORDER
    out = (df.groupby("month")
           .agg(customers=("subscribed", "count"), converted=("subscribed", "sum"))
           .reindex(MONTH_ORDER)
           .dropna()
           .reset_index())
    out["conversion_pct"] = (100 * out["converted"] / out["customers"]).round(2)
    return out


def campaign_effort(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("campaign_band", observed=True)
           .agg(customers=("subscribed", "count"), converted=("subscribed", "sum"))
           .reset_index())
    out["conversion_pct"] = (100 * out["converted"] / out["customers"]).round(2)
    return out


def duration_profile(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("subscribed")["duration_min"]
           .agg(["median", "mean", "count"]).reset_index())
    out["subscribed"] = out["subscribed"].map({0: "not subscribed", 1: "subscribed"})
    return out.round(2)


def channel_summary(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("contact")
           .agg(customers=("subscribed", "count"), converted=("subscribed", "sum"))
           .reset_index())
    out["conversion_pct"] = (100 * out["converted"] / out["customers"]).round(2)
    return out.sort_values("conversion_pct", ascending=False)


def previous_outcome(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("poutcome")
           .agg(customers=("subscribed", "count"), converted=("subscribed", "sum"))
           .reset_index())
    out["conversion_pct"] = (100 * out["converted"] / out["customers"]).round(2)
    return out.sort_values("conversion_pct", ascending=False)
