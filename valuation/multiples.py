from __future__ import annotations


class MultiplesValuationEngine:
    """Applies market multiples to company fundamentals."""

    def value(self, fundamentals: dict[str, float | None], multiples: dict[str, float]) -> dict[str, float | None]:
        ebitda = fundamentals.get("ebitda")
        earnings = fundamentals.get("net_income")
        revenue = fundamentals.get("revenue")
        shares = fundamentals.get("shares_outstanding")
        net_debt = fundamentals.get("net_debt") or 0

        ev_ebitda_equity = None if ebitda is None else ebitda * multiples.get("ev_ebitda", 0) - net_debt
        pe_equity = None if earnings is None else earnings * multiples.get("pe", 0)
        ps_equity = None if revenue is None else revenue * multiples.get("price_sales", 0)
        values = {
            "ev_ebitda_value_per_share": _per_share(ev_ebitda_equity, shares),
            "pe_value_per_share": _per_share(pe_equity, shares),
            "price_sales_value_per_share": _per_share(ps_equity, shares),
        }
        valid = [value for value in values.values() if value is not None]
        values["blended_value_per_share"] = None if not valid else round(sum(valid) / len(valid), 2)
        return values


def _per_share(equity_value: float | None, shares: float | None) -> float | None:
    if equity_value is None or shares in (None, 0):
        return None
    return round(equity_value / shares, 2)
