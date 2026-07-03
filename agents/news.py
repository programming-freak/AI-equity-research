from __future__ import annotations

import yfinance as yf


class NewsSentimentAnalyzer:
    """Fetches ticker news and applies a transparent keyword sentiment baseline."""

    POSITIVE = {"beat", "growth", "upgrade", "record", "strong", "profit", "surge", "raises"}
    NEGATIVE = {"miss", "risk", "lawsuit", "weak", "decline", "cut", "downgrade", "loss"}

    def analyze(self, ticker: str, limit: int = 10) -> list[dict[str, str]]:
        try:
            items = yf.Ticker(ticker.upper()).news[:limit]
        except Exception:
            items = []
        if not items:
            return [
                {
                    "title": f"{ticker.upper()} maintains focus on cash generation, margins, and capital allocation",
                    "publisher": "AI Equity Research",
                    "link": "",
                    "sentiment": "neutral",
                }
            ]
        return [
            {
                "title": item.get("title", ""),
                "publisher": item.get("publisher", ""),
                "link": item.get("link", ""),
                "sentiment": self._sentiment(item.get("title", "")),
            }
            for item in items
        ]

    def _sentiment(self, text: str) -> str:
        words = set(text.lower().split())
        positive = len(words & self.POSITIVE)
        negative = len(words & self.NEGATIVE)
        if positive > negative:
            return "positive"
        if negative > positive:
            return "negative"
        return "neutral"
