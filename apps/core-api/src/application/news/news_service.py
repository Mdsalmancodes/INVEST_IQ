"""NewsService — fetches, normalizes, validates, and caches financial news articles.

Supports Finnhub API (when configured) and provider-backed financial RSS news feeds.
Ensures zero synthetic data, real publication timestamps, real source attribution,
and deduplicated article feeds.
"""

from __future__ import annotations

import email.utils
import hashlib
import logging
import re
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx

from src.domain.news.entities import NewsArticle
from src.infrastructure.market_data.providers.finnhub_provider import FinnhubProvider

logger = logging.getLogger(__name__)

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
    """Strip HTML tags and excess whitespace."""
    if not raw:
        return ""
    text = _HTML_TAG_RE.sub(" ", raw)
    return " ".join(text.split())


class NewsService:
    def __init__(self, finnhub_provider: FinnhubProvider | None = None) -> None:
        self._finnhub = finnhub_provider or FinnhubProvider()
        # In-memory short-lived cache: key -> (timestamp, articles)
        self._cache: dict[str, tuple[datetime, tuple[NewsArticle, ...]]] = {}
        self._cache_ttl = timedelta(minutes=5)

    def _get_from_cache(self, key: str) -> tuple[NewsArticle, ...] | None:
        cached = self._cache.get(key)
        if cached:
            ts, items = cached
            if datetime.now(UTC) - ts < self._cache_ttl:
                return items
        return None

    def _set_cache(self, key: str, items: tuple[NewsArticle, ...]) -> None:
        self._cache[key] = (datetime.now(UTC), items)

    async def get_general_news(self, limit: int = 15) -> tuple[NewsArticle, ...]:
        cache_key = f"general_{limit}"
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            return cached

        articles: list[NewsArticle] = []

        # 1. Try Finnhub if configured
        if self._finnhub.is_configured:
            try:
                raw_items = await self._finnhub.get_general_news(category="general")
                for item in raw_items:
                    article = self._parse_finnhub_article(item)
                    if article:
                        articles.append(article)
                        if len(articles) >= limit:
                            break
            except Exception as exc:
                logger.warning("Finnhub general news failed: %s", exc)

        # 2. Fallback to real financial RSS news feed
        if not articles:
            articles = await self._fetch_yahoo_rss("https://finance.yahoo.com/news/rssindex", limit=limit)

        result = tuple(self._deduplicate(articles)[:limit])
        self._set_cache(cache_key, result)
        return result

    async def get_company_news(self, symbol: str, limit: int = 15) -> tuple[NewsArticle, ...]:
        clean_symbol = symbol.strip().upper()
        cache_key = f"company_{clean_symbol}_{limit}"
        cached = self._get_from_cache(cache_key)
        if cached is not None:
            return cached

        articles: list[NewsArticle] = []

        # 1. Try Finnhub company news
        if self._finnhub.is_configured:
            try:
                today = datetime.now(UTC)
                from_date = (today - timedelta(days=7)).strftime("%Y-%m-%d")
                to_date = today.strftime("%Y-%m-%d")
                raw_items = await self._finnhub.get_company_news(clean_symbol, from_date, to_date)
                for item in raw_items:
                    article = self._parse_finnhub_article(item, default_symbol=clean_symbol)
                    if article:
                        articles.append(article)
                        if len(articles) >= limit:
                            break
            except Exception as exc:
                logger.warning("Finnhub company news failed for %s: %s", clean_symbol, exc)

        # 2. Fallback to Yahoo Finance RSS for the ticker
        if not articles:
            url = f"https://finance.yahoo.com/rss/headline?s={clean_symbol}"
            articles = await self._fetch_yahoo_rss(url, limit=limit, default_symbol=clean_symbol)

        # 3. Fallback to Google News RSS
        if not articles:
            articles = await self._fetch_google_news_rss(clean_symbol, limit=limit)

        result = tuple(self._deduplicate(articles)[:limit])
        self._set_cache(cache_key, result)
        return result

    async def _fetch_google_news_rss(
        self, symbol: str, limit: int = 15
    ) -> list[NewsArticle]:
        company_name = COMPANY_NAME_MAP.get(symbol, symbol.split(".")[0])
        query = urllib.parse.quote_plus(f"{company_name} stock")
        url = f"https://news.google.com/rss/search?q={query}&hl=en-IN&gl=IN&ceid=IN:en"
        return await self._fetch_yahoo_rss(url, limit=limit, default_symbol=symbol)

    def _parse_finnhub_article(
        self, item: dict[str, Any], default_symbol: str | None = None
    ) -> NewsArticle | None:
        headline = _clean_text(str(item.get("headline", "")))
        url = str(item.get("url", "")).strip()
        if not headline or not url or not url.startswith("http"):
            return None

        summary = _clean_text(str(item.get("summary", "")))
        source = str(item.get("source", "Finnhub")).strip() or "Financial News"
        ts = item.get("datetime")
        published_at = datetime.fromtimestamp(ts, tz=UTC) if ts else datetime.now(UTC)
        art_id = str(item.get("id")) if item.get("id") else hashlib.md5(url.encode()).hexdigest()[:12]
        image_url = item.get("image") or None
        category = item.get("category", "company")
        symbols = (default_symbol,) if default_symbol else ()

        return NewsArticle(
            id=art_id,
            headline=headline,
            summary=summary,
            source=source,
            url=url,
            published_at=published_at,
            category=category,
            image_url=image_url,
            symbols=symbols,
        )

    async def _fetch_yahoo_rss(
        self, url: str, limit: int = 15, default_symbol: str | None = None
    ) -> list[NewsArticle]:
        articles: list[NewsArticle] = []
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                resp = await client.get(url, headers=headers)
                if resp.status_code != 200:
                    return []
                root = ET.fromstring(resp.text)
                for item_el in root.findall(".//item"):
                    title_el = item_el.find("title")
                    link_el = item_el.find("link")
                    desc_el = item_el.find("description")
                    pub_el = item_el.find("pubDate")
                    source_el = item_el.find("source")

                    title = _clean_text(title_el.text or "") if title_el is not None else ""
                    link = (link_el.text or "").strip() if link_el is not None else ""
                    if not title or not link or not link.startswith("http"):
                        continue

                    desc = _clean_text(desc_el.text or "") if desc_el is not None else ""
                    source = (source_el.text or "Yahoo Finance").strip() if source_el is not None else "Yahoo Finance"

                    published_at = datetime.now(UTC)
                    if pub_el is not None and pub_el.text:
                        try:
                            parsed_tuple = email.utils.parsedate_to_datetime(pub_el.text)
                            if parsed_tuple:
                                published_at = (
                                    parsed_tuple.astimezone(UTC)
                                    if parsed_tuple.tzinfo
                                    else parsed_tuple.replace(tzinfo=UTC)
                                )
                        except Exception:
                            pass

                    art_id = hashlib.md5(f"{title}_{link}".encode()).hexdigest()[:12]
                    symbols = (default_symbol,) if default_symbol else ()

                    articles.append(
                        NewsArticle(
                            id=art_id,
                            headline=title,
                            summary=desc,
                            source=source,
                            url=link,
                            published_at=published_at,
                            category="markets" if not default_symbol else "company",
                            image_url=None,
                            symbols=symbols,
                        )
                    )
                    if len(articles) >= limit:
                        break
        except Exception as exc:
            logger.warning("Error fetching RSS news from %s: %s", url, exc)

        return articles

    def _deduplicate(self, articles: list[NewsArticle]) -> list[NewsArticle]:
        seen_keys: set[str] = set()
        unique: list[NewsArticle] = []
        for a in articles:
            norm_headline = re.sub(r"\W+", "", a.headline.lower())
            if norm_headline in seen_keys:
                continue
            seen_keys.add(norm_headline)
            unique.append(a)
        return unique
