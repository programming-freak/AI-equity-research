from pathlib import Path
import sqlite3


DB_PATH = Path("database/equity_research.db")


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS company_profiles (
                ticker TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                sector TEXT,
                industry TEXT,
                market_cap REAL,
                currency TEXT,
                website TEXT,
                summary TEXT,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS financial_statements (
                ticker TEXT NOT NULL,
                statement_type TEXT NOT NULL,
                period TEXT NOT NULL,
                metric TEXT NOT NULL,
                value REAL,
                PRIMARY KEY (ticker, statement_type, period, metric)
            );
            """
        )
