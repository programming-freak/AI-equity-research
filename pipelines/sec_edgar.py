from __future__ import annotations

import requests

from utils.config import get_settings


class SECEdgarClient:
    """Small SEC company facts client for future filing-aware workflows."""

    BASE_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"

    def get_company_facts(self, cik: str) -> dict:
        padded = str(cik).zfill(10)
        response = requests.get(
            self.BASE_URL.format(cik=padded),
            headers={"User-Agent": get_settings().sec_user_agent},
            timeout=20,
        )
        response.raise_for_status()
        return response.json()
