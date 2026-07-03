from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas


class InvestmentMemoGenerator:
    """Builds investment memo content and exports a PDF."""

    def build(self, ticker: str, profile: dict, ratios: dict, valuation: list[dict], health_score: float) -> dict[str, str]:
        recommendation = "Buy" if health_score >= 70 else "Hold" if health_score >= 45 else "Sell"
        target = next((row["intrinsic_value_per_share"] for row in valuation if row["scenario"] == "base"), None)
        return {
            "Executive Summary": f"{ticker.upper()} receives a {recommendation} recommendation with a financial health score of {health_score:.1f}.",
            "Business Overview": profile.get("summary") or f"{profile.get('name', ticker)} operates in {profile.get('sector', 'an unspecified sector')}.",
            "Financial Analysis": f"Key ratios include net margin {ratios.get('net_margin')} and ROE {ratios.get('roe')}.",
            "Valuation": f"Base-case target price is {target}. Scenario outputs: {valuation}.",
            "Risks": "Monitor leverage, margin compression, cyclicality, execution risk, and valuation multiple contraction.",
            "Recommendation": recommendation,
            "Target Price": str(target),
            "Investment Thesis": "The thesis depends on durable cash generation, balance sheet quality, and valuation support.",
        }

    def export_pdf(self, memo: dict[str, str], output_path: str | Path) -> Path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        pdf = canvas.Canvas(str(path), pagesize=LETTER)
        width, height = LETTER
        y = height - 50
        pdf.setFont("Helvetica-Bold", 16)
        pdf.drawString(50, y, "AI Equity Research Memo")
        y -= 35
        pdf.setFont("Helvetica", 10)
        for title, body in memo.items():
            if y < 90:
                pdf.showPage()
                y = height - 50
                pdf.setFont("Helvetica", 10)
            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(50, y, title)
            y -= 16
            pdf.setFont("Helvetica", 10)
            for line in _wrap(body, 95):
                pdf.drawString(50, y, line)
                y -= 13
            y -= 10
        pdf.save()
        return path


def _wrap(text: str, width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        if sum(len(item) + 1 for item in current) + len(word) > width:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return lines
