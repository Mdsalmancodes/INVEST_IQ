"""
Real financial news repository for INVEST IQ.

Fetches canonical cached company news headlines from core-api's NewsService
first so Recommendation / DecisionEngine and the detailed FinBERT Sentiment
panel always evaluate the exact same timestamped article snapshot. Falls back
to yfinance / Google News RSS only if core-api is unreachable.
"""

from __future__ import annotations

import re
import urllib.parse
import xml.etree.ElementTree as ET
from typing import Any

import httpx
import yfinance as yf

from src.config import get_settings

_HTML_TAG_RE = re.compile(r"<[^>]+>")

COMPANY_NAME_MAP: dict[str, str] = {
    "RELIANCE.NS": "Reliance Industries",
    "RELIANCE.BO": "Reliance Industries",
    "RELIANCE": "Reliance Industries",
    "TCS.NS": "Tata Consultancy Services",
    "TCS.BO": "Tata Consultancy Services",
    "TCS": "Tata Consultancy Services",
    "INFY.NS": "Infosys",
    "INFY.BO": "Infosys",
    "INFY": "Infosys",
    "HDFCBANK.NS": "HDFC Bank",
    "HDFCBANK.BO": "HDFC Bank",
    "HDFCBANK": "HDFC Bank",
    "ICICIBANK.NS": "ICICI Bank",
    "ICICIBANK.BO": "ICICI Bank",
    "ICICIBANK": "ICICI Bank",
    "AAPL": "Apple",
    "MSFT": "Microsoft",
    "GOOGL": "Alphabet Google",
    "AMZN": "Amazon",
    "NVDA": "Nvidia",
    "TSLA": "Tesla",
}


def _clean_text(raw: str) -> str:
    if not raw:
        return ""
    text = _HTML_TAG_RE.sub(" ", raw)
    return " ".join(text.split())


class YahooFinanceNewsRepository:
    """Fetch canonical recent company headlines matching core-api's NewsService."""

    def __init__(self, max_items: int = 10) -> None:
        self._max_items = max_items

    def get_news_texts(self, symbol: str) -> list[str]:
        """Return canonical recent news headlines suitable for FinBERT."""
        clean_symbol = symbol.strip().upper()

        # 1. Primary canonical source: core-api's cached NewsService (exact same snapshot as UI FinBERT panel)
        try:
            settings = get_settings()
            base_url = settings.core_api_base_url.rstrip("/")
            url = f"{base_url}/api/v1/news/{urllib.parse.quote(clean_symbol)}?limit={self._max_items}"
            with httpx.Client(timeout=8.0) as client:
                resp = client.get(url)
                if resp.status_code == 200:
                    payload = resp.json()
                    items = payload.get("items", []) if isinstance(payload, dict) else []
                    headlines = [
                        str(item.get("headline", "")).strip()
                        for item in items
                        if isinstance(item, dict) and str(item.get("headline", "")).strip()
                    ]
                    if headlines:
                        return headlines[: self._max_items]
        except Exception:
            pass

        news_texts: list[str] = []

        # 2. Fallback: yfinance Ticker news
        try:
            ticker = yf.Ticker(clean_symbol)
            articles: Any = ticker.news
            if articles and isinstance(articles, list):
                for article in articles[: self._max_items]:
                    if not isinstance(article, dict):
                        continue
                    content = (
                        article.get("content")
                        if isinstance(article.get("content"), dict)
                        else article
                    )
                    title = str(content.get("title") or article.get("title") or "").strip()
                    if title:
                        news_texts.append(title)
        except Exception:
            pass

        if news_texts:
            return news_texts[: self._max_items]

        # 3. Fallback: Google News RSS (clean headlines only)
        try:
            company_name = COMPANY_NAME_MAP.get(clean_symbol, clean_symbol.split(".")[0])
            query = f"{company_name} stock"
            encoded_query = urllib.parse.quote_plus(query)
            url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-IN&gl=IN&ceid=IN:en"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            with httpx.Client(timeout=8.0, follow_redirects=True) as client:
                resp = client.get(url, headers=headers)
                if resp.status_code == 200:
                    root = ET.fromstring(resp.text)
                    for item_el in root.findall(".//item")[: self._max_items]:
                        title_el = item_el.find("title")
                        title = _clean_text(title_el.text or "") if title_el is not None else ""
                        if title:
                            news_texts.append(title)
        except Exception:
            pass

        return news_texts[: self._max_items]
