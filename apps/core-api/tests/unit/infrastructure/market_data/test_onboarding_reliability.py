"""Unit tests for NSE identity resolution and logo resolver transient HTTP retries."""

from __future__ import annotations

import httpx
import pytest

from src.infrastructure.market_data.identity_resolver import (
    _extract_verified_name_from_search,
    _extract_verified_name_from_yfinance_info,
    is_placeholder_company_name,
    resolve_nse_company_identity,
)
from src.infrastructure.market_data.logo_resolver import (
    _enwiki_description_targets_article,
    _http_get_with_retry,
    _is_license_permitted,
    _is_safe_enwiki_logo_title,
    _is_unambiguous_match,
    _matches_wikidata_entity,
)


class TestIdentityResolver:
    def test_detects_placeholder_names(self) -> None:
        assert is_placeholder_company_name("COALINDIA.NS", "COALINDIA.NS Stock")
        assert is_placeholder_company_name("COALINDIA.NS", "COALINDIA")
        assert is_placeholder_company_name("COALINDIA.NS", "")
        assert not is_placeholder_company_name("COALINDIA.NS", "Coal India Limited")

    def test_extracts_verified_name_from_yahoo_search(self) -> None:
        payload = {
            "quotes": [
                {
                    "symbol": "COALINDIA.NS",
                    "exchange": "NSI",
                    "quoteType": "EQUITY",
                    "longname": "Coal India Limited",
                }
            ]
        }
        assert _extract_verified_name_from_search("COALINDIA.NS", payload) == "Coal India Limited"

    def test_rejects_wrong_exchange_or_non_equity(self) -> None:
        wrong_exch = {
            "quotes": [
                {"symbol": "COALINDIA.NS", "exchange": "BSE", "quoteType": "EQUITY", "longname": "Coal India Limited"}
            ]
        }
        non_equity = {
            "quotes": [
                {"symbol": "COALINDIA.NS", "exchange": "NSI", "quoteType": "INDEX", "longname": "Coal India Index"}
            ]
        }
        assert _extract_verified_name_from_search("COALINDIA.NS", wrong_exch) is None
        assert _extract_verified_name_from_search("COALINDIA.NS", non_equity) is None
        assert _extract_verified_name_from_yfinance_info(
            "COALINDIA.NS", {"symbol": "COALINDIA.NS", "exchange": "NSI", "shortName": "COALINDIA.NS Stock"}
        ) is None

    @pytest.mark.asyncio
    async def test_retries_transient_search_error_and_resolves(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        async def fake_sleep(_: float) -> None:
            return None

        monkeypatch.setattr(
            "src.infrastructure.market_data.identity_resolver.asyncio.sleep", fake_sleep
        )
        attempts = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise httpx.ConnectError("transient dns", request=request)
            return httpx.Response(
                200,
                json={
                    "quotes": [
                        {
                            "symbol": "COALINDIA.NS",
                            "exchange": "NSI",
                            "quoteType": "EQUITY",
                            "longname": "Coal India Limited",
                        }
                    ]
                },
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            resolved = await resolve_nse_company_identity("COALINDIA.NS", client=client, base_delay=0.0)

        assert attempts == 2
        assert resolved is not None
        assert resolved.name == "Coal India Limited"
        assert resolved.exchange == "NSE"
        assert resolved.currency == "INR"


class TestLogoResolverRetriesAndGuards:
    @pytest.mark.asyncio
    async def test_retries_dns_tls_and_503_then_succeeds(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        sleeps: list[float] = []

        async def fake_sleep(delay: float) -> None:
            sleeps.append(delay)

        monkeypatch.setattr(
            "src.infrastructure.market_data.logo_resolver.asyncio.sleep", fake_sleep
        )
        attempts = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise httpx.ConnectTimeout("tls timeout", request=request)
            if attempts == 2:
                return httpx.Response(503, headers={"Retry-After": "1"}, text="busy")
            return httpx.Response(200, json={"ok": True})

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            resp = await _http_get_with_retry(client, "https://example.com/api", base_delay=0.5)

        assert attempts == 3
        assert sleeps == [0.5, 1.0]
        assert resp.json() == {"ok": True}

    @pytest.mark.asyncio
    async def test_does_not_retry_permanent_404_or_403(self) -> None:
        for code in (403, 404):
            attempts = 0

            def handler(request: httpx.Request) -> httpx.Response:
                nonlocal attempts
                attempts += 1
                return httpx.Response(code)

            async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
                with pytest.raises(httpx.HTTPStatusError):
                    await _http_get_with_retry(client, "https://example.com/missing")

            assert attempts == 1

    def test_preserves_license_and_subsidiary_guards(self) -> None:
        assert not _is_unambiguous_match("ITC Limited", "File:ITC Hotels logo.svg")
        assert not _is_safe_enwiki_logo_title("Kotak Mahindra Bank Limited", "Kotak Mahindra Bank", "File:Kotak Securities logo.svg")
        assert not _is_license_permitted({"LicenseShortName": {"value": "Fair use"}, "NonFree": {"value": "true"}})[0]
        assert _is_license_permitted({"LicenseShortName": {"value": "PD"}}) == (True, "PD")

    def test_wikidata_indian_isin_fallback_and_rejection(self) -> None:
        ntpc_entity = {
            "labels": {"en": {"value": "NTPC Limited"}},
            "claims": {"P946": [{"mainsnak": {"datavalue": {"value": "INE733E01010"}}}]},
        }
        asian_paints_entity = {
            "labels": {"en": {"value": "Asian Paints"}},
            "claims": {"P946": [{"mainsnak": {"datavalue": {"value": "INE021A01026"}}}]},
        }
        ntpc_subsidiary = {
            "labels": {"en": {"value": "NTPC Green Energy Limited"}},
            "claims": {"P946": [{"mainsnak": {"datavalue": {"value": "INE0ONG01011"}}}]},
        }
        new_taipei_city = {
            "labels": {"en": {"value": "NTPC"}},
            "claims": {},
        }
        assert _matches_wikidata_entity("NTPC.NS", "NSE", "NTPC Limited", ntpc_entity)
        assert _matches_wikidata_entity("ASIANPAINT.NS", "NSE", "Asian Paints Limited", asian_paints_entity)
        assert not _matches_wikidata_entity("NTPC.NS", "NSE", "NTPC Limited", ntpc_subsidiary)
        assert not _matches_wikidata_entity("NTPC.NS", "NSE", "NTPC Limited", new_taipei_city)

    @pytest.mark.asyncio
    async def test_enwiki_plaintext_description_fallback_and_rejection(self) -> None:
        async with httpx.AsyncClient() as client:
            assert await _enwiki_description_targets_article(
                client,
                {"ImageDescription": {"value": "Logo of Asian Paints"}},
                "Asian Paints",
                company_name="Asian Paints Limited",
                chosen_title="File:Asian Paints Logo.svg",
            )
            assert not await _enwiki_description_targets_article(
                client,
                {"ImageDescription": {"value": "Logo of Asian Paints Beautiful Homes"}},
                "Asian Paints",
                company_name="Asian Paints Limited",
                chosen_title="File:Asian Paints Beautiful Homes Logo.svg",
            )
            assert not await _enwiki_description_targets_article(
                client,
                {"ImageDescription": {"value": "Logo of Kotak Mahindra Group"}},
                "Kotak Mahindra Bank",
                company_name="Kotak Mahindra Bank Limited",
                chosen_title="File:Kotak Mahindra Group logo.svg",
            )
            assert not await _enwiki_description_targets_article(
                client,
                {"ImageDescription": {"value": "Logo of unrelated entity"}},
                "Asian Paints",
                company_name="Asian Paints Limited",
                chosen_title="File:Asian Paints Logo.svg",
            )
