"""Financial analysis: risk/return, drawdowns, anomalies and correlation."""
import numpy as np
import pandas as pd


def summary(prices: pd.DataFrame) -> dict:
    """Risk/return profile of one ticker's daily closes."""
    ret = prices["daily_return"].dropna()
    ann_vol = float(ret.std() * np.sqrt(252))
    total_return = float(prices["close"].iloc[-1] / prices["close"].iloc[0] - 1)
    n_years = max((prices["date"].iloc[-1] - prices["date"].iloc[0]).days / 365.25, 1e-9)
    cagr = float((1 + total_return) ** (1 / n_years) - 1)
    return {
        "ticker": prices["ticker"].iloc[0],
        "start": prices["date"].min().date().isoformat(),
        "end": prices["date"].max().date().isoformat(),
        "trading_days": int(len(prices)),
        "start_close": round(float(prices["close"].iloc[0]), 2),
        "end_close": round(float(prices["close"].iloc[-1]), 2),
        "total_return_pct": round(100 * total_return, 1),
        "cagr_pct": round(100 * cagr, 1),
        "ann_volatility_pct": round(100 * ann_vol, 1),
        "best_day_pct": round(100 * float(ret.max()), 1),
        "worst_day_pct": round(100 * float(ret.min()), 1),
        "max_drawdown_pct": round(100 * float(prices["drawdown"].min()), 1),
    }


def monthly_returns(prices: pd.DataFrame) -> pd.DataFrame:
    m = prices.set_index("date")["close"].resample("ME").last()
    out = (m.pct_change().dropna() * 100).round(1).rename("monthly_return_pct")
    return out.reset_index()


def detect_anomalies(prices: pd.DataFrame, z: float = 3.0) -> pd.DataFrame:
    """Days whose return is more than `z` standard deviations from the mean."""
    ret = prices["daily_return"]
    zscores = (ret - ret.mean()) / ret.std()
    out = prices.loc[zscores.abs() > z, ["date", "close", "daily_return"]].copy()
    out["z_score"] = zscores[zscores.abs() > z].round(2)
    out["direction"] = np.where(out["daily_return"] > 0, "spike up", "drop")
    out["daily_return"] = (100 * out["daily_return"]).round(1)
    return out.reset_index(drop=True)


def period_comparison(prices: pd.DataFrame) -> pd.DataFrame:
    """First half vs second half of the series: average return and volatility."""
    mid = prices["date"].iloc[len(prices) // 2]
    ret = prices.set_index("date")["daily_return"]
    first, second = ret[ret.index < mid], ret[ret.index >= mid]
    return pd.DataFrame({
        "period": ["first half", "second half"],
        "start": [first.index.min().date(), second.index.min().date()],
        "end": [first.index.max().date(), second.index.max().date()],
        "avg_daily_return_pct": [round(100 * first.mean(), 3), round(100 * second.mean(), 3)],
        "volatility_pct": [round(100 * first.std(), 2), round(100 * second.std(), 2)],
    })


def correlation(aapl: pd.DataFrame, tsla: pd.DataFrame) -> dict:
    """Pearson correlation of daily returns on overlapping trading dates."""
    merged = (aapl[["date", "daily_return"]].rename(columns={"daily_return": "aapl"})
              .merge(tsla[["date", "daily_return"]].rename(columns={"daily_return": "tsla"}),
                     on="date"))
    merged = merged.dropna()
    corr = merged["aapl"].corr(merged["tsla"])
    return {
        "overlap_days": int(len(merged)),
        "overlap_from": merged["date"].min().date().isoformat(),
        "overlap_to": merged["date"].max().date().isoformat(),
        "pearson_r": round(float(corr), 3),
    }, merged


def rolling_volatility(prices: pd.DataFrame, window: int = 20) -> pd.DataFrame:
    out = prices[["date"]].copy()
    out["rolling_vol_pct"] = (prices["daily_return"].rolling(window).std() * 100).round(2)
    return out
