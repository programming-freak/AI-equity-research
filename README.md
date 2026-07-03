# AI Equity Research Platform

Professional equity analytics platform with Streamlit, FastAPI, yfinance data ingestion, valuation, forecasting, health scoring, news sentiment, SQLite persistence, and PDF memo generation.

## Run Locally

```bash
pip install -r requirements.txt
streamlit run frontend/app.py
```

The dashboard runs on `http://localhost:8501`. The Streamlit app runs analytics in-process, so it can be deployed directly to Streamlit Community Cloud.

## Streamlit Cloud Deployment

Use this entrypoint when creating the app:

```text
frontend/app.py
```

Keep `requirements.txt` in the repository root. The FastAPI backend remains available for API deployments, but it is not required for Streamlit Cloud.

## Key Modules

- `backend/`: FastAPI endpoints and orchestration service.
- `frontend/`: Bloomberg-style Streamlit dashboard.
- `pipelines/`: market data, SEC client, local persistence, ratio engine.
- `valuation/`: DCF, multiples, and financial health scoring.
- `forecasting/`: forecasting model comparison and bankruptcy risk.
- `agents/`: news sentiment and AI research assistant facade.
- `reports/`: investment memo and PDF export.
- `tests/`: deterministic unit tests for core analytics.
