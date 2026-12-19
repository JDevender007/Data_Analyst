"""Descriptive analysis for the experiment: the story behind the test."""
import pandas as pd


def group_profile(df: pd.DataFrame) -> pd.DataFrame:
    out = (df.groupby("version")
           .agg(players=("userid", "count"),
                retention_1_pct=("retention_1", "mean"),
                retention_7_pct=("retention_7", "mean"),
                avg_rounds=("sum_gamerounds", "mean"),
                median_rounds=("sum_gamerounds", "median"))
           .reset_index())
    for col in ("retention_1_pct", "retention_7_pct"):
        out[col] = (100 * out[col]).round(2)
    out[["avg_rounds", "median_rounds"]] = out[["avg_rounds", "median_rounds"]].round(1)
    return out


def retention_by_rounds_band(df: pd.DataFrame) -> pd.DataFrame:
    bins = [-1, 4, 19, 49, 99, float("inf")]
    labels = ["0-4", "5-19", "20-49", "50-99", "100+"]
    d = df.assign(rounds_band=pd.cut(df["sum_gamerounds"], bins=bins, labels=labels))
    out = (d.groupby(["rounds_band", "version"], observed=True)
           .agg(players=("userid", "count"), retention_7=("retention_7", "mean"))
           .reset_index())
    out["retention_7_pct"] = (100 * out["retention_7"]).round(1)
    return out.drop(columns="retention_7")


def rounds_outliers(df: pd.DataFrame, z: float = 4.0) -> pd.DataFrame:
    """Extreme players by game rounds (the classic heavy-tail example)."""
    mean, std = df["sum_gamerounds"].mean(), df["sum_gamerounds"].std()
    cut = mean + z * std
    out = df[df["sum_gamerounds"] > cut][["userid", "version", "sum_gamerounds", "retention_7"]]
    return out.sort_values("sum_gamerounds", ascending=False).head(10)
