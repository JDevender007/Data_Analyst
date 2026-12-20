"""Analytical queries over the Session star schema.

Every function here reproduces one of the eight DAX measures (or a cut the
report shows) in pandas, so the Power BI model and the Python outputs can be
cross-checked against each other.
"""

from __future__ import annotations

import pandas as pd

from .data_loader import PAGE_VALUE_BANDS


def core_kpis(sessions: pd.DataFrame) -> dict[str, float]:
    """The headline measures: volume, conversion, engagement."""
    n = len(sessions)
    conversions = int(sessions["Converted"].sum())
    return {
        "sessions": n,
        "conversions": conversions,
        "conversion_rate": conversions / n,
        "avg_page_value": float(sessions["Page Values"].mean()),
        "avg_bounce_rate": float(sessions["Bounce Rates"].mean()),
        "avg_exit_rate": float(sessions["Exit Rates"].mean()),
        "avg_session_minutes": float(sessions["Total Duration"].mean()) / 60,
        "pages_per_session": float(sessions["Total Pages"].sum()) / n,
    }


def _volume_summary(fact: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    g = (fact.groupby(keys, as_index=False)
         .agg(sessions=("Converted", "size"), conversions=("Converted", "sum")))
    g["conversion_rate"] = g["conversions"] / g["sessions"]
    return g


def month_summary(sessions: pd.DataFrame, months: pd.DataFrame) -> pd.DataFrame:
    """Sessions and conversion rate per month, in calendar order."""
    merged = sessions.merge(months, on="Month Key", how="left")
    g = _volume_summary(merged, ["Month Key", "Month Name", "Month Index", "Quarter"])
    return g.sort_values("Month Index").reset_index(drop=True)


def visitor_summary(sessions: pd.DataFrame, visitors: pd.DataFrame) -> pd.DataFrame:
    """Sessions and conversion rate per visitor type."""
    merged = sessions.merge(visitors, on="Visitor Type Key", how="left")
    g = _volume_summary(merged, ["Visitor Type Key", "Visitor Type Label"])
    return g.sort_values("sessions", ascending=False).reset_index(drop=True)


def traffic_summary(sessions: pd.DataFrame, traffic: pd.DataFrame) -> pd.DataFrame:
    """Sessions and conversion rate per traffic source, busiest first."""
    merged = sessions.merge(traffic, on="Traffic Type Key", how="left")
    g = _volume_summary(merged, ["Traffic Type Key", "Traffic Source"])
    return g.sort_values("sessions", ascending=False).reset_index(drop=True)


def page_value_bands(sessions: pd.DataFrame) -> pd.DataFrame:
    """Conversion rate plus session/conversion share per Page Value band."""
    g = (sessions.groupby("Page Value Band", as_index=False)
         .agg(sessions=("Converted", "size"), conversions=("Converted", "sum")))
    g["conversion_rate"] = g["conversions"] / g["sessions"]
    g["session_share"] = g["sessions"] / g["sessions"].sum()
    g["conversion_share"] = g["conversions"] / g["conversions"].sum()
    g["Page Value Band"] = pd.Categorical(g["Page Value Band"],
                                         categories=PAGE_VALUE_BANDS, ordered=True)
    return g.sort_values("Page Value Band").reset_index(drop=True)


def page_value_concentration(sessions: pd.DataFrame) -> dict[str, float]:
    """How much of the conversion outcome rides on sessions with page value > 0."""
    valuable = sessions["Page Values"] > 0
    total_conv = int(sessions["Converted"].sum())
    conv_in_valuable = int(sessions.loc[valuable, "Converted"].sum())
    return {
        "valuable_session_share": float(valuable.mean()),
        "valuable_conversion_share": conv_in_valuable / total_conv,
    }


def depth_summary(sessions: pd.DataFrame, q: int = 5) -> pd.DataFrame:
    """Conversion rate across quantile bins of Total Pages."""
    binned = sessions.assign(_bin=pd.qcut(sessions["Total Pages"], q, duplicates="drop"))
    g = (binned.groupby("_bin", observed=True, as_index=False)
         .agg(sessions=("Converted", "size"), conversions=("Converted", "sum")))
    g["conversion_rate"] = g["conversions"] / g["sessions"]
    g = g.rename(columns={"_bin": "pages_bin"})
    g["pages_bin"] = g["pages_bin"].astype(str)
    return g


def exit_rate_summary(sessions: pd.DataFrame, q: int = 5) -> pd.DataFrame:
    """Conversion rate across quantile bins of Exit Rates."""
    binned = sessions.assign(_bin=pd.qcut(sessions["Exit Rates"], q, duplicates="drop"))
    g = (binned.groupby("_bin", observed=True, as_index=False)
         .agg(sessions=("Converted", "size"), conversions=("Converted", "sum")))
    g["conversion_rate"] = g["conversions"] / g["sessions"]
    g = g.rename(columns={"_bin": "exit_bin"})
    g["exit_bin"] = g["exit_bin"].astype(str)
    return g


def weekend_summary(sessions: pd.DataFrame) -> pd.DataFrame:
    """Sessions and conversion rate on weekdays vs weekends."""
    g = _volume_summary(sessions.assign(Day=sessions["Weekend"].map(
        {True: "Weekend", False: "Weekday"})), ["Day"])
    return g.sort_values("Day").reset_index(drop=True)
