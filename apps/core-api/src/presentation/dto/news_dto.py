"""Pydantic DTOs for news endpoints and news sentiment analysis."""

from __future__ import annotations

from pydantic import BaseModel, Field


class NewsArticleDto(BaseModel):
    id: str
    headline: str
    summary: str
    source: str
    url: str
    published_at: str
    category: str = "general"
    image_url: str | None = None
    symbols: list[str] = Field(default_factory=list)


class NewsListResponse(BaseModel):
    items: list[NewsArticleDto]
    symbol: str | None = None
    total: int


class ArticleSentimentDto(BaseModel):
    headline: str
    sentiment: str  # positive, negative, neutral
    confidence: float
    source: str
    published_at: str


class NewsSentimentResponse(BaseModel):
    symbol: str
    sentiment_score: float  # -1.0 to 1.0 scale
    verdict: str  # Bullish, Bearish, Neutral
    confidence: float
    articles_analyzed_count: int
    time_period: str
    articles: list[ArticleSentimentDto]
    sentiment_scale: str = (
        "Scores range from -1.0 (extremely bearish) to +1.0 (extremely bullish). "
        "Confidence is normalized from 0.0 to 1.0 using the FinBERT financial NLP model."
    )
