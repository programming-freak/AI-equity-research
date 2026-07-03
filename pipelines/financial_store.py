from __future__ import annotations

from database.db import get_connection
from models.schemas import CompanyProfile
from pipelines.market_data import FinancialStatements


class FinancialStore:
    """Persists company profile and normalized statements in SQLite."""

    def save_profile(self, profile: CompanyProfile) -> None:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO company_profiles
                (ticker, name, sector, industry, market_cap, currency, website, summary)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    profile.ticker,
                    profile.name,
                    profile.sector,
                    profile.industry,
                    profile.market_cap,
                    profile.currency,
                    profile.website,
                    profile.summary,
                ),
            )

    def save_statements(self, ticker: str, statements: FinancialStatements) -> None:
        for statement_type, frame in {
            "income_statement": statements.income_statement,
            "balance_sheet": statements.balance_sheet,
            "cash_flow": statements.cash_flow,
        }.items():
            if frame.empty:
                continue
            rows = [
                (ticker.upper(), statement_type, row.period, row.metric, float(row.value))
                for row in frame.itertuples(index=False)
            ]
            with get_connection() as connection:
                connection.executemany(
                    """
                    INSERT OR REPLACE INTO financial_statements
                    (ticker, statement_type, period, metric, value)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    rows,
                )
