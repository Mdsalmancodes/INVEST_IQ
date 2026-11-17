"""alert_router.py — HTTP endpoints wiring all alert use cases.

Every endpoint follows watchlist_router.py's established pattern: build
command/query -> call use case -> map domain exceptions to HTTP -> return
DTO. All alert_id path params are scoped by CurrentUser's user_id (never
accepted as a request body/query field for the owner identity) — Document
3 §7.5's resource-level ownership enforcement. All 5 endpoints require
authentication, matching Watchlist's contrast with Market Data's public
endpoints, since alerts are private per-user resources.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.alerts.create_alert_use_case import (
    CreateAlertCommand,
    CreateAlertUseCase,
    DeleteAlertUseCase,
)
from src.application.alerts.evaluate_alerts_use_case import (
    EvaluateAlertsCommand,
    EvaluateAlertsUseCase,
    PriceSnapshot,
)
from src.application.alerts.get_alert_use_case import (
    GetAlertUseCase,
    ListAlertsQuery,
    ListAlertsUseCase,
)
from src.application.alerts.update_alert_use_case import UpdateAlertCommand, UpdateAlertUseCase
from src.application.market_data.get_current_price_use_case import GetCurrentPriceUseCase
from src.domain.alerts.entities import Alert
from src.domain.alerts.exceptions import AlertDomainError
from src.domain.alerts.repositories import AlertListFilter, AlertSortField, SortDirection
from src.domain.alerts.value_objects import AlertId, InstrumentId
from src.domain.market_data.exceptions import MarketDataDomainError
from src.domain.market_data.repositories import OhlcvBarQuery
from src.domain.market_data.value_objects import Interval
from src.infrastructure.persistence.postgres.repositories.alert_repository import (
    SqlAlchemyAlertRepository,
)
from src.infrastructure.persistence.postgres.repositories.instrument_repository import (
    SqlAlchemyInstrumentRepository,
)
from src.infrastructure.persistence.postgres.repositories.notification_repository import (
    SqlAlchemyNotificationRepository,
)
from src.infrastructure.persistence.postgres.repositories.ohlcv_bar_repository import (
    SqlAlchemyOhlcvBarRepository,
)
from src.infrastructure.persistence.postgres.session import get_db_session
from src.infrastructure.persistence.redis.clients import RedisClients, get_redis_clients
from src.infrastructure.realtime import channels
from src.infrastructure.realtime.redis_broker import RedisBroker
from src.presentation.alert_exception_handlers import raise_alert_exception_as_http
from src.presentation.dependencies.alert_use_cases import (
    get_create_alert_use_case,
    get_delete_alert_use_case,
    get_get_alert_use_case,
    get_list_alerts_use_case,
    get_update_alert_use_case,
)
from src.presentation.dependencies.auth import CurrentUser, get_current_user
from src.presentation.dependencies.market_data_use_cases import get_get_current_price_use_case
from src.presentation.dto.alert_dto import (
    AlertListResponse,
    AlertResponse,
    ConditionTypeLiteral,
    CreateAlertRequest,
    UpdateAlertRequest,
)
from src.presentation.market_data_exception_handlers import raise_market_data_exception_as_http

router = APIRouter(prefix="/api/v1/alerts", tags=["alerts"])


def _raise_domain_exception_as_http(exc: Exception) -> None:
    if isinstance(exc, AlertDomainError):
        raise_alert_exception_as_http(exc)
    elif isinstance(exc, MarketDataDomainError):
        raise_market_data_exception_as_http(exc)
    raise exc


def _alert_to_response(alert: Alert, symbol: str | None = None) -> AlertResponse:
    return AlertResponse(
        id=str(alert.id),
        user_id=alert.user_id,
        instrument_id=str(alert.instrument_id),
        symbol=symbol,
        condition_type=alert.condition_type,
        threshold=str(alert.threshold),
        is_recurring=alert.is_recurring,
        cooldown_minutes=alert.cooldown_minutes,
        is_active=alert.is_active,
        triggered_at=alert.triggered_at.isoformat() if alert.triggered_at is not None else None,
        created_at=alert.created_at.isoformat(),
    )


@router.post("", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
async def create_alert(
    body: CreateAlertRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[CreateAlertUseCase, Depends(get_create_alert_use_case)],
) -> AlertResponse:
    try:
        alert = await use_case.execute(
            CreateAlertCommand(
                user_id=str(current_user.user_id),
                symbol=body.symbol,
                condition_type=body.condition_type,
                threshold=Decimal(body.threshold),
                is_recurring=body.is_recurring,
                cooldown_minutes=body.cooldown_minutes,
            )
        )
    except (AlertDomainError, MarketDataDomainError) as exc:
        _raise_domain_exception_as_http(exc)
        raise
    return _alert_to_response(alert, symbol=body.symbol.upper())


@router.post("/evaluate")
async def evaluate_alerts(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
    get_current_price_use_case: Annotated[
        GetCurrentPriceUseCase, Depends(get_get_current_price_use_case)
    ],
    redis_clients: Annotated[RedisClients, Depends(get_redis_clients)],
    symbol: Annotated[str | None, Query()] = None,
) -> dict[str, object]:
    alert_repo = SqlAlchemyAlertRepository(session)
    notif_repo = SqlAlchemyNotificationRepository(session)
    instrument_repo = SqlAlchemyInstrumentRepository(session)
    ohlcv_repo = SqlAlchemyOhlcvBarRepository(session)
    broker = RedisBroker(redis_clients.broker)
    eval_use_case = EvaluateAlertsUseCase(alert_repo, notif_repo)

    target_instruments = []
    if symbol is not None:
        inst = await instrument_repo.get_by_symbol(symbol.upper())
        if inst is not None:
            target_instruments.append(inst)
    else:
        user_alerts = await alert_repo.list_for_user(
            str(current_user.user_id), AlertListFilter(is_active=True, page_size=100)
        )
        seen_inst_ids = set()
        for a in user_alerts.items:
            if a.instrument_id.value not in seen_inst_ids:
                seen_inst_ids.add(a.instrument_id.value)
                inst = await instrument_repo.get_by_id(a.instrument_id)
                if inst is not None:
                    target_instruments.append(inst)

    evaluated_symbols: list[str] = []
    total_triggered = 0

    for inst in target_instruments:
        try:
            price_result = await get_current_price_use_case.execute(inst.symbol)
        except Exception:
            continue

        bars = await ohlcv_repo.query(
            OhlcvBarQuery(instrument_id=inst.id, interval=Interval.ONE_DAY)
        )
        closes = tuple(b.close.amount for b in bars[-30:])
        daily_change = None
        if (
            price_result.previous_close is not None
            and price_result.previous_close.amount > 0
        ):
            daily_change = (
                (price_result.price.amount - price_result.previous_close.amount)
                / price_result.previous_close.amount
                * Decimal("100")
            )

        snapshot = PriceSnapshot(
            price=Decimal(str(price_result.price.amount)),
            daily_change_pct=daily_change,
            closing_prices_ascending=closes,
        )

        notifications = await eval_use_case.execute(
            EvaluateAlertsCommand(instrument_id=inst.id, snapshot=snapshot)
        )
        for notif in notifications:
            total_triggered += 1
            await broker.publish(
                channels.alert_channel(notif.user_id),
                {
                    "id": str(notif.id),
                    "type": notif.type,
                    "title": notif.title,
                    "body": notif.body,
                    "metadata": notif.metadata,
                    "created_at": notif.created_at.isoformat(),
                },
            )
        evaluated_symbols.append(inst.symbol)

    return {
        "evaluated_symbols": evaluated_symbols,
        "triggered_count": total_triggered,
    }


@router.get("", response_model=AlertListResponse)
async def list_alerts(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[ListAlertsUseCase, Depends(get_list_alerts_use_case)],
    is_active: Annotated[bool | None, Query()] = None,
    sort_by: Annotated[AlertSortField, Query()] = "created_at",
    sort_direction: Annotated[SortDirection, Query()] = "desc",
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
    session: Annotated[AsyncSession, Depends(get_db_session)] = None,  # type: ignore[assignment]
) -> AlertListResponse:
    result = await use_case.execute(
        ListAlertsQuery(
            user_id=str(current_user.user_id),
            is_active=is_active,
            sort_by=sort_by,
            sort_direction=sort_direction,
            page=page,
            page_size=page_size,
        )
    )
    symbol_map: dict[str, str] = {}
    if session is not None and result.items:
        try:
            instrument_repo = SqlAlchemyInstrumentRepository(session)
            for a in result.items:
                if str(a.instrument_id.value) not in symbol_map:
                    inst = await instrument_repo.get_by_id(a.instrument_id)
                    if inst is not None:
                        symbol_map[str(a.instrument_id.value)] = inst.symbol
        except Exception:
            pass

    return AlertListResponse(
        items=[
            _alert_to_response(a, symbol=symbol_map.get(str(a.instrument_id.value)))
            for a in result.items
        ],
        total_count=result.total_count,
        page=result.page,
        page_size=result.page_size,
    )


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(
    alert_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[GetAlertUseCase, Depends(get_get_alert_use_case)],
    session: Annotated[AsyncSession, Depends(get_db_session)] = None,  # type: ignore[assignment]
) -> AlertResponse:
    try:
        alert = await use_case.execute(AlertId.from_string(alert_id), str(current_user.user_id))
    except AlertDomainError as exc:
        _raise_domain_exception_as_http(exc)
        raise

    symbol: str | None = None
    if session is not None:
        try:
            instrument_repo = SqlAlchemyInstrumentRepository(session)
            inst = await instrument_repo.get_by_id(alert.instrument_id)
            if inst is not None:
                symbol = inst.symbol
        except Exception:
            pass

    return _alert_to_response(alert, symbol=symbol)


@router.patch("/{alert_id}", response_model=AlertResponse)
async def update_alert(
    alert_id: str,
    body: UpdateAlertRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[UpdateAlertUseCase, Depends(get_update_alert_use_case)],
    session: Annotated[AsyncSession, Depends(get_db_session)] = None,  # type: ignore[assignment]
) -> AlertResponse:
    condition_type: ConditionTypeLiteral | None = body.condition_type
    try:
        alert = await use_case.execute(
            UpdateAlertCommand(
                alert_id=AlertId.from_string(alert_id),
                requesting_user_id=str(current_user.user_id),
                condition_type=condition_type,
                threshold=Decimal(body.threshold) if body.threshold is not None else None,
                is_recurring=body.is_recurring,
                cooldown_minutes=body.cooldown_minutes,
                is_active=body.is_active,
            )
        )
    except AlertDomainError as exc:
        _raise_domain_exception_as_http(exc)
        raise

    symbol: str | None = None
    if session is not None:
        try:
            instrument_repo = SqlAlchemyInstrumentRepository(session)
            inst = await instrument_repo.get_by_id(alert.instrument_id)
            if inst is not None:
                symbol = inst.symbol
        except Exception:
            pass

    return _alert_to_response(alert, symbol=symbol)


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
async def delete_alert(
    alert_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[DeleteAlertUseCase, Depends(get_delete_alert_use_case)],
) -> None:
    try:
        await use_case.execute(AlertId.from_string(alert_id), str(current_user.user_id))
    except AlertDomainError as exc:
        _raise_domain_exception_as_http(exc)
        raise
