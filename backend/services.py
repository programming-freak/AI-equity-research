from __future__ import annotations

import pandas as pd

from agents.news import NewsSentimentAnalyzer
from database.db import initialize_database
from forecasting.bankruptcy import BankruptcyPredictor
from models.schemas import CompanyProfile
from pipelines.financial_store import FinancialStore
from pipelines.market_data import MarketDataClient
from pipelines.ratios import RatioEngine
from valuation.dcf import DCFInputs, DCFValuationEngine
from valuation.health_score import HealthScoreEngine


class EquityResearchService:
    """Coordinates market data, analytics, valuation, and persistence."""

    def __init__(self) -> None:
        initialize_database()
        self.market_data = MarketDataClient()
        self.store = FinancialStore()
        self.ratios = RatioEngine()
        self.health = HealthScoreEngine()
        self.dcf = DCFValuationEngine()
        self.bankruptcy = BankruptcyPredictor()
        self.news = NewsSentimentAnalyzer()

    def company_profile(self, ticker: str) -> CompanyProfile:
        profile = self.market_data.get_profile(ticker)
        self.store.save_profile(profile)
        return profile

    def full_analysis(self, ticker: str) -> dict:
        profile = self.company_profile(ticker)
        statements = self.market_data.get_financial_statements(ticker)
        self.store.save_statements(profile.ticker, statements)
        statement_map = {
            "income_statement": statements.income_statement,
            "balance_sheet": statements.balance_sheet,
            "cash_flow": statements.cash_flow,
        }
        ratios = self.ratios.calculate(statement_map, profile.market_cap)
        health = self.health.score(ratios)
        info = self._ticker_info(profile.ticker)
        dcf_inputs = DCFInputs(
            free_cash_flow=_latest_metric(statements.cash_flow, "Free Cash Flow")
            or _latest_metric(statements.cash_flow, "Operating Cash Flow")
            or 1.0,
            shares_outstanding=float(info.get("sharesOutstanding") or 1),
            net_debt=float(info.get("totalDebt") or 0) - float(info.get("totalCash") or 0),
            current_price=_to_float(info.get("currentPrice")),
        )
        valuation = self.dcf.value(dcf_inputs)
        return {
            "profile": profile.model_dump(),
            "ratios": ratios,
            "health_score": health,
            "bankruptcy_probability": self.bankruptcy.predict_probability(ratios),
            "valuation": valuation,
        }

    def prices(self, ticker: str, period: str = "5y") -> pd.DataFrame:
        return self.market_data.get_prices(ticker, period)

    def news_sentiment(self, ticker: str) -> list[dict[str, str]]:
        return self.news.analyze(ticker)

    def _ticker_info(self, ticker: str) -> dict:
        try:
            return self.market_data.get_info(ticker)
        except Exception:
            return {}


def _latest_metric(frame: pd.DataFrame, metric: str) -> float | None:
    if frame.empty:
        return None
    rows = frame[frame["metric"] == metric].sort_values("period")
    if rows.empty:
        return None
    return float(rows.iloc[-1]["value"])


def _to_float(value: object) -> float | None:
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None
