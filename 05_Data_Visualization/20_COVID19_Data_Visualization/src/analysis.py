"""Aggregations for the COVID-19 visualization."""
import pandas as pd

ROLLING = 7


def world_daily(df: pd.DataFrame) -> pd.DataFrame:
    """Global daily series summed across countries."""
    out = df.groupby("date", as_index=False).agg(
        new_cases=("new_cases", "sum"), new_deaths=("new_deaths", "sum"))
    out["cases_ma7"] = out["new_cases"].rolling(ROLLING).mean()
    out["deaths_ma7"] = out["new_deaths"].rolling(ROLLING).mean()
    out["cumulative_cases"] = out["new_cases"].cumsum()
    out["cumulative_deaths"] = out["new_deaths"].cumsum()
    return out


def country_totals(df: pd.DataFrame) -> pd.DataFrame:
    """Latest cumulative totals + population + CFR per country."""
    last = (df.sort_values("date").groupby("location", as_index=False)
            .tail(1)[["location", "continent", "population", "total_cases", "total_deaths"]]
            .rename(columns={"total_cases": "cases", "total_deaths": "deaths"}))
    last["cfr_pct"] = (last["deaths"] / last["cases"] * 100).round(2)
    last["cases_per_million"] = (last["cases"] / last["population"] * 1e6).round(0)
    last["deaths_per_million"] = (last["deaths"] / last["population"] * 1e6).round(0)
    return last.sort_values("cases", ascending=False).reset_index(drop=True)


def top_countries(df: pd.DataFrame, metric: str = "cases", n: int = 15) -> pd.DataFrame:
    return country_totals(df).head(n) if metric == "cases" else \
        country_totals(df).sort_values(metric, ascending=False).head(n)


def top_trajectories(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Cumulative case curves for the top-n countries (wide format)."""
    top = country_totals(df).head(n)["location"]
    sub = df[df["location"].isin(top)]
    return sub.pivot_table(index="date", columns="location", values="total_cases")


def continent_totals(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate country daily counts to continents, then to totals."""
    daily = df.groupby(["continent", "date"], as_index=False).agg(
        cases=("new_cases", "sum"), deaths=("new_deaths", "sum"))
    out = daily.groupby("continent", as_index=False).agg(
        cases=("cases", "sum"), deaths=("deaths", "sum"))
    out["case_share_pct"] = (out["cases"] / out["cases"].sum() * 100).round(1)
    return out.sort_values("cases", ascending=False)


def monthly_matrix(df: pd.DataFrame, n: int = 15) -> pd.DataFrame:
    """Monthly new cases for the top-n countries (rows = country)."""
    top = country_totals(df).head(n)["location"]
    sub = df[df["location"].isin(top)].copy()
    sub["month"] = sub["date"].dt.to_period("M")
    matrix = sub.pivot_table(index="location", columns="month",
                             values="new_cases", aggfunc="sum").fillna(0)
    return matrix.loc[country_totals(df).head(n)["location"]]


def cfr_table(df: pd.DataFrame, min_cases: int = 10000) -> pd.DataFrame:
    t = country_totals(df)
    t = t[t["cases"] >= min_cases]
    return t.sort_values("cfr_pct", ascending=False).reset_index(drop=True)
