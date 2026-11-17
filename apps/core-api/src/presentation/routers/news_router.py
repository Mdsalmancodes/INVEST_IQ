"""news_router.py — HTTP endpoints for financial news and FinBERT news sentiment.

Features:
- Real market-wide financial news (/api/v1/news)
- Company-specific news filtered by symbol (/api/v1/news/{symbol})
- FinBERT news sentiment pipeline (/api/v1/news/{symbol}/sentiment)
"""

from __future__ import annotations

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from src.application.ai_proxy.ai_service_client import AiServiceClient
from src.application.news.news_service import NewsService
from src.config import get_settings
from src.infrastructure.market_data.providers.finnhub_provider import FinnhubProvider
from src.presentation.dependencies.ai_proxy_use_cases import get_ai_service_client
from src.presentation.dto.news_dto import (
    ArticleSentimentDto,
    NewsArticleDto,
    NewsListResponse,
    NewsSentimentResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/news", tags=["news"])

_news_service_instance: NewsService | None = None


def get_news_service() -> NewsService:
    global _news_service_instance
    if _news_service_instance is None:
        settings = get_settings()
        finnhub = FinnhubProvider(settings.finnhub_api_key) if settings.finnhub_api_key else None
        _news_service_instance = NewsService(finnhub)
    return _news_service_instance


@router.get("", response_model=NewsListResponse)
async def get_general_news(
    limit: Annotated[int, Query(ge=1, le=50)] = 15,
    service: Annotated[NewsService, Depends(get_news_service)] = None,
) -> NewsListResponse:
    """Fetch real-time financial market news."""
    articles = await service.get_general_news(limit=limit)
    items = [
        NewsArticleDto(
            id=a.id,
            headline=a.headline,
            summary=a.summary,
            source=a.source,
            url=a.url,
            published_at=a.published_at.isoformat(),
            category=a.category,
            image_url=a.image_url,
            symbols=list(a.symbols),
        )
        for a in articles
    ]
    return NewsListResponse(items=items, symbol=None, total=len(items))


@router.get("/{symbol}", response_model=NewsListResponse)
async def get_company_news(
    symbol: str,
    limit: Annotated[int, Query(ge=1, le=50)] = 15,
    service: Annotated[NewsService, Depends(get_news_service)] = None,
) -> NewsListResponse:
    """Fetch company-specific financial news for a stock symbol."""
    clean_symbol = symbol.strip().upper()
    articles = await service.get_company_news(clean_symbol, limit=limit)
    items = [
        NewsArticleDto(
            id=a.id,
            headline=a.headline,
            summary=a.summary,
            source=a.source,
            url=a.url,
            published_at=a.published_at.isoformat(),
            category=a.category,
            image_url=a.image_url,
            symbols=list(a.symbols),
        )
        for a in articles
    ]
    return NewsListResponse(items=items, symbol=clean_symbol, total=len(items))


@router.get("/{symbol}/sentiment", response_model=NewsSentimentResponse)
async def get_news_sentiment(
    symbol: str,
    service: Annotated[NewsService, Depends(get_news_service)],
    ai_client: Annotated[AiServiceClient, Depends(get_ai_service_client)],
) -> NewsSentimentResponse:
    """Analyze sentiment for recent company news using FinBERT."""
    clean_symbol = symbol.strip().upper()
    articles = await service.get_company_news(clean_symbol, limit=10)

    if not articles:
        return NewsSentimentResponse(
            symbol=clean_symbol,
            sentiment_score=0.0,
            verdict="No Coverage",
            confidence=0.0,
            articles_analyzed_count=0,
            time_period="Past 7 days",
            articles=[],
        )

    # Build input texts for FinBERT NLP pipeline
    texts = [f"{a.headline}. {a.summary}".strip() for a in articles]

    try:
        ai_resp = await ai_client.analyze_sentiment({"symbol": clean_symbol, "texts": texts})
        body = ai_resp.body if ai_resp.status_code == 200 else {}
    except Exception as exc:
        logger.warning("FinBERT sentiment call failed for %s: %s", clean_symbol, exc)
        body = {}

    aggregate_label = str(body.get("aggregate_label", "neutral")).lower()
    aggregate_confidence = float(body.get("aggregate_confidence", 0.5))
    per_item_scores = body.get("per_item_scores", [])

    # Map aggregate label & confidence to normalized score (-1.0 to 1.0) and verdict
    if aggregate_label == "positive":
        verdict = "Bullish"
        sentiment_score = round(max(0.1, aggregate_confidence), 2)
    elif aggregate_label == "negative":
        verdict = "Bearish"
        sentiment_score = -round(max(0.1, aggregate_confidence), 2)
    else:
        verdict = "Neutral"
        sentiment_score = 0.0

    article_sentiments: list[ArticleSentimentDto] = []
    for idx, article in enumerate(articles):
        item_score = per_item_scores[idx] if idx < len(per_item_scores) else {}
        sentiment_label = str(item_score.get("label", aggregate_label)).lower()
        confidence = float(item_score.get("confidence", aggregate_confidence))
        article_sentiments.append(
            ArticleSentimentDto(
                headline=article.headline,
                sentiment=sentiment_label,
                confidence=round(confidence, 4),
                source=article.source,
                published_at=article.published_at.isoformat(),
            )
        )

    return NewsSentimentResponse(
        symbol=clean_symbol,
        sentiment_score=sentiment_score,
        verdict=verdict,
        confidence=round(aggregate_confidence, 4),
        articles_analyzed_count=len(articles),
        time_period="Past 7 days",
        articles=article_sentiments,
    )
