from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.services import EquityResearchService
from utils.logging import configure_logging

configure_logging()

app = FastAPI(
    title="AI Equity Research Platform",
    version="0.1.0",
    description="Professional equity analytics, valuation, forecasting, and AI research API.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

service = EquityResearchService()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/companies/{ticker}")
def company_profile(ticker: str) -> dict:
    try:
        return service.company_profile(ticker).model_dump()
    except Exception as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/analysis/{ticker}")
def company_analysis(ticker: str) -> dict:
    try:
        return service.full_analysis(ticker)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/prices/{ticker}")
def prices(ticker: str, period: str = Query(default="5y")) -> list[dict]:
    try:
        frame = service.prices(ticker, period)
        return frame.assign(Date=frame["Date"].astype(str)).to_dict(orient="records")
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/news/{ticker}")
def news(ticker: str) -> list[dict[str, str]]:
    try:
        return service.news_sentiment(ticker)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
