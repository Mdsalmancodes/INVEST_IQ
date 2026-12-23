"""market_data_router.py — HTTP endpoints wiring all 5 market data use
cases (Current Price, Historical Price, OHLCV, Corporate Actions, Market
Status).

SECURITY NOTE (disclosed decision, not a silent gap): these endpoints are
UNAUTHENTICATED — no bearer token required, unlike portfolio_router.py's
endpoints. This mirrors how real trading platforms treat stock quotes/
historical prices/corporate actions as public reference data (the same
data anyone can see on a public stock-quote website), and the frozen
Document 4 catalog lists /instruments/* endpoints with no auth annotation,
unlike /portfolios/* which is inherently user-owned private data. If the
founder wants these gated behind auth (e.g. to enforce a paid-tier rate
limit per Document 5 §11.1's FeatureEntitlement concept), that requires
its own ADR — not silently added here.
"""

from __future__ import annotations

import asyncio
from dataclasses import replace as dc_replace
from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse

from src.application.ai_proxy.ai_service_client import AiServiceClient
from src.application.market_data.get_corporate_actions_use_case import (
    GetCorporateActionsUseCase,
)
from src.application.market_data.get_current_price_use_case import GetCurrentPriceUseCase
from src.application.market_data.get_historical_prices_use_case import (
    GetHistoricalPricesUseCase,
)
from src.application.market_data.get_market_status_use_case import GetMarketStatusUseCase
from src.application.market_data.get_ohlcv_bars_use_case import GetOhlcvBarsUseCase
from src.application.market_data.search_instruments_use_case import SearchInstrumentsUseCase
from src.domain.market_data.exceptions import InvalidIntervalError, MarketDataDomainError
from src.domain.market_data.value_objects import Interval
from src.infrastructure.market_data.identity_resolver import (
    is_placeholder_company_name,
    resolve_nse_company_identity,
)
from src.infrastructure.market_data.logo_resolver import (
    get_logo_metadata,
    get_symbol_asset_path,
    resolve_and_store_logo,
)
from src.infrastructure.market_data.stock_universe import lookup_stock
from src.infrastructure.persistence.postgres.repositories.instrument_repository import (
    SqlAlchemyInstrumentRepository,
)
from src.presentation.dependencies.ai_proxy_use_cases import get_ai_service_client
from src.presentation.dependencies.market_data_use_cases import (
    get_get_corporate_actions_use_case,
    get_get_current_price_use_case,
    get_get_historical_prices_use_case,
    get_get_market_status_use_case,
    get_get_ohlcv_bars_use_case,
    get_instrument_repository,
    get_search_instruments_use_case,
)
from src.presentation.dto.market_data_dto import (
    CorporateActionListResponse,
    CorporateActionResponse,
    CurrentPriceResponse,
    HistoricalPricesResponse,
    InstrumentCatalogItemResponse,
    InstrumentCatalogResponse,
    InstrumentOnboardingResponse,
    InstrumentSearchResponse,
    InstrumentSearchResultResponse,
    MarketStatusResponse,
    OhlcvBarResponse,
    OhlcvBarsResponse,
    PricePointResponse,
)
from src.presentation.market_data_exception_handlers import raise_market_data_exception_as_http

router = APIRouter(prefix="/api/v1", tags=["market-data"])


def _parse_interval(raw: str) -> Interval:
    try:
        return Interval.from_string(raw)
    except InvalidIntervalError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc


def _parse_date_range(start: str | None, end: str | None) -> tuple[date, date]:
    try:
        parsed_end = date.fromisoformat(end) if end is not None else date.today()
        parsed_start = date.fromisoformat(start) if start is not None else parsed_end.replace(day=1)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid date format (expected YYYY-MM-DD): {exc}",
        ) from exc
    return parsed_start, parsed_end


async def _load_active_ai_symbols_map(
    ai_client: AiServiceClient,
) -> tuple[dict[str, dict[str, object]], bool]:
    """Fetch verified active model registry state from ai-service.

    Degrades gracefully to ({}, False) if ai-service is unavailable so callers
    never falsely report AI readiness.
    """
    try:
        resp = await ai_client.get_active_symbols()
        if resp.status_code != 200 or not isinstance(resp.body, dict):
            return {}, False
        raw_symbols = resp.body.get("symbols", [])
        if not isinstance(raw_symbols, list):
            return {}, False
        mapping: dict[str, dict[str, object]] = {}
        for item in raw_symbols:
            if not isinstance(item, dict):
                continue
            sym = str(item.get("symbol", "")).upper().strip()
            if sym:
                mapping[sym] = item
        return mapping, True
    except Exception:  # noqa: BLE001 — public catalog must degrade gracefully
        return {}, False


@router.get("/instruments/catalog", response_model=InstrumentCatalogResponse)
async def get_instrument_catalog(
    instrument_repo: Annotated[SqlAlchemyInstrumentRepository, Depends(get_instrument_repository)],
    ai_client: Annotated[AiServiceClient, Depends(get_ai_service_client)],
    ai_ready_only: Annotated[bool, Query()] = False,
    exchange: Annotated[str | None, Query()] = None,
) -> InstrumentCatalogResponse:
    """Return registered instruments merged with verified AI-service active model status."""
    db_instruments = await instrument_repo.list_active()
    ai_map, ai_available = await _load_active_ai_symbols_map(ai_client)

    by_symbol: dict[str, InstrumentCatalogItemResponse] = {}
    for inst in db_instruments:
        sym = inst.symbol.upper().strip()
        known = lookup_stock(sym)
        ai_info = ai_map.get(sym)
        active_families = (
            [str(f) for f in ai_info.get("active_families", [])]  # type: ignore[union-attr]
            if ai_info
            else []
        )
        price_count = int(ai_info.get("active_price_models_count", 0)) if ai_info else 0  # type: ignore[arg-type]
        is_ai_ready = bool(ai_info.get("is_ai_ready", False)) if ai_info else False
        ensemble_status = str(ai_info.get("ensemble_status", "none")) if ai_info else "none"
        latest_trained = (
            str(ai_info["latest_trained_at"])
            if ai_info and ai_info.get("latest_trained_at") is not None
            else None
        )
        logo = get_logo_metadata(sym)
        by_symbol[sym] = InstrumentCatalogItemResponse(
            id=str(inst.id),
            symbol=sym,
            exchange=inst.exchange or (known.exchange if known else "NSE"),
            name=(known.name if known else inst.name) or sym,
            asset_type=inst.asset_type.value,
            currency=inst.currency or (known.currency if known else ("INR" if sym.endswith((".NS", ".BO")) else "USD")),
            is_ai_ready=is_ai_ready,
            active_families=active_families,
            active_price_models_count=price_count,
            ensemble_status=ensemble_status,
            latest_trained_at=latest_trained,
            logo_url=logo.logo_url,
            logo_status=logo.logo_status,
            logo_bg=logo.logo_bg,
            logo_padding=logo.logo_padding,
        )

    for sym, ai_info in ai_map.items():
        if sym in by_symbol:
            continue
        known = lookup_stock(sym)
        resolved_exchange = (
            known.exchange
            if known
            else ("NSE" if sym.endswith(".NS") else ("BSE" if sym.endswith(".BO") else "NASDAQ"))
        )
        resolved_currency = (
            known.currency
            if known
            else ("INR" if sym.endswith((".NS", ".BO")) else "USD")
        )
        active_families = [str(f) for f in ai_info.get("active_families", [])]  # type: ignore[union-attr]
        price_count = int(ai_info.get("active_price_models_count", 0))  # type: ignore[arg-type]
        logo = get_logo_metadata(sym)
        by_symbol[sym] = InstrumentCatalogItemResponse(
            id=None,
            symbol=sym,
            exchange=resolved_exchange,
            name=known.name if known else sym,
            asset_type=known.asset_type if known else "equity",
            currency=resolved_currency,
            is_ai_ready=bool(ai_info.get("is_ai_ready", False)),
            active_families=active_families,
            active_price_models_count=price_count,
            ensemble_status=str(ai_info.get("ensemble_status", "none")),
            latest_trained_at=(
                str(ai_info["latest_trained_at"])
                if ai_info.get("latest_trained_at") is not None
                else None
            ),
            logo_url=logo.logo_url,
            logo_status=logo.logo_status,
            logo_bg=logo.logo_bg,
            logo_padding=logo.logo_padding,
        )

    items = list(by_symbol.values())
    if ai_ready_only:
        items = [item for item in items if item.is_ai_ready]
    if exchange:
        target_ex = exchange.strip().upper()
        items = [item for item in items if item.exchange.upper() == target_ex]

    core_order = {
        "RELIANCE.NS": 0,
        "TCS.NS": 1,
        "HDFCBANK.NS": 2,
        "INFY.NS": 3,
        "ICICIBANK.NS": 4,
    }
    items.sort(
        key=lambda item: (
            0 if item.is_ai_ready else 1,
            0 if item.exchange.upper() == "NSE" else 1,
            core_order.get(item.symbol, 100),
            item.symbol,
        )
    )
    return InstrumentCatalogResponse(items=items, ai_registry_available=ai_available)


@router.get("/instruments/symbols/{filename}")
async def get_symbol_logo_asset(filename: str) -> FileResponse:
    """Serve verified company logo assets stored in the shared data/symbols directory."""
    asset_path = get_symbol_asset_path(filename)
    if asset_path is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Symbol logo asset {filename!r} not found",
        )
    media_type = (
        "image/svg+xml"
        if asset_path.suffix.lower() == ".svg"
        else ("image/png" if asset_path.suffix.lower() == ".png" else "image/jpeg")
    )
    return FileResponse(
        path=asset_path,
        media_type=media_type,
        headers={"X-Content-Type-Options": "nosniff", "Cache-Control": "public, max-age=86400"},
    )


@router.post("/instruments/{symbol}/onboard", response_model=InstrumentOnboardingResponse)
async def onboard_instrument(
    symbol: str,
    instrument_repo: Annotated[SqlAlchemyInstrumentRepository, Depends(get_instrument_repository)],
    ohlcv_use_case: Annotated[GetOhlcvBarsUseCase, Depends(get_get_ohlcv_bars_use_case)],
    lookback_days: Annotated[int, Query(ge=60, le=2000)] = 400,
    min_bars: Annotated[int, Query(ge=20, le=500)] = 50,
    resolve_logo: Annotated[bool, Query()] = True,
) -> InstrumentOnboardingResponse:
    """Validate, register, backfill OHLCV, verify training readiness, and resolve verified logo.

    Does NOT start model training automatically.
    """
    clean_symbol = symbol.strip().upper()
    if not clean_symbol:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="[Stage: validate_symbol] Symbol must not be empty.",
        )

    known = lookup_stock(clean_symbol)
    canonical = known.symbol if known is not None else clean_symbol
    if known is None and not canonical.endswith(".NS"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=(
                f"[Stage: validate_symbol] Symbol {clean_symbol!r} is not in STOCK_UNIVERSE "
                "and lacks the canonical .NS suffix."
            ),
        )

    # Stage 2: Resolve verified company identity BEFORE registering unknown .NS symbols
    if known is not None:
        instrument = await instrument_repo.get_or_create_by_symbol(
            canonical,
            name=known.name,
            exchange=known.exchange,
            currency=known.currency,
        )
    else:
        existing = await instrument_repo.get_by_symbol(canonical)
        if existing is not None and not is_placeholder_company_name(canonical, existing.name):
            instrument = existing
        else:
            identity = await resolve_nse_company_identity(canonical)
            if identity is None:
                return InstrumentOnboardingResponse(
                    symbol=canonical,
                    name="",
                    exchange="NSE",
                    currency="INR",
                    instrument_id=str(existing.id) if existing is not None else None,
                    stage="resolve_identity",
                    ready_for_training=False,
                    bars_count=0,
                    earliest_bar=None,
                    latest_bar=None,
                    data_completeness="partial",
                    logo_url=None,
                    logo_status="needs_verification",
                    logo_bg=None,
                    logo_padding=None,
                    message=(
                        f"[Stage: resolve_identity] Could not verify official NSE company identity "
                        f"for {canonical}. Instrument was not registered with a placeholder name; "
                        "verify the symbol and retry."
                    ),
                )
            if existing is not None:
                # Preserve existing row ID/records; only replace a synthetic placeholder name
                updated_inst = dc_replace(
                    existing,
                    name=identity.name,
                    exchange=identity.exchange,
                    currency=identity.currency,
                )
                await instrument_repo.save(updated_inst)
                instrument = updated_inst
            else:
                instrument = await instrument_repo.get_or_create_by_symbol(
                    canonical,
                    name=identity.name,
                    exchange=identity.exchange,
                    currency=identity.currency,
                )

    # Stage 3: Mandatory automatic logo resolution right after verified identity & registration.
    # Safe bounded second pass runs ONLY when attempt 1 failed due to a temporary network/HTTP error.
    if resolve_logo:
        logo = await resolve_and_store_logo(
            symbol=canonical,
            company_name=instrument.name,
            exchange=instrument.exchange,
            currency=instrument.currency,
        )
        if logo.logo_status != "verified" and logo.failure_reason == "temporary_failure":
            await asyncio.sleep(1.0)
            logo = await resolve_and_store_logo(
                symbol=canonical,
                company_name=instrument.name,
                exchange=instrument.exchange,
                currency=instrument.currency,
            )
    else:
        logo = get_logo_metadata(canonical)

    # Stage 4: Backfill historical OHLCV
    end_dt = date.today()
    start_dt = end_dt - timedelta(days=lookback_days)
    bars_result = await ohlcv_use_case.execute(canonical, Interval.ONE_DAY, start_dt, end_dt)
    bars_count = len(bars_result.bars)
    earliest_bar = bars_result.bars[0].bar_time.isoformat() if bars_result.bars else None
    latest_bar = bars_result.bars[-1].bar_time.isoformat() if bars_result.bars else None

    if bars_count == 0:
        return InstrumentOnboardingResponse(
            symbol=canonical,
            name=instrument.name,
            exchange=instrument.exchange,
            currency=instrument.currency,
            instrument_id=str(instrument.id),
            stage="fetch_market_data",
            ready_for_training=False,
            bars_count=0,
            earliest_bar=None,
            latest_bar=None,
            data_completeness=bars_result.data_completeness,
            logo_url=logo.logo_url,
            logo_status=logo.logo_status,
            logo_bg=logo.logo_bg,
            logo_padding=logo.logo_padding,
            message=(
                f"[Stage: fetch_market_data] No OHLCV bars returned for {canonical} "
                f"({start_dt} to {end_dt}). Retry once upstream provider is reachable."
            ),
        )

    ready = bars_count >= min_bars
    stage = "ready_for_training" if ready else "validate_history"
    completeness_note = (
        " (data_completeness=partial; incremental gap sync did not fully complete)"
        if bars_result.data_completeness != "complete"
        else ""
    )
    logo_note = ""
    if logo.logo_status != "verified":
        if logo.failure_reason == "temporary_failure":
            logo_note = " Logo status: needs_verification (temporary failure after retry; monogram fallback retained)."
        else:
            logo_note = " Logo status: needs_verification (no verified free/PD parent logo found; monogram fallback retained)."

    msg = (
        f"Instrument {canonical} registered with {bars_count} daily OHLCV bars "
        f"and verified ready for training.{completeness_note}{logo_note}"
        if ready
        else (
            f"[Stage: validate_history] Insufficient history for {canonical}: "
            f"{bars_count} bars (< {min_bars} required).{completeness_note}{logo_note}"
        )
    )
    return InstrumentOnboardingResponse(
        symbol=canonical,
        name=instrument.name,
        exchange=instrument.exchange,
        currency=instrument.currency,
        instrument_id=str(instrument.id),
        stage=stage,
        ready_for_training=ready,
        bars_count=bars_count,
        earliest_bar=earliest_bar,
        latest_bar=latest_bar,
        data_completeness=bars_result.data_completeness,
        logo_url=logo.logo_url,
        logo_status=logo.logo_status,
        logo_bg=logo.logo_bg,
        logo_padding=logo.logo_padding,
        message=msg,
    )


@router.get("/instruments/search", response_model=InstrumentSearchResponse)
async def search_instruments(
    use_case: Annotated[SearchInstrumentsUseCase, Depends(get_search_instruments_use_case)],
    ai_client: Annotated[AiServiceClient, Depends(get_ai_service_client)],
    q: Annotated[str, Query(min_length=1)],
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
) -> InstrumentSearchResponse:
    results = await use_case.execute(q, limit)
    ai_map, _ = await _load_active_ai_symbols_map(ai_client)
    return InstrumentSearchResponse(
        items=[
            InstrumentSearchResultResponse(
                id=str(instrument.id),
                symbol=instrument.symbol,
                exchange=instrument.exchange,
                name=instrument.name,
                asset_type=instrument.asset_type.value,
                currency=instrument.currency,
                is_ai_ready=bool((ai_map.get(instrument.symbol.upper()) or {}).get("is_ai_ready", False)),
                active_families=[
                    str(f)
                    for f in (ai_map.get(instrument.symbol.upper()) or {}).get("active_families", [])  # type: ignore[union-attr]
                ],
                active_price_models_count=int(
                    (ai_map.get(instrument.symbol.upper()) or {}).get("active_price_models_count", 0)  # type: ignore[arg-type]
                ),
                ensemble_status=str(
                    (ai_map.get(instrument.symbol.upper()) or {}).get("ensemble_status", "none")
                ),
                logo_url=get_logo_metadata(instrument.symbol).logo_url,
                logo_status=get_logo_metadata(instrument.symbol).logo_status,
                logo_bg=get_logo_metadata(instrument.symbol).logo_bg,
                logo_padding=get_logo_metadata(instrument.symbol).logo_padding,
            )
            for instrument in results
        ]
    )


@router.get("/instruments/{symbol}/quote", response_model=CurrentPriceResponse)
async def get_current_price(
    symbol: str,
    use_case: Annotated[GetCurrentPriceUseCase, Depends(get_get_current_price_use_case)],
) -> CurrentPriceResponse:
    try:
        result = await use_case.execute(symbol)
    except MarketDataDomainError as exc:
        raise_market_data_exception_as_http(exc)
        raise
    return CurrentPriceResponse(
        symbol=result.symbol,
        price=str(result.price.amount),
        previous_close=str(result.previous_close.amount) if result.previous_close else None,
        source=result.source,
        is_stale_fallback=result.is_stale_fallback,
        open=str(result.open_price.amount) if result.open_price else None,
        high=str(result.high_price.amount) if result.high_price else None,
        low=str(result.low_price.amount) if result.low_price else None,
        volume=result.volume,
        daily_change=str(result.daily_change.amount) if result.daily_change else None,
        daily_change_pct=str(result.daily_change_pct) if result.daily_change_pct is not None else None,
        currency=result.currency,
        timestamp=result.as_of.isoformat() if result.as_of is not None else None,
    )


@router.get("/instruments/{symbol}/prices", response_model=HistoricalPricesResponse)
async def get_historical_prices(
    symbol: str,
    use_case: Annotated[GetHistoricalPricesUseCase, Depends(get_get_historical_prices_use_case)],
    interval: Annotated[str, Query()] = "1d",
    start: Annotated[str | None, Query()] = None,
    end: Annotated[str | None, Query()] = None,
) -> HistoricalPricesResponse:
    parsed_interval = _parse_interval(interval)
    parsed_start, parsed_end = _parse_date_range(start, end)
    try:
        result = await use_case.execute(symbol, parsed_interval, parsed_start, parsed_end)
    except MarketDataDomainError as exc:
        raise_market_data_exception_as_http(exc)
        raise
    return HistoricalPricesResponse(
        symbol=result.symbol,
        interval=result.interval.value,
        points=[
            PricePointResponse(as_of=p.as_of.isoformat(), price=str(p.price.amount))
            for p in result.points
        ],
        data_completeness=result.data_completeness,
    )


@router.get("/instruments/{symbol}/bars", response_model=OhlcvBarsResponse)
async def get_ohlcv_bars(
    symbol: str,
    use_case: Annotated[GetOhlcvBarsUseCase, Depends(get_get_ohlcv_bars_use_case)],
    interval: Annotated[str, Query()] = "1d",
    start: Annotated[str | None, Query()] = None,
    end: Annotated[str | None, Query()] = None,
) -> OhlcvBarsResponse:
    parsed_interval = _parse_interval(interval)
    parsed_start, parsed_end = _parse_date_range(start, end)
    try:
        result = await use_case.execute(symbol, parsed_interval, parsed_start, parsed_end)
    except MarketDataDomainError as exc:
        raise_market_data_exception_as_http(exc)
        raise
    return OhlcvBarsResponse(
        symbol=result.symbol,
        interval=result.interval.value,
        bars=[
            OhlcvBarResponse(
                bar_time=bar.bar_time.isoformat(),
                open=str(bar.open.amount),
                high=str(bar.high.amount),
                low=str(bar.low.amount),
                close=str(bar.close.amount),
                adjusted_close=str(bar.adjusted_close.amount),
                volume=bar.volume,
                is_closed=bar.is_closed,
                source=bar.source,
            )
            for bar in result.bars
        ],
        data_completeness=result.data_completeness,
    )


@router.get("/instruments/{symbol}/corporate-actions", response_model=CorporateActionListResponse)
async def get_corporate_actions(
    symbol: str,
    use_case: Annotated[GetCorporateActionsUseCase, Depends(get_get_corporate_actions_use_case)],
) -> CorporateActionListResponse:
    try:
        actions = await use_case.execute(symbol)
    except MarketDataDomainError as exc:
        raise_market_data_exception_as_http(exc)
        raise
    return CorporateActionListResponse(
        items=[
            CorporateActionResponse(
                id=str(action.id),
                action_type=action.action_type.value,
                ratio=str(action.ratio) if action.ratio is not None else None,
                cash_amount=(
                    str(action.cash_amount.amount) if action.cash_amount is not None else None
                ),
                ex_date=action.ex_date.isoformat(),
                announced_at=action.announced_at.isoformat() if action.announced_at else None,
            )
            for action in actions
        ]
    )


@router.get("/market/status", response_model=MarketStatusResponse)
async def get_market_status(
    use_case: Annotated[GetMarketStatusUseCase, Depends(get_get_market_status_use_case)],
    exchange: Annotated[str | None, Query()] = None,
) -> MarketStatusResponse:
    target_exchange = exchange or "NSE"
    result = use_case.execute(exchange=target_exchange)
    return MarketStatusResponse(
        is_open=result.is_open,
        session=result.session,
        as_of=result.as_of.isoformat(),
        next_open=result.next_open.isoformat() if result.next_open else None,
    )
