"""Official NSE company identity resolver for symbols outside STOCK_UNIVERSE.

Safety rules:
- Checks the curated STOCK_UNIVERSE first.
- Never accepts placeholder names such as ``"<SYMBOL> Stock"`` or bare tickers.
- Verifies exact canonical ``.NS`` symbol, NSE exchange (``NSI`` / ``NSE``), and
  equity quote type via Yahoo Finance with bounded exponential-backoff retries.
- Fails closed (returns ``None``) when official identity cannot be verified so
  onboarding never persists fabricated or unverified company records.
"""

from __future__ import annotations

import asyncio
import re
from dataclasses import dataclass
from typing import Any

import httpx
import yfinance as yf
from observability import get_logger

from src.infrastructure.market_data.stock_universe import lookup_stock

logger = get_logger(__name__)

_NSE_SYMBOL_RE = re.compile(r"^[A-Z0-9&_-]{1,20}\.NS$")
_YAHOO_SEARCH_URL = "https://query2.finance.yahoo.com/v1/finance/search"
_USER_AGENT = "INVEST-IQ-IdentityResolver/1.0 (https://github.com/Mdsalmancodes/INVEST_IQ)"
_RETRYABLE_HTTP_STATUSES = frozenset({429, 500, 502, 503, 504})
_MAX_ATTEMPTS = 3
_RETRY_BASE_DELAY = 0.5


@dataclass(frozen=True, slots=True)
class ResolvedStockIdentity:
    symbol: str
    name: str
    exchange: str
    currency: str
    source: str


def is_placeholder_company_name(symbol: str, name: str | None) -> bool:
    """Return True if ``name`` is missing or a synthetic placeholder like ``'FOO.NS Stock'``."""
    if name is None:
        return True
    clean_name = name.strip()
    if not clean_name:
        return True
    upper_name = clean_name.upper()
    canonical = symbol.strip().upper()
    base = canonical.replace(".NS", "").replace(".BO", "")
    placeholders = {
        canonical,
        base,
        f"{canonical} STOCK",
        f"{base} STOCK",
        f"{canonical} EQUITY",
        f"{base} EQUITY",
    }
    return upper_name in placeholders


def _is_valid_nse_equity_symbol(symbol: str) -> bool:
    return bool(_NSE_SYMBOL_RE.match(symbol.strip().upper()))


def _extract_verified_name_from_search(
    canonical: str,
    payload: dict[str, Any],
) -> str | None:
    quotes = payload.get("quotes")
    if not isinstance(quotes, list):
        return None
    for item in quotes:
        if not isinstance(item, dict):
            continue
        item_sym = str(item.get("symbol") or "").strip().upper()
        item_exch = str(item.get("exchange") or "").strip().upper()
        quote_type = str(item.get("quoteType") or "").strip().upper()
        if item_sym != canonical:
            continue
        if item_exch not in {"NSI", "NSE"}:
            continue
        if quote_type and quote_type != "EQUITY":
            continue
        candidate_name = str(item.get("longname") or item.get("shortname") or "").strip()
        if not is_placeholder_company_name(canonical, candidate_name):
            return candidate_name
    return None


def _extract_verified_name_from_yfinance_info(
    canonical: str,
    info: dict[str, Any] | None,
) -> str | None:
    if not isinstance(info, dict) or not info:
        return None
    item_sym = str(info.get("symbol") or "").strip().upper()
    if item_sym and item_sym != canonical:
        return None
    item_exch = str(info.get("exchange") or "").strip().upper()
    if item_exch and item_exch not in {"NSI", "NSE"}:
        return None
    quote_type = str(info.get("quoteType") or "").strip().upper()
    if quote_type and quote_type != "EQUITY":
        return None
    candidate_name = str(info.get("longName") or info.get("shortName") or "").strip()
    if not is_placeholder_company_name(canonical, candidate_name):
        return candidate_name
    return None


def _fetch_yfinance_info_sync(canonical: str) -> dict[str, Any] | None:
    ticker = yf.Ticker(canonical)
    info = ticker.get_info()
    return info if isinstance(info, dict) else None


async def resolve_nse_company_identity(
    symbol: str,
    *,
    client: httpx.AsyncClient | None = None,
    max_attempts: int = _MAX_ATTEMPTS,
    base_delay: float = _RETRY_BASE_DELAY,
) -> ResolvedStockIdentity | None:
    """Resolve and verify official NSE company identity for ``symbol``.

    Checks ``STOCK_UNIVERSE`` first, then Yahoo Finance quote search, then
    ``yfinance.Ticker.get_info()`` as a fallback, retrying transient network
    and HTTP errors with bounded exponential backoff.
    """
    canonical = symbol.strip().upper()
    known = lookup_stock(canonical)
    if known is not None:
        return ResolvedStockIdentity(
            symbol=known.symbol,
            name=known.name,
            exchange=known.exchange,
            currency=known.currency,
            source="stock_universe",
        )

    if not _is_valid_nse_equity_symbol(canonical):
        return None

    own_client = client is None
    http_client = (
        httpx.AsyncClient(
            timeout=10.0,
            headers={"User-Agent": _USER_AGENT},
            follow_redirects=True,
        )
        if own_client
        else client
    )
    try:
        # Attempt 1: Yahoo Finance search API (fast, exact symbol/exchange/quoteType fields)
        for attempt in range(1, max_attempts + 1):
            try:
                resp = await http_client.get(
                    _YAHOO_SEARCH_URL,
                    params={"q": canonical, "quotesCount": 5, "newsCount": 0},
                )
                if resp.status_code in _RETRYABLE_HTTP_STATUSES and attempt < max_attempts:
                    await asyncio.sleep(base_delay * (2 ** (attempt - 1)))
                    continue
                resp.raise_for_status()
                verified_name = _extract_verified_name_from_search(canonical, resp.json())
                if verified_name:
                    return ResolvedStockIdentity(
                        symbol=canonical,
                        name=verified_name,
                        exchange="NSE",
                        currency="INR",
                        source="yahoo_finance_search",
                    )
                break
            except (httpx.TransportError, httpx.TimeoutException) as exc:
                logger.warning(
                    "market_data.identity_search_retry",
                    symbol=canonical,
                    attempt=attempt,
                    error=str(exc),
                )
                if attempt < max_attempts:
                    await asyncio.sleep(base_delay * (2 ** (attempt - 1)))
                    continue
            except Exception as exc:  # noqa: BLE001 — fall through to yfinance fallback
                logger.warning(
                    "market_data.identity_search_failed",
                    symbol=canonical,
                    error=str(exc),
                )
                break
    finally:
        if own_client:
            await http_client.aclose()

    # Attempt 2: yfinance Ticker.get_info() fallback with bounded retries
    for attempt in range(1, max_attempts + 1):
        try:
            info = await asyncio.to_thread(_fetch_yfinance_info_sync, canonical)
            verified_name = _extract_verified_name_from_yfinance_info(canonical, info)
            if verified_name:
                return ResolvedStockIdentity(
                    symbol=canonical,
                    name=verified_name,
                    exchange="NSE",
                    currency="INR",
                    source="yfinance_info",
                )
            return None
        except Exception as exc:  # noqa: BLE001 — retry transient provider failures
            logger.warning(
                "market_data.identity_yfinance_retry",
                symbol=canonical,
                attempt=attempt,
                error=str(exc),
            )
            if attempt < max_attempts:
                await asyncio.sleep(base_delay * (2 ** (attempt - 1)))
                continue

    return None
