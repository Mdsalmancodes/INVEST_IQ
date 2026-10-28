"""FinnhubProvider — market data and news provider adapter.

Integrates with Finnhub's REST API for quotes, company profiles, news, and symbol discovery.
Preserves rate limits, timeouts, and private credential safety on the server side.
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

import httpx

from src.application.market_data.provider import QuoteResult
from src.domain.market_data.exceptions import NoQuoteAvailableError
from src.domain.market_data.value_objects import Price, PriceDelta

logger = logging.getLogger(__name__)


def _float_to_price(value: float) -> Price:
    return Price(Decimal(str(value)))


class FinnhubProvider:
    """Finnhub provider adapter implementing quote, profile, search, and news capabilities."""

    BASE_URL = "https://finnhub.io/api/v1"

    def __init__(self, api_key: str = "", timeout_seconds: float = 10.0) -> None:
        self._api_key = api_key.strip()
        self._timeout_seconds = timeout_seconds

    @property
    def name(self) -> str:
        return "finnhub"

    @property
    def is_configured(self) -> bool:
        return bool(self._api_key)

    async def get_quote(self, symbol: str) -> QuoteResult:
        """Fetch real-time stock quote from Finnhub."""
        if not self.is_configured:
            raise NoQuoteAvailableError("Finnhub API key is not configured")

        clean_symbol = symbol.strip().upper()
        # Finnhub handles US symbols (AAPL) and global with exchange suffix
        url = f"{self.BASE_URL}/quote"
        params = {"symbol": clean_symbol, "token": self._api_key}

        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                resp = await client.get(url, params=params)
                if resp.status_code != 200:
                    raise NoQuoteAvailableError(
                        f"Finnhub quote request returned HTTP {resp.status_code} for {symbol}"
                    )
                data = resp.json()
        except Exception as exc:
            logger.warning("Finnhub get_quote error for %s: %s", symbol, exc)
            raise NoQuoteAvailableError(f"Failed to fetch Finnhub quote for {symbol}: {exc}") from exc

        current_price = data.get("c")
        if current_price is None or current_price == 0:
            raise NoQuoteAvailableError(f"Finnhub returned no quote data for {symbol}")

        previous_close = data.get("pc")
        open_price = data.get("o")
        high_price = data.get("h")
        low_price = data.get("l")
        daily_change = data.get("d")
        daily_change_pct = data.get("dp")

        timestamp = data.get("t")
        as_of = datetime.fromtimestamp(timestamp, tz=UTC) if timestamp else datetime.now(UTC)

        return QuoteResult(
            symbol=clean_symbol,
            price=_float_to_price(float(current_price)),
            previous_close=_float_to_price(float(previous_close)) if previous_close is not None else None,
            as_of=as_of,
            source=self.name,
            open_price=_float_to_price(float(open_price)) if open_price is not None else None,
            high_price=_float_to_price(float(high_price)) if high_price is not None else None,
            low_price=_float_to_price(float(low_price)) if low_price is not None else None,
            volume=None,
            daily_change=PriceDelta(Decimal(str(daily_change))) if daily_change is not None else None,
            daily_change_pct=Decimal(str(round(daily_change_pct, 4))) if daily_change_pct is not None else None,
            currency="USD",
        )

    async def get_company_profile(self, symbol: str) -> dict[str, Any] | None:
        """Fetch company profile (name, market cap, industry, weburl, logo)."""
        if not self.is_configured:
            return None

        url = f"{self.BASE_URL}/stock/profile2"
        params = {"symbol": symbol.strip().upper(), "token": self._api_key}

        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                resp = await client.get(url, params=params)
                if resp.status_code == 200:
                    data = resp.json()
                    if isinstance(data, dict) and data.get("name"):
                        return data
        except Exception as exc:
            logger.warning("Finnhub get_company_profile error for %s: %s", symbol, exc)
        return None

    async def search_symbols(self, query: str) -> list[dict[str, Any]]:
        """Search symbol discovery via Finnhub."""
        if not self.is_configured or not query.strip():
            return []

        url = f"{self.BASE_URL}/search"
        params = {"q": query.strip(), "token": self._api_key}

        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                resp = await client.get(url, params=params)
                if resp.status_code == 200:
                    data = resp.json()
                    results = data.get("result", [])
                    return [r for r in results if isinstance(r, dict)]
        except Exception as exc:
            logger.warning("Finnhub search_symbols error for %s: %s", query, exc)
        return []

    async def get_company_news(self, symbol: str, from_date: str, to_date: str) -> list[dict[str, Any]]:
        """Fetch company news articles for the symbol within date range."""
        if not self.is_configured:
            return []

        url = f"{self.BASE_URL}/company-news"
        params = {
            "symbol": symbol.strip().upper(),
            "from": from_date,
            "to": to_date,
            "token": self._api_key,
        }

        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                resp = await client.get(url, params=params)
                if resp.status_code == 200:
                    items = resp.json()
                    if isinstance(items, list):
                        return items
        except Exception as exc:
            logger.warning("Finnhub get_company_news error for %s: %s", symbol, exc)
        return []

    async def get_general_news(self, category: str = "general") -> list[dict[str, Any]]:
        """Fetch general financial market news."""
        if not self.is_configured:
            return []

        url = f"{self.BASE_URL}/news"
        params = {"category": category, "token": self._api_key}

        try:
            async with httpx.AsyncClient(timeout=self._timeout_seconds) as client:
                resp = await client.get(url, params=params)
                if resp.status_code == 200:
                    items = resp.json()
                    if isinstance(items, list):
                        return items
        except Exception as exc:
            logger.warning("Finnhub get_general_news error: %s", exc)
        return []
