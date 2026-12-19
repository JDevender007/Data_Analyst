"""Forecasting models, baselines and evaluation.

Design: time-ordered splits only (never random).
    train = first 36 months | validation = next 6 | test = last 6
Models are compared on validation, the winner is refit on train+validation
and scored once on the held-out test set.
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

SEASON = 12


def split(series: pd.Series, train_n: int = 36, val_n: int = 6) -> tuple[pd.Series, pd.Series, pd.Series]:
    train = series.iloc[:train_n]
    val = series.iloc[train_n:train_n + val_n]
    test = series.iloc[train_n + val_n:]
    return train, val, test


def metrics(y_true, y_pred) -> dict:
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    mae = np.mean(np.abs(y_true - y_pred))
    rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))
    mape = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
    return {"MAE": round(float(mae), 1), "RMSE": round(float(rmse), 1), "MAPE": round(float(mape), 2)}


def naive(train: pd.Series, horizon: int) -> np.ndarray:
    return np.repeat(train.iloc[-1], horizon)


def seasonal_naive(train: pd.Series, horizon: int) -> np.ndarray:
    season = train.iloc[-SEASON:]
    return np.resize(season.values, horizon) if len(season) == SEASON else naive(train, horizon)


def moving_average(train: pd.Series, horizon: int, window: int = 3) -> np.ndarray:
    return np.repeat(train.iloc[-window:].mean(), horizon)


def holt_winters(train: pd.Series, horizon: int, seasonal: str = "add") -> np.ndarray:
    model = ExponentialSmoothing(train, trend="add", seasonal=seasonal,
                                 seasonal_periods=SEASON, initialization_method="estimated")
    fit = model.fit()
    return fit.forecast(horizon).values


def sarima(train: pd.Series, horizon: int) -> np.ndarray:
    model = SARIMAX(train, order=(1, 1, 1), seasonal_order=(1, 1, 1, SEASON),
                    enforce_stationarity=False, enforce_invertibility=False)
    fit = model.fit(disp=False)
    return np.asarray(fit.forecast(horizon))


def _lag_features(series: pd.Series) -> pd.DataFrame:
    df = pd.DataFrame({"y": series.values})
    for lag in (1, 2, 3, SEASON):
        df[f"lag{lag}"] = df["y"].shift(lag)
    df["roll3"] = df["y"].shift(1).rolling(3).mean()
    return df.dropna()


def rf_lags(train: pd.Series, horizon: int) -> np.ndarray:
    """Random Forest on lag features, predicted recursively."""
    data = _lag_features(train)
    X, y = data.drop(columns="y"), data["y"]
    model = RandomForestRegressor(n_estimators=300, random_state=42)
    model.fit(X, y)
    history = list(train.values)
    preds = []
    for _ in range(horizon):
        row = {"lag1": history[-1], "lag2": history[-2], "lag3": history[-3],
               "lag12": history[-SEASON], "roll3": np.mean(history[-3:])}
        p = float(model.predict(pd.DataFrame([row]))[0])
        preds.append(p)
        history.append(p)
    return np.array(preds)


MODELS = {
    "Naive": naive,
    "Seasonal naive": seasonal_naive,
    "Moving average (3)": moving_average,
    "Holt-Winters (additive)": lambda t, h: holt_winters(t, h, "add"),
    "Holt-Winters (multiplicative)": lambda t, h: holt_winters(t, h, "mul"),
    "SARIMA(1,1,1)(1,1,1,12)": sarima,
    "Random forest (lags)": rf_lags,
}


def evaluate(train: pd.Series, actual: pd.Series) -> pd.DataFrame:
    """Score every model on one holdout window."""
    rows = []
    for name, fn in MODELS.items():
        try:
            pred = fn(train, len(actual))
            row = {"model": name, **metrics(actual.values, pred)}
        except Exception as e:  # a model can fail to converge; recorded, not hidden
            row = {"model": name, "MAE": np.nan, "RMSE": np.nan, "MAPE": np.nan, "error": str(e)[:80]}
        rows.append(row)
    return pd.DataFrame(rows).sort_values("MAPE").reset_index(drop=True)


def forecast_best(train: pd.Series, actual: pd.Series, model_name: str) -> pd.Series:
    pred = MODELS[model_name](train, len(actual))
    return pd.Series(pred, index=actual.index, name=model_name)
