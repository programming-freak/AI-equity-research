from __future__ import annotations


class BankruptcyPredictor:
    """Lightweight Altman-style risk approximation until trained data is supplied."""

    def predict_probability(self, ratios: dict[str, float | None]) -> float:
        current_ratio = ratios.get("current_ratio") or 1.0
        debt_to_equity = ratios.get("debt_to_equity") or 1.0
        roa = ratios.get("roa") or 0.0
        interest_coverage = ratios.get("interest_coverage") or 1.0
        risk = 0.45
        risk += max(0, 1.2 - current_ratio) * 0.18
        risk += max(0, debt_to_equity - 1.5) * 0.12
        risk += max(0, 0.04 - roa) * 2.2
        risk += max(0, 2.0 - interest_coverage) * 0.08
        return round(max(0.01, min(0.95, risk)), 4)
