from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DCFInputs:
    free_cash_flow: float
    shares_outstanding: float
    net_debt: float = 0.0
    projection_years: int = 5
    discount_rate: float = 0.10
    terminal_growth_rate: float = 0.025
    fcf_growth_rate: float = 0.06
    current_price: float | None = None


class DCFValuationEngine:
    """Runs simple multi-scenario discounted cash-flow valuation."""

    SCENARIOS = {
        "bear": {"growth_spread": -0.03, "discount_spread": 0.02},
        "base": {"growth_spread": 0.0, "discount_spread": 0.0},
        "bull": {"growth_spread": 0.03, "discount_spread": -0.01},
    }

    def value(self, inputs: DCFInputs) -> list[dict[str, float | str | None]]:
        return [self._value_scenario(name, inputs, spreads) for name, spreads in self.SCENARIOS.items()]

    def _value_scenario(self, scenario: str, inputs: DCFInputs, spreads: dict[str, float]) -> dict[str, float | str | None]:
        growth = max(-0.05, inputs.fcf_growth_rate + spreads["growth_spread"])
        discount_rate = max(inputs.terminal_growth_rate + 0.01, inputs.discount_rate + spreads["discount_spread"])
        cash_flows = [inputs.free_cash_flow * ((1 + growth) ** year) for year in range(1, inputs.projection_years + 1)]
        present_value = sum(cf / ((1 + discount_rate) ** year) for year, cf in enumerate(cash_flows, start=1))
        terminal_cash_flow = cash_flows[-1] * (1 + inputs.terminal_growth_rate)
        terminal_value = terminal_cash_flow / (discount_rate - inputs.terminal_growth_rate)
        enterprise_value = present_value + terminal_value / ((1 + discount_rate) ** inputs.projection_years)
        equity_value = enterprise_value - inputs.net_debt
        per_share = equity_value / inputs.shares_outstanding
        upside = None if inputs.current_price in (None, 0) else (per_share / inputs.current_price - 1) * 100
        return {
            "scenario": scenario,
            "equity_value": round(equity_value, 2),
            "intrinsic_value_per_share": round(per_share, 2),
            "upside_downside_pct": None if upside is None else round(upside, 2),
        }
