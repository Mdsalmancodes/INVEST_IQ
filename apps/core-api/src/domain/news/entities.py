"""Domain entities for financial news."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class NewsArticle:
    id: str
    headline: str
    summary: str
    source: str
    url: str
    published_at: datetime
    category: str = "general"
    image_url: str | None = None
    symbols: tuple[str, ...] = ()
