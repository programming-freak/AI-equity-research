import pandas as pd

from forecasting.bankruptcy import BankruptcyPredictor
from forecasting.forecaster import FinancialForecaster
from pipelines.ratios import RatioEngine
from valuation.dcf import DCFInputs, DCFValuationEngine
from valuation.health_score import HealthScoreEngine


def test_ratio_engine_calculates_core_ratios() -> None:
    statements = {
        "income_statement": pd.DataFrame(
            [
                {"metric": "Total Revenue", "period": "2024", "value": 1000},
                {"metric": "Gross Profit", "period": "2024", "value": 500},
                {"metric": "Operating Income", "period": "2024", "value": 250},
                {"metric": "Net Income", "period": "2024", "value": 150},
                {"metric": "EBIT", "period": "2024", "value": 240},
                {"metric": "Interest Expense", "period": "2024", "value": -30},
            ]
        ),
        "balance_sheet": pd.DataFrame(
            [
                {"metric": "Current Assets", "period": "2024", "value": 600},
                {"metric": "Inventory", "period": "2024", "value": 100},
                {"metric": "Current Liabilities", "period": "2024", "value": 300},
                {"metric": "Total Assets", "period": "2024", "value": 2000},
                {"metric": "Total Debt", "period": "2024", "value": 500},
                {"metric": "Stockholders Equity", "period": "2024", "value": 1000},
            ]
        ),
        "cash_flow": pd.DataFrame(
            [
                {"metric": "Operating Cash Flow", "period": "2024", "value": 220},
                {"metric": "Capital Expenditure", "period": "2024", "value": -80},
            ]
        ),
    }

    ratios = RatioEngine().calculate(statements, market_cap=3000)

    assert ratios["current_ratio"] == 2
    assert ratios["quick_ratio"] == 5 / 3
    assert ratios["gross_margin"] == 0.5
    assert ratios["interest_coverage"] == 8


def test_health_score_bounds_output() -> None:
    result = HealthScoreEngine().score(
        {
            "current_ratio": 2.0,
            "net_margin": 0.18,
            "debt_to_equity": 0.4,
            "free_cash_flow_yield": 0.05,
            "asset_turnover": 0.9,
        }
    )

    assert 0 <= result["score"] <= 100


def test_dcf_returns_three_scenarios() -> None:
    valuation = DCFValuationEngine().value(
        DCFInputs(free_cash_flow=1_000_000, shares_outstanding=100_000, current_price=80)
    )

    assert [row["scenario"] for row in valuation] == ["bear", "base", "bull"]
    assert valuation[1]["intrinsic_value_per_share"] > 0


def test_bankruptcy_probability_is_bounded() -> None:
    probability = BankruptcyPredictor().predict_probability(
        {"current_ratio": 1.5, "debt_to_equity": 0.8, "roa": 0.06, "interest_coverage": 5}
    )

    assert 0.01 <= probability <= 0.95


def test_forecaster_returns_best_model_and_predictions() -> None:
    result = FinancialForecaster().forecast(pd.Series([100, 110, 125, 140, 155, 170]), periods=2)

    assert result["best_model"] in result["mape"]
    assert len(result["forecast"]) == 2
