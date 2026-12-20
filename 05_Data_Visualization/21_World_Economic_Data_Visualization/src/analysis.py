"""Aggregations for the World Bank economic visualization."""
import numpy as np
import pandas as pd


def top_gdp(n: int = 15) -> pd.DataFrame:
    from src.data_loader import latest_values
    return latest_values("gdp_usd").head(n)


def region_share() -> pd.DataFrame:
    from src.data_loader import latest_values
    g = latest_values("gdp_usd")
    out = g.groupby("region", as_index=False).agg(gdp=("gdp_usd", "sum"),
                                                  countries=("iso3", "nunique"))
    out["share_pct"] = (out["gdp"] / out["gdp"].sum() * 100).round(1)
    return out.sort_values("gdp", ascending=False)


def top_population(n: int = 15) -> pd.DataFrame:
    from src.data_loader import latest_values
    return latest_values("population").head(n)


def growth_series(iso3_list: list[str]) -> pd.DataFrame:
    """GDP growth % time series for selected economies (wide)."""
    from src.data_loader import load_indicator
    df = load_indicator("gdp_growth")
    sub = df[df["iso3"].isin(iso3_list)]
    wide = sub.pivot_table(index="year", columns="country", values="value")
    return wide.sort_index()


def gdp_per_capita() -> pd.DataFrame:
    """Latest GDP and population -> GDP per capita."""
    from src.data_loader import latest_values
    g = latest_values("gdp_usd")[["iso3", "country", "region", "gdp_usd", "value_year"]]
    p = latest_values("population")[["iso3", "population"]]
    out = g.merge(p, on="iso3", how="inner")
    out["gdp_per_capita"] = (out["gdp_usd"] / out["population"]).round(0)
    return out.sort_values("gdp_per_capita", ascending=False).reset_index(drop=True)


def bubble_frame(min_population: int = 1_000_000) -> pd.DataFrame:
    """GDP per capita vs latest GDP growth, bubble size = population."""
    from src.data_loader import latest_values
    base = gdp_per_capita()
    gr = latest_values("gdp_growth")[["iso3", "gdp_growth"]]
    out = base.merge(gr, on="iso3", how="inner")
    out = out[out["population"] >= min_population].dropna(
        subset=["gdp_per_capita", "gdp_growth"])
    return out.reset_index(drop=True)


def inflation_heatmap(n: int = 20, clip: float = 30.0) -> pd.DataFrame:
    """Country x year inflation matrix for the top-n economies, clipped."""
    from src.data_loader import load_indicator, latest_values
    top = latest_values("gdp_usd").head(n)
    df = load_indicator("inflation")
    sub = df[df["iso3"].isin(top["iso3"])]
    matrix = (sub.pivot_table(index="country", columns="year", values="value")
              .reindex(top["country"]))
    return matrix.clip(-clip, clip)


def unemployment_latest(n: int = 15) -> pd.DataFrame:
    """Unemployment for the n largest economies (matches the chart title)."""
    from src.data_loader import latest_values
    une = latest_values("unemployment")
    top_gdp = set(latest_values("gdp_usd").head(n)["iso3"])
    out = une[une["iso3"].isin(top_gdp)].sort_values(
        "unemployment", ascending=False).reset_index(drop=True)
    return out


def cagr_frame() -> pd.DataFrame:
    """GDP CAGR 2000 -> latest, joined with GDP per capita."""
    from src.data_loader import load_indicator, latest_values
    gdp = load_indicator("gdp_usd").dropna(subset=["value"])
    first = (gdp[gdp["year"] == 2000].set_index("iso3")["value"].rename("g0"))
    last = (gdp.sort_values("year").groupby("iso3").tail(1)
            .set_index("iso3")[["value", "year"]].rename(columns={"value": "g1", "year": "y1"}))
    frame = pd.concat([first, last], axis=1).dropna()
    frame = frame[frame["g0"] > 0]
    years = (frame["y1"] - 2000).clip(lower=1)
    frame["cagr_pct"] = ((frame["g1"] / frame["g0"]) ** (1 / years) - 1) * 100
    frame = frame.reset_index()
    pc = gdp_per_capita()[["iso3", "country", "region", "gdp_per_capita"]]
    out = frame.merge(pc, on="iso3", how="inner")
    return out.replace([np.inf, -np.inf], np.nan).dropna(
        subset=["cagr_pct", "gdp_per_capita"]).reset_index(drop=True)
