"""Pydantic request/response DTOs for market_data endpoints.

Per Document 2 §5.3 and the same Decimal-string-never-float discipline
established for portfolio DTOs — all price/quantity/volume-adjacent
fields that carry monetary precision are serialized as strings.
"""

from __future__ import annotations

from pydantic import BaseModel


class CurrentPriceResponse(BaseModel):
    symbol: str
    price: str
    previous_close: str | None
    source: str
    is_stale_fallback: bool
    open: str | None = None
    high: str | None = None
    low: str | None = None
    volume: int | None = None
    daily_change: str | None = None
    daily_change_pct: str | None = None
    currency: str = "USD"
    timestamp: str | None = None


class PricePointResponse(BaseModel):
    as_of: str
    price: str


class HistoricalPricesResponse(BaseModel):
    symbol: str
    interval: str
    points: list[PricePointResponse]
    data_completeness: str


class OhlcvBarResponse(BaseModel):
    bar_time: str
    open: str
    high: str
    low: str
    close: str
    adjusted_close: str
    volume: int
    is_closed: bool
    source: str


class OhlcvBarsResponse(BaseModel):
    symbol: str
    interval: str
    bars: list[OhlcvBarResponse]
    data_completeness: str


class CorporateActionResponse(BaseModel):
    id: str
    action_type: str
    ratio: str | None
    cash_amount: str | None
    ex_date: str
    announced_at: str | None


class CorporateActionListResponse(BaseModel):
    items: list[CorporateActionResponse]


class MarketStatusResponse(BaseModel):
    is_open: bool
    session: str
    as_of: str
    next_open: str | None


class InstrumentSearchResultResponse(BaseModel):
    id: str
    symbol: str
    exchange: str
    name: str
    asset_type: str
    currency: str
    is_ai_ready: bool = False
    active_families: list[str] = []
    active_price_models_count: int = 0
    ensemble_status: str = "none"
    logo_url: str | None = None
    logo_status: str = "needs_verification"
    logo_bg: str | None = None
    logo_padding: str | None = None


class InstrumentSearchResponse(BaseModel):
    items: list[InstrumentSearchResultResponse]


class InstrumentCatalogItemResponse(BaseModel):
    id: str | None = None
    symbol: str
    exchange: str
    name: str
    asset_type: str = "equity"
    currency: str
    is_ai_ready: bool = False
    active_families: list[str] = []
    active_price_models_count: int = 0
    ensemble_status: str = "none"
    latest_trained_at: str | None = None
    logo_url: str | None = None
    logo_status: str = "needs_verification"
    logo_bg: str | None = None
    logo_padding: str | None = None


class InstrumentCatalogResponse(BaseModel):
    items: list[InstrumentCatalogItemResponse]
    ai_registry_available: bool = True


class InstrumentOnboardingResponse(BaseModel):
    symbol: str
    name: str
    exchange: str
    currency: str
    instrument_id: str | None = None
    stage: str
    ready_for_training: bool
    bars_count: int
    earliest_bar: str | None = None
    latest_bar: str | None = None
    data_completeness: str
    logo_url: str | None = None
    logo_status: str = "needs_verification"
    logo_bg: str | None = None
    logo_padding: str | None = None
    message: str
