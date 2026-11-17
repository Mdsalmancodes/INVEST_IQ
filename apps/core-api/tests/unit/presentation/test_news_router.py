"""Unit presentation tests for news_router.py."""

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from src.application.ai_proxy.ai_service_client import AiServiceResponse
from src.domain.news.entities import NewsArticle
from src.presentation.dependencies.ai_proxy_use_cases import get_ai_service_client
from src.presentation.routers.news_router import get_news_service, router


class FakeNewsService:
    async def get_general_news(self, limit: int = 15) -> tuple[NewsArticle, ...]:
        return (
            NewsArticle(
                id="art1",
                headline="Markets hit record high today",
                summary="Major indices closed higher driven by tech rally.",
                source="Reuters",
                url="https://example.com/art1",
                published_at=datetime(2026, 10, 25, 12, 0, tzinfo=UTC),
                category="general",
            ),
        )

    async def get_company_news(self, symbol: str, limit: int = 15) -> tuple[NewsArticle, ...]:
        return (
            NewsArticle(
                id="art2",
                headline=f"{symbol} announces strong quarterly earnings",
                summary=f"{symbol} exceeded analyst expectations on revenue and EPS.",
                source="Bloomberg",
                url="https://example.com/art2",
                published_at=datetime(2026, 10, 25, 13, 0, tzinfo=UTC),
                category="company",
                symbols=(symbol.upper(),),
            ),
        )


@pytest.fixture
def fake_ai_client() -> AsyncMock:
    client = AsyncMock()
    client.analyze_sentiment.return_value = AiServiceResponse(
        status_code=200,
        body={
            "symbol": "AAPL",
            "aggregate_label": "positive",
            "aggregate_confidence": 0.88,
            "aggregate_article_count": 1,
            "per_item_scores": [
                {"label": "positive", "confidence": 0.88, "source_text": "AAPL earnings"}
            ],
        },
    )
    return client


@pytest.fixture
def test_app(fake_ai_client: AsyncMock) -> FastAPI:
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_news_service] = lambda: FakeNewsService()
    app.dependency_overrides[get_ai_service_client] = lambda: fake_ai_client
    return app


@pytest.mark.asyncio
async def test_get_general_news(test_app: FastAPI) -> None:
    async with AsyncClient(
        transport=ASGITransport(app=test_app), base_url="http://test"
    ) as client:
        resp = await client.get("/api/v1/news")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 1
        assert data["items"][0]["headline"] == "Markets hit record high today"
        assert data["items"][0]["source"] == "Reuters"


@pytest.mark.asyncio
async def test_get_company_news(test_app: FastAPI) -> None:
    async with AsyncClient(
        transport=ASGITransport(app=test_app), base_url="http://test"
    ) as client:
        resp = await client.get("/api/v1/news/AAPL")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 1
        assert "AAPL" in data["items"][0]["headline"]


@pytest.mark.asyncio
async def test_get_news_sentiment(test_app: FastAPI) -> None:
    async with AsyncClient(
        transport=ASGITransport(app=test_app), base_url="http://test"
    ) as client:
        resp = await client.get("/api/v1/news/AAPL/sentiment")
        assert resp.status_code == 200
        data = resp.json()
        assert data["symbol"] == "AAPL"
        assert data["verdict"] == "Bullish"
        assert data["sentiment_score"] == 0.88
        assert data["articles_analyzed_count"] == 1
        assert len(data["articles"]) == 1
        assert data["articles"][0]["sentiment"] == "positive"


@pytest.mark.asyncio
async def test_get_news_sentiment_no_articles(test_app: FastAPI) -> None:
    class EmptyNewsService:
        async def get_company_news(self, symbol: str, limit: int = 15) -> tuple[NewsArticle, ...]:
            return ()

    test_app.dependency_overrides[get_news_service] = lambda: EmptyNewsService()
    async with AsyncClient(
        transport=ASGITransport(app=test_app), base_url="http://test"
    ) as client:
        resp = await client.get("/api/v1/news/UNKNOWN/sentiment")
        assert resp.status_code == 200
        data = resp.json()
        assert data["symbol"] == "UNKNOWN"
        assert data["verdict"] == "No Coverage"
        assert data["articles_analyzed_count"] == 0
        assert data["articles"] == []
