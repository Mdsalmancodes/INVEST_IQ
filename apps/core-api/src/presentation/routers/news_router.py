"""news_router.py — HTTP endpoints for financial news and FinBERT news sentiment.

Features:
- Real market-wide financial news (/api/v1/news)
- Company-specific news filtered by symbol (/api/v1/news/{symbol})
- FinBERT news sentiment pipeline (/api/v1/news/{symbol}/sentiment)
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime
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
    now_iso = datetime.now(UTC).isoformat()
    articles = await service.get_company_news(clean_symbol, limit=10)

    if not articles:
        return NewsSentimentResponse(
            symbol=clean_symbol,
            sentiment_score=0.0,
            verdict="No Coverage",
            confidence=0.0,
            articles_analyzed_count=0,
            time_period="Recent verified feed",
            articles=[],
            evaluated_at=now_iso,
        )

    # Use clean headline texts (identical to ai-service DecisionEngine FinBERT input)
    texts = [a.headline.strip() for a in articles if a.headline.strip()]

    try:
        ai_resp = await ai_client.analyze_sentiment({"symbol": clean_symbol, "texts": texts})
        body = ai_resp.body if ai_resp.status_code == 200 else {}
    except Exception as exc:
        logger.warning("FinBERT sentiment call failed for %s: %s", clean_symbol, exc)
        body = {}

    per_item_scores = body.get("per_item_scores", [])
    if not per_item_scores:
        return NewsSentimentResponse(
            symbol=clean_symbol,
            sentiment_score=0.0,
            verdict="Model Unavailable",
            confidence=0.0,
            articles_analyzed_count=0,
            time_period="Recent verified feed",
            articles=[],
            evaluated_at=now_iso,
        )

    label_weights = {"positive": 1.0, "neutral": 0.0, "negative": -1.0}
    article_sentiments: list[ArticleSentimentDto] = []
    signed_sum = 0.0
    conf_sum = 0.0

    for idx, article in enumerate(articles):
        if idx >= len(per_item_scores):
            break
        item_score = per_item_scores[idx]
        sentiment_label = str(item_score.get("label", "neutral")).lower()
        item_conf = float(item_score.get("confidence", 0.0))
        weight = label_weights.get(sentiment_label, 0.0)
        signed_sum += weight * item_conf
        conf_sum += item_conf
        article_sentiments.append(
            ArticleSentimentDto(
                headline=article.headline,
                sentiment=sentiment_label,
                confidence=round(item_conf, 4),
                source=article.source,
                published_at=article.published_at.isoformat(),
                url=article.url,
            )
        )

    n_analyzed = len(article_sentiments)
    sentiment_score = round(signed_sum / n_analyzed, 4) if n_analyzed > 0 else 0.0
    mean_softmax_confidence = round(conf_sum / n_analyzed, 4) if n_analyzed > 0 else 0.0

    if sentiment_score > 0.05:
        verdict = "Bullish"
    elif sentiment_score < -0.05:
        verdict = "Bearish"
    else:
        verdict = "Neutral"

    return NewsSentimentResponse(
        symbol=clean_symbol,
        sentiment_score=sentiment_score,
        verdict=verdict,
        confidence=mean_softmax_confidence,
        articles_analyzed_count=n_analyzed,
        time_period="Recent verified feed",
        articles=article_sentiments,
        evaluated_at=now_iso,
    )
