from pydantic import BaseModel, Field


class CompanyProfile(BaseModel):
    ticker: str
    name: str
    sector: str | None = None
    industry: str | None = None
    market_cap: float | None = None
    currency: str | None = None
    website: str | None = None
    summary: str | None = None


class RatioSnapshot(BaseModel):
    ticker: str
    ratios: dict[str, float | None]


class ValuationScenario(BaseModel):
    scenario: str
    equity_value: float
    intrinsic_value_per_share: float
    upside_downside_pct: float | None = None


class ForecastPoint(BaseModel):
    period: str
    metric: str
    prediction: float


class HealthScore(BaseModel):
    ticker: str
    score: float = Field(ge=0, le=100)
    components: dict[str, float]


class InvestmentMemo(BaseModel):
    ticker: str
    recommendation: str
    target_price: float | None
    sections: dict[str, str]
