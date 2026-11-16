"""
Real Yahoo Finance news repository for INVEST IQ.

Fetches actual company news through the existing yfinance dependency.
No mock, synthetic, or hard-coded news is used.
"""

from __future__ import annotations

from typing import Any

import yfinance as yf


class YahooFinanceNewsRepository:
    """Fetch real recent company news from Yahoo Finance."""

    def __init__(self, max_items: int = 10) -> None:
        self._max_items = max_items

    def get_news_texts(self, symbol: str) -> list[str]:
        """
        Return real recent news text suitable for FinBERT.

        Each item combines the article title with its summary/description.
        Empty articles are ignored.
        """
        try:
            ticker = yf.Ticker(symbol)
            articles: Any = ticker.news
        except Exception:
            return []

        if not articles or not isinstance(articles, list):
            return []

        news_texts: list[str] = []

        for article in articles[: self._max_items]:
            if not isinstance(article, dict):
                continue
            content = (
                article.get("content")
                if isinstance(article.get("content"), dict)
                else article
            )

            title = str(content.get("title") or article.get("title") or "").strip()
            summary = str(
                content.get("summary")
                or content.get("description")
                or article.get("summary")
                or article.get("description")
                or ""
            ).strip()

            if title and summary:
                text = f"{title}. {summary}"
            elif title:
                text = title
            elif summary:
                text = summary
            else:
                continue

            news_texts.append(text)

        return news_texts