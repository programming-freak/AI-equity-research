from __future__ import annotations

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_percentage_error
from sklearn.model_selection import train_test_split

try:
    from xgboost import XGBRegressor
except Exception:  # pragma: no cover
    XGBRegressor = None


class FinancialForecaster:
    """Compares forecasting models and predicts future financial metrics."""

    def forecast(self, series: pd.Series, periods: int = 3) -> dict[str, object]:
        clean = series.dropna().astype(float).reset_index(drop=True)
        if len(clean) < 4:
            raise ValueError("At least four observations are required for forecasting")

        x = pd.DataFrame({"t": range(len(clean))})
        y = clean
        x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.3, shuffle=False)
        candidates = {
            "linear_regression": LinearRegression(),
            "random_forest": RandomForestRegressor(n_estimators=200, random_state=42),
        }
        if XGBRegressor is not None:
            candidates["xgboost"] = XGBRegressor(n_estimators=100, random_state=42, objective="reg:squarederror")

        fitted = {}
        scores = {}
        for name, model in candidates.items():
            model.fit(x_train, y_train)
            predictions = model.predict(x_test)
            scores[name] = float(mean_absolute_percentage_error(y_test, predictions))
            fitted[name] = model

        best_name = min(scores, key=scores.get)
        future_x = pd.DataFrame({"t": range(len(clean), len(clean) + periods)})
        future = fitted[best_name].predict(future_x)
        return {
            "best_model": best_name,
            "mape": scores,
            "forecast": [float(value) for value in future],
        }
