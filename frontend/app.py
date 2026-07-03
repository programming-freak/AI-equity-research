from __future__ import annotations

import sys
from pathlib import Path

import plotly.express as px
import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.services import EquityResearchService


@st.cache_resource
def _get_service() -> EquityResearchService:
    return EquityResearchService()


@st.cache_data(ttl=3600, show_spinner=False)
def _load_analysis(ticker: str) -> tuple[dict, list[dict], list[dict[str, str]]]:
    service = _get_service()
    analysis = service.full_analysis(ticker)
    prices = service.prices(ticker).assign(Date=lambda frame: frame["Date"].astype(str)).to_dict(orient="records")
    news = service.news_sentiment(ticker)
    return analysis, prices, news

st.set_page_config(page_title="AI Equity Research", page_icon="chart_with_upwards_trend", layout="wide")

st.markdown(
    """
    <style>
    .stApp { background: #0f1720; color: #e5edf5; }
    [data-testid="stMetricValue"] { color: #f8fafc; }
    .block-container { padding-top: 1.5rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

left, right = st.columns([0.72, 0.28])
with left:
    st.title("AI Equity Research Platform")
with right:
    ticker = st.text_input("Ticker", value="AAPL", max_chars=10).upper()

if st.button("Run Analysis", type="primary", use_container_width=True):
    st.session_state["ticker"] = ticker

selected = st.session_state.get("ticker", ticker)

try:
    with st.spinner(f"Analyzing {selected}..."):
        analysis, prices, news = _load_analysis(selected)
except Exception as exc:
    st.error(f"Unable to run analysis: {exc}")
    st.stop()

profile = analysis["profile"]
ratios = analysis["ratios"]
health = analysis["health_score"]

st.subheader(f"{profile['name']} ({profile['ticker']})")
st.caption(f"{profile.get('sector') or 'Sector N/A'} | {profile.get('industry') or 'Industry N/A'}")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Market Cap", f"${(profile.get('market_cap') or 0) / 1e9:,.1f}B")
m2.metric("Health Score", f"{health['score']:.1f}/100")
m3.metric("Bankruptcy Risk", f"{analysis['bankruptcy_probability'] * 100:.1f}%")
base_case = next(row for row in analysis["valuation"] if row["scenario"] == "base")
m4.metric("Base Target", f"${base_case['intrinsic_value_per_share']:,.2f}")

price_frame = pd.DataFrame(prices)
if not price_frame.empty and "Close" in price_frame:
    fig = px.line(price_frame, x="Date", y="Close", title="Historical Close Price")
    fig.update_layout(template="plotly_dark", height=380, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)

col_a, col_b = st.columns([0.55, 0.45])
with col_a:
    st.subheader("Valuation Scenarios")
    st.dataframe(pd.DataFrame(analysis["valuation"]), use_container_width=True, hide_index=True)

with col_b:
    st.subheader("Financial Ratios")
    ratio_frame = pd.DataFrame(
        [{"ratio": key.replace("_", " ").title(), "value": value} for key, value in ratios.items()]
    )
    st.dataframe(ratio_frame, use_container_width=True, hide_index=True)

st.subheader("News Sentiment")
if news:
    st.dataframe(pd.DataFrame(news), use_container_width=True, hide_index=True)
else:
    st.info("No news returned for this ticker.")
