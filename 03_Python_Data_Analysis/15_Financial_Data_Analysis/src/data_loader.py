"""Loading and cleaning for the stock price extracts.

Data quirks handled (documented in the README):
- The TSLA file starts with one row whose 'date' is a time ('11:34') -> dropped.
- 'volume' is text with thousands separators -> parsed to a number.
- Rows are sorted newest-first in the TSLA file -> re-sorted ascending.
"""
from pathlib import Path
import re

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW = PROJECT_ROOT / "Dataset" / "raw"
FILES = {"AAPL": RAW / "aapl_daily.csv", "TSLA": RAW / "tsla_daily.csv"}

_DATE = re.compile(r"^\d{4}[-/]\d{2}[-/]\d{2}$")


def load_stock(ticker: str, path: Path | None = None) -> pd.DataFrame:
    """Load one ticker: clean rows, parse dates/numbers, add returns & drawdown."""
    path = Path(path) if path else FILES[ticker]
    if not path.exists():
        raise FileNotFoundError(f"{path} not found - see README for the download step")
    df = pd.read_csv(path)
    # some files prefix every column with the ticker, e.g. 'AAPL.Close'
    df.columns = [re.sub(r"^[a-z0-9]+\.", "", c.strip().strip('"').lower()) for c in df.columns]
    required = {"date", "open", "high", "low", "close", "volume"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{path.name} is missing columns: {sorted(missing)}")

    n0 = len(df)
    df = df[df["date"].astype(str).str.match(_DATE)]          # drop junk date rows
    df = df.drop_duplicates(subset="date")
    df["date"] = pd.to_datetime(df["date"], format="mixed", dayfirst=False)
    for col in ("open", "high", "low", "close"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["volume"] = (df["volume"].astype(str).str.replace(",", "", regex=False))
    df["volume"] = pd.to_numeric(df["volume"], errors="coerce")
    df = df.dropna(subset=["close"]).sort_values("date").reset_index(drop=True)
    df["ticker"] = ticker
    df["daily_return"] = df["close"].pct_change()
    df["cummax"] = df["close"].cummax()
    df["drawdown"] = df["close"] / df["cummax"] - 1
    df["ma20"] = df["close"].rolling(20).mean()
    df["ma50"] = df["close"].rolling(50).mean()
    df.attrs["rows_dropped"] = n0 - len(df)
    return df


def load_all() -> dict[str, pd.DataFrame]:
    return {t: load_stock(t) for t in FILES}
