from __future__ import annotations

import numpy as np
import pandas as pd


class RatioEngine:
    """Calculates common financial ratios from normalized statements."""

    def calculate(self, statements: dict[str, pd.DataFrame], market_cap: float | None = None) -> dict[str, float | None]:
        latest = {name: _latest_metrics(frame) for name, frame in statements.items()}
        income = latest.get("income_statement", {})
        balance = latest.get("balance_sheet", {})
        cash = latest.get("cash_flow", {})

        revenue = _get(income, "Total Revenue")
        gross_profit = _get(income, "Gross Profit")
        operating_income = _get(income, "Operating Income")
        net_income = _get(income, "Net Income")
        ebit = _get(income, "EBIT")
        interest_expense = abs(_get(income, "Interest Expense") or 0)
        current_assets = _get(balance, "Current Assets")
        inventory = _get(balance, "Inventory")
        current_liabilities = _get(balance, "Current Liabilities")
        total_assets = _get(balance, "Total Assets")
        total_debt = _get(balance, "Total Debt") or _get(balance, "Long Term Debt")
        equity = _get(balance, "Stockholders Equity")
        operating_cash_flow = _get(cash, "Operating Cash Flow")
        capex = abs(_get(cash, "Capital Expenditure") or 0)
        free_cash_flow = _get(cash, "Free Cash Flow") or (
            None if operating_cash_flow is None else operating_cash_flow - capex
        )

        return {
            "current_ratio": _safe_div(current_assets, current_liabilities),
            "quick_ratio": _safe_div(None if current_assets is None else current_assets - (inventory or 0), current_liabilities),
            "debt_to_equity": _safe_div(total_debt, equity),
            "roe": _safe_div(net_income, equity),
            "roa": _safe_div(net_income, total_assets),
            "gross_margin": _safe_div(gross_profit, revenue),
            "operating_margin": _safe_div(operating_income, revenue),
            "net_margin": _safe_div(net_income, revenue),
            "asset_turnover": _safe_div(revenue, total_assets),
            "interest_coverage": _safe_div(ebit or operating_income, interest_expense),
            "free_cash_flow_yield": _safe_div(free_cash_flow, market_cap),
            "price_to_sales": _safe_div(market_cap, revenue),
            "price_to_book": _safe_div(market_cap, equity),
        }


def _latest_metrics(frame: pd.DataFrame) -> dict[str, float]:
    if frame.empty:
        return {}
    latest_period = sorted(frame["period"].astype(str).unique())[-1]
    latest = frame[frame["period"].astype(str) == latest_period]
    return {str(row.metric): float(row.value) for row in latest.itertuples(index=False)}


def _get(values: dict[str, float], key: str) -> float | None:
    value = values.get(key)
    return None if value is None or np.isnan(value) else float(value)


def _safe_div(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    return float(numerator / denominator)
