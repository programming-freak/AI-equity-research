from __future__ import annotations


class HealthScoreEngine:
    """Combines ratio groups into a 0-100 financial health score."""

    def score(self, ratios: dict[str, float | None]) -> dict[str, float]:
        components = {
            "liquidity": _bounded(ratios.get("current_ratio"), 0.8, 2.5),
            "profitability": _bounded(ratios.get("net_margin"), 0.0, 0.25),
            "leverage": 100 - _bounded(ratios.get("debt_to_equity"), 0.2, 2.5),
            "cash_generation": _bounded(ratios.get("free_cash_flow_yield"), 0.0, 0.08),
            "efficiency": _bounded(ratios.get("asset_turnover"), 0.2, 1.5),
        }
        weights = {
            "liquidity": 0.15,
            "profitability": 0.30,
            "leverage": 0.20,
            "cash_generation": 0.25,
            "efficiency": 0.10,
        }
        total = sum(components[key] * weight for key, weight in weights.items())
        return {"score": round(total, 2), **{key: round(value, 2) for key, value in components.items()}}


def _bounded(value: float | None, weak: float, strong: float) -> float:
    if value is None:
        return 50.0
    if strong == weak:
        return 50.0
    return max(0.0, min(100.0, ((value - weak) / (strong - weak)) * 100))
