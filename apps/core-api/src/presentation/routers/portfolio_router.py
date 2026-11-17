"""portfolio_router.py — HTTP endpoints wiring all 9 portfolio use cases.

Per Document 3 §3.4/§7.5 and ADR-0003. Every endpoint follows the auth
router's established pattern: build command/query -> call use case -> map
domain exceptions to HTTP via raise_portfolio_exception_as_http() -> return
DTO. All portfolio_id path params are scoped by CurrentUser's user_id
(never accepted as a request body/query field for the owner identity) —
Document 3 §7.5's resource-level ownership enforcement.
"""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

# pyrefly: ignore [missing-import]
from src.application.portfolio.add_transaction_use_case import (
    AddTransactionCommand,
)
from src.application.portfolio.add_transaction_use_case import (
    AddTransactionUseCase as AddTransactionUseCaseType,
)
from src.application.portfolio.create_portfolio_use_case import CreatePortfolioCommand
from src.application.portfolio.create_portfolio_use_case import (
    CreatePortfolioUseCase as CreatePortfolioUseCaseType,
)
from src.application.portfolio.get_holdings_use_case import (
    GetHoldingsUseCase as GetHoldingsUseCaseType,
)
from src.application.portfolio.get_portfolio_summary_use_case import (
    GetPortfolioSummaryUseCase as GetPortfolioSummaryUseCaseType,
)
from src.application.portfolio.get_portfolio_use_case import (
    GetPortfolioUseCase as GetPortfolioUseCaseType,
)
from src.application.portfolio.get_portfolio_use_case import ListPortfoliosQuery
from src.application.portfolio.get_portfolio_use_case import (
    ListPortfoliosUseCase as ListPortfoliosUseCaseType,
)
from src.application.portfolio.list_transactions_use_case import ListTransactionsQuery
from src.application.portfolio.list_transactions_use_case import (
    ListTransactionsUseCase as ListTransactionsUseCaseType,
)
from src.application.portfolio.update_portfolio_use_case import (
    DeletePortfolioUseCase,
    UpdatePortfolioCommand,
)
from src.application.portfolio.update_portfolio_use_case import (
    UpdatePortfolioUseCase as UpdatePortfolioUseCaseType,
)
from sqlalchemy.ext.asyncio import AsyncSession
from src.application.ai_proxy.ai_service_client import AiServiceClient
from src.domain.portfolio.entities import Portfolio, TransactionType
from src.domain.portfolio.exceptions import InvalidTransactionError, PortfolioDomainError
from src.domain.portfolio.value_objects import InstrumentId, Money, PortfolioId, Quantity
from src.infrastructure.persistence.postgres.repositories.instrument_repository import (
    SqlAlchemyInstrumentRepository,
)
from src.infrastructure.persistence.postgres.repositories.user_repository import (
    SqlAlchemyUserRepository,
)
from src.infrastructure.persistence.postgres.session import get_db_session
from src.presentation.dependencies.ai_proxy_use_cases import get_ai_service_client
from src.presentation.dependencies.auth import CurrentUser, get_current_user
from src.application.portfolio.risk_calculation_service import PortfolioRiskCalculationService
from src.presentation.dependencies.portfolio_use_cases import (
    get_add_transaction_use_case,
    get_create_portfolio_use_case,
    get_delete_portfolio_use_case,
    get_get_holdings_use_case,
    get_get_portfolio_summary_use_case,
    get_get_portfolio_use_case,
    get_list_portfolios_use_case,
    get_list_transactions_use_case,
    get_risk_calculation_service,
    get_update_portfolio_use_case,
)
from src.presentation.dto.portfolio_dto import (
    AddTransactionRequest,
    AssetRiskContributionResponse,
    CashMovementRequest,
    CreatePortfolioRequest,
    HoldingAllocationItemResponse,
    HoldingListResponse,
    HoldingResponse,
    HoldingSummaryResponse,
    PerformancePointResponse,
    PortfolioAllocationResponse,
    PortfolioAnalyticsResponse,
    PortfolioListResponse,
    PortfolioPerformanceResponse,
    PortfolioRecommendationResponse,
    PortfolioResponse,
    PortfolioRiskResponse,
    PortfolioSummaryResponse,
    RebalancingTargetResponse,
    RecommendationItemResponse,
    RiskMetricsSummaryResponse,
    SectorAllocationResponse,
    TransactionListResponse,
    TransactionResponse,
    UpdatePortfolioRequest,
)
from src.presentation.portfolio_exception_handlers import raise_portfolio_exception_as_http

router = APIRouter(prefix="/api/v1/portfolios", tags=["portfolios"])


def _portfolio_to_response(portfolio: Portfolio) -> PortfolioResponse:
    return PortfolioResponse(
        id=str(portfolio.id),
        user_id=portfolio.user_id,
        name=portfolio.name,
        base_currency=portfolio.base_currency,
        is_paper=portfolio.is_paper,
        created_at=portfolio.created_at.isoformat(),
        updated_at=portfolio.updated_at.isoformat(),
    )


def _parse_decimal_field(raw: str | None, field_name: str) -> Decimal | None:
    if raw is None:
        return None
    try:
        return Decimal(raw)
    except InvalidOperation as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid decimal value for {field_name!r}: {raw!r}",
        ) from exc


@router.post("", response_model=PortfolioResponse, status_code=status.HTTP_201_CREATED)
async def create_portfolio(
    body: CreatePortfolioRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[CreatePortfolioUseCaseType, Depends(get_create_portfolio_use_case)],
) -> PortfolioResponse:
    portfolio = await use_case.execute(
        CreatePortfolioCommand(
            user_id=str(current_user.user_id),
            name=body.name,
            base_currency=body.base_currency,
            is_paper=body.is_paper,
        )
    )
    return _portfolio_to_response(portfolio)


@router.get("", response_model=PortfolioListResponse)
async def list_portfolios(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[ListPortfoliosUseCaseType, Depends(get_list_portfolios_use_case)],
    is_paper: Annotated[bool | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PortfolioListResponse:
    result = await use_case.execute(
        ListPortfoliosQuery(
            user_id=str(current_user.user_id),
            is_paper=is_paper,
            page=page,
            page_size=page_size,
        )
    )
    return PortfolioListResponse(
        items=[_portfolio_to_response(p) for p in result.items],
        total_count=result.total_count,
        page=result.page,
        page_size=result.page_size,
    )


@router.get("/{portfolio_id}", response_model=PortfolioResponse)
async def get_portfolio(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[GetPortfolioUseCaseType, Depends(get_get_portfolio_use_case)],
) -> PortfolioResponse:
    try:
        portfolio = await use_case.execute(
            PortfolioId.from_string(portfolio_id), str(current_user.user_id)
        )
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise
    return _portfolio_to_response(portfolio)


@router.patch("/{portfolio_id}", response_model=PortfolioResponse)
async def update_portfolio(
    portfolio_id: str,
    body: UpdatePortfolioRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[UpdatePortfolioUseCaseType, Depends(get_update_portfolio_use_case)],
) -> PortfolioResponse:
    try:
        portfolio = await use_case.execute(
            UpdatePortfolioCommand(
                portfolio_id=PortfolioId.from_string(portfolio_id),
                requesting_user_id=str(current_user.user_id),
                name=body.name,
                base_currency=body.base_currency,
            )
        )
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise
    return _portfolio_to_response(portfolio)


@router.delete("/{portfolio_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
async def delete_portfolio(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[DeletePortfolioUseCase, Depends(get_delete_portfolio_use_case)],
) -> None:
    try:
        await use_case.execute(PortfolioId.from_string(portfolio_id), str(current_user.user_id))
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise


@router.post(
    "/{portfolio_id}/transactions",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_transaction(
    portfolio_id: str,
    body: AddTransactionRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[AddTransactionUseCaseType, Depends(get_add_transaction_use_case)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> TransactionResponse:
    try:
        transaction_type = TransactionType(body.type)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid transaction type: {body.type!r}",
        ) from exc

    quantity = _parse_decimal_field(body.quantity, "quantity")
    price = _parse_decimal_field(body.price, "price")
    fees = _parse_decimal_field(body.fees, "fees") or Decimal("0")
    cash_amount = _parse_decimal_field(body.cash_amount, "cash_amount")

    try:
        result = await use_case.execute(
            AddTransactionCommand(
                portfolio_id=PortfolioId.from_string(portfolio_id),
                requesting_user_id=str(current_user.user_id),
                type=transaction_type,
                executed_at=datetime.fromisoformat(body.executed_at),
                instrument_id=(
                    InstrumentId.from_string(body.instrument_id)
                    if body.instrument_id is not None
                    else None
                ),
                quantity=Quantity(quantity) if quantity is not None else None,
                price=Money(price) if price is not None else None,
                fees=Money(fees),
                split_ratio=body.split_ratio,
                related_portfolio_id=(
                    PortfolioId.from_string(body.related_portfolio_id)
                    if body.related_portfolio_id is not None
                    else None
                ),
                cash_amount=Money(cash_amount) if cash_amount is not None else None,
                validate_cash=True,
            )
        )
    except (PortfolioDomainError, InvalidTransactionError) as exc:
        raise_portfolio_exception_as_http(exc)
        raise

    tx = result.transaction
    tx_symbol = None
    tx_name = None
    if tx.instrument_id:
        try:
            inst = await SqlAlchemyInstrumentRepository(session).get_by_id(tx.instrument_id)
            if inst:
                tx_symbol = inst.symbol
                tx_name = inst.name
        except Exception:
            pass

    return TransactionResponse(
        id=str(tx.id),
        portfolio_id=str(tx.portfolio_id),
        instrument_id=str(tx.instrument_id) if tx.instrument_id else None,
        symbol=tx_symbol,
        name=tx_name,
        type=tx.type.value,
        quantity=str(tx.quantity.value) if tx.quantity else None,
        price=str(tx.price.amount) if tx.price else None,
        fees=str(tx.fees.amount),
        split_ratio=tx.split_ratio,
        related_portfolio_id=str(tx.related_portfolio_id) if tx.related_portfolio_id else None,
        cash_amount=str(tx.cash_amount.amount) if tx.cash_amount else None,
        executed_at=tx.executed_at.isoformat(),
        created_at=tx.created_at.isoformat(),
        realized_gain=(str(result.realized_gain.gain.amount) if result.realized_gain else None),
    )


@router.post(
    "/{portfolio_id}/deposit",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def deposit_virtual_cash(
    portfolio_id: str,
    body: CashMovementRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[AddTransactionUseCaseType, Depends(get_add_transaction_use_case)],
) -> TransactionResponse:
    amount = _parse_decimal_field(body.amount, "amount")
    if amount is None or amount <= Decimal("0"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Deposit amount must be a positive number.",
        )
    try:
        result = await use_case.execute(
            AddTransactionCommand(
                portfolio_id=PortfolioId.from_string(portfolio_id),
                requesting_user_id=str(current_user.user_id),
                type=TransactionType.DEPOSIT,
                executed_at=datetime.now(UTC),
                cash_amount=Money(amount),
                validate_cash=False,
            )
        )
    except (PortfolioDomainError, InvalidTransactionError) as exc:
        raise_portfolio_exception_as_http(exc)
        raise

    tx = result.transaction
    return TransactionResponse(
        id=str(tx.id),
        portfolio_id=str(tx.portfolio_id),
        type=tx.type.value,
        cash_amount=str(tx.cash_amount.amount) if tx.cash_amount else None,
        fees=str(tx.fees.amount),
        executed_at=tx.executed_at.isoformat(),
        created_at=tx.created_at.isoformat(),
    )


@router.post(
    "/{portfolio_id}/withdraw",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def withdraw_virtual_cash(
    portfolio_id: str,
    body: CashMovementRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[AddTransactionUseCaseType, Depends(get_add_transaction_use_case)],
) -> TransactionResponse:
    amount = _parse_decimal_field(body.amount, "amount")
    if amount is None or amount <= Decimal("0"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Withdrawal amount must be a positive number.",
        )
    try:
        result = await use_case.execute(
            AddTransactionCommand(
                portfolio_id=PortfolioId.from_string(portfolio_id),
                requesting_user_id=str(current_user.user_id),
                type=TransactionType.WITHDRAWAL,
                executed_at=datetime.now(UTC),
                cash_amount=Money(amount),
                validate_cash=True,
            )
        )
    except (PortfolioDomainError, InvalidTransactionError) as exc:
        raise_portfolio_exception_as_http(exc)
        raise

    tx = result.transaction
    return TransactionResponse(
        id=str(tx.id),
        portfolio_id=str(tx.portfolio_id),
        type=tx.type.value,
        cash_amount=str(tx.cash_amount.amount) if tx.cash_amount else None,
        fees=str(tx.fees.amount),
        executed_at=tx.executed_at.isoformat(),
        created_at=tx.created_at.isoformat(),
    )


@router.get("/{portfolio_id}/transactions", response_model=TransactionListResponse)
async def list_transactions(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[ListTransactionsUseCaseType, Depends(get_list_transactions_use_case)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
    instrument_id: Annotated[str | None, Query()] = None,
    type_: Annotated[list[str] | None, Query(alias="type")] = None,
    executed_after: Annotated[str | None, Query()] = None,
    executed_before: Annotated[str | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> TransactionListResponse:
    try:
        result = await use_case.execute(
            ListTransactionsQuery(
                portfolio_id=PortfolioId.from_string(portfolio_id),
                requesting_user_id=str(current_user.user_id),
                instrument_id=(
                    InstrumentId.from_string(instrument_id) if instrument_id is not None else None
                ),
                types=(tuple(TransactionType(t) for t in type_) if type_ is not None else None),
                executed_after=(
                    datetime.fromisoformat(executed_after) if executed_after is not None else None
                ),
                executed_before=(
                    datetime.fromisoformat(executed_before) if executed_before is not None else None
                ),
                page=page,
                page_size=page_size,
            )
        )
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        ) from exc

    inst_repo = SqlAlchemyInstrumentRepository(session)
    cached_insts: dict[str, tuple[str | None, str | None]] = {}
    items: list[TransactionResponse] = []
    for tx in result.items:
        sym = None
        nm = None
        if tx.instrument_id:
            key = str(tx.instrument_id)
            if key not in cached_insts:
                try:
                    inst = await inst_repo.get_by_id(tx.instrument_id)
                    cached_insts[key] = (inst.symbol, inst.name) if inst else (None, None)
                except Exception:
                    cached_insts[key] = (None, None)
            sym, nm = cached_insts[key]

        items.append(
            TransactionResponse(
                id=str(tx.id),
                portfolio_id=str(tx.portfolio_id),
                instrument_id=str(tx.instrument_id) if tx.instrument_id else None,
                symbol=sym,
                name=nm,
                type=tx.type.value,
                quantity=str(tx.quantity.value) if tx.quantity else None,
                price=str(tx.price.amount) if tx.price else None,
                fees=str(tx.fees.amount),
                split_ratio=tx.split_ratio,
                related_portfolio_id=(
                    str(tx.related_portfolio_id) if tx.related_portfolio_id else None
                ),
                cash_amount=str(tx.cash_amount.amount) if tx.cash_amount else None,
                executed_at=tx.executed_at.isoformat(),
                created_at=tx.created_at.isoformat(),
            )
        )

    return TransactionListResponse(
        items=items,
        total_count=result.total_count,
        page=result.page,
        page_size=result.page_size,
    )


@router.get("/{portfolio_id}/holdings", response_model=HoldingListResponse)
async def get_holdings(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[GetHoldingsUseCaseType, Depends(get_get_holdings_use_case)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> HoldingListResponse:
    try:
        holdings = await use_case.execute(
            PortfolioId.from_string(portfolio_id), str(current_user.user_id)
        )
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise

    inst_repo = SqlAlchemyInstrumentRepository(session)
    items: list[HoldingResponse] = []
    for h in holdings:
        sym = None
        nm = None
        try:
            inst = await inst_repo.get_by_id(h.instrument_id)
            if inst:
                sym = inst.symbol
                nm = inst.name
        except Exception:
            pass

        items.append(
            HoldingResponse(
                id=str(h.id),
                instrument_id=str(h.instrument_id),
                symbol=sym,
                name=nm,
                quantity=str(h.quantity.value),
                average_cost=str(h.average_cost.amount),
            )
        )

    return HoldingListResponse(items=items)


@router.get("/{portfolio_id}/summary", response_model=PortfolioSummaryResponse)
async def get_portfolio_summary(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[
        GetPortfolioSummaryUseCaseType, Depends(get_get_portfolio_summary_use_case)
    ],
) -> PortfolioSummaryResponse:
    try:
        summary = await use_case.execute(
            PortfolioId.from_string(portfolio_id), str(current_user.user_id)
        )
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise
    return PortfolioSummaryResponse(
        portfolio_id=summary.portfolio_id,
        total_investment=str(summary.total_investment.amount),
        current_value=str(summary.current_value.amount),
        profit_loss=str(summary.profit_loss.amount),
        profit_loss_pct=str(summary.profit_loss_pct),
        realized_gain=str(summary.realized_gain.amount),
        unrealized_gain=str(summary.unrealized_gain.amount),
        dividend_income=str(summary.dividend_income.amount),
        daily_gain=str(summary.daily_gain.amount),
        cash_balance=str(summary.cash_balance.amount),
        total_portfolio_value=str(summary.total_portfolio_value.amount),
        holdings=[
            HoldingSummaryResponse(
                instrument_id=str(h.instrument_id),
                symbol=h.symbol,
                name=h.name,
                sector=h.sector,
                asset_type=h.asset_type,
                quantity=str(h.quantity),
                average_buy_price=str(h.average_buy_price.amount),
                current_price=str(h.current_price.amount) if h.current_price else None,
                market_value=str(h.market_value.amount) if h.market_value else None,
                unrealized_gain=str(h.unrealized_gain.amount) if h.unrealized_gain else None,
                allocation_pct=str(h.allocation_pct) if h.allocation_pct is not None else None,
                daily_gain=str(h.daily_gain.amount) if h.daily_gain else None,
            )
            for h in summary.holdings
        ],
        holdings_missing_price=list(summary.holdings_missing_price),
        sector_allocation=[
            SectorAllocationResponse(
                sector=entry[0],
                market_value=str(entry[1]),
                allocation_pct=f"{entry[2]:.2f}",
            )
            for entry in summary.sector_allocation
        ],
    )


@router.get("/{portfolio_id}/allocation", response_model=PortfolioAllocationResponse)
async def get_portfolio_allocation(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[GetPortfolioSummaryUseCaseType, Depends(get_get_portfolio_summary_use_case)],
) -> PortfolioAllocationResponse:
    try:
        summary = await use_case.execute(
            PortfolioId.from_string(portfolio_id), str(current_user.user_id)
        )
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise

    total_val = summary.total_portfolio_value.amount
    cash_val = summary.cash_balance.amount
    cash_pct = (cash_val / total_val * Decimal("100")) if total_val > Decimal("0") else Decimal("0")

    holdings_items: list[HoldingAllocationItemResponse] = []
    stock_total = summary.current_value.amount
    denominator = total_val if total_val > Decimal("0") else stock_total
    for h in summary.holdings:
        if h.market_value is not None:
            pct = (
                (h.market_value.amount / denominator * Decimal("100"))
                if denominator > Decimal("0")
                else Decimal("0")
            )
            holdings_items.append(
                HoldingAllocationItemResponse(
                    instrument_id=str(h.instrument_id),
                    symbol=h.symbol or str(h.instrument_id)[:8],
                    name=h.name or h.symbol or "Unknown",
                    sector=h.sector or "Unknown",
                    market_value=str(h.market_value.amount),
                    allocation_pct=f"{pct:.2f}",
                    quantity=str(h.quantity),
                )
            )

    sectors: list[SectorAllocationResponse] = [
        SectorAllocationResponse(
            sector=entry[0],
            market_value=str(entry[1]),
            allocation_pct=f"{entry[2]:.2f}",
        )
        for entry in summary.sector_allocation
    ]

    sorted_holdings = sorted(holdings_items, key=lambda x: Decimal(x.market_value), reverse=True)
    top_3_pct = sum([Decimal(x.allocation_pct) for x in sorted_holdings[:3]], Decimal("0"))
    top_sector_pct = Decimal(sectors[0].allocation_pct) if sectors else Decimal("0")

    return PortfolioAllocationResponse(
        portfolio_id=summary.portfolio_id,
        total_value=str(total_val),
        cash_balance=str(cash_val),
        cash_allocation_pct=f"{cash_pct:.2f}",
        holdings=holdings_items,
        sectors=sectors,
        top_holdings_concentration_pct=f"{top_3_pct:.2f}",
        top_sector_concentration_pct=f"{top_sector_pct:.2f}",
        number_of_sectors=len(sectors),
        number_of_holdings=len(holdings_items),
    )


@router.get("/{portfolio_id}/performance", response_model=PortfolioPerformanceResponse)
async def get_portfolio_performance(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[GetPortfolioSummaryUseCaseType, Depends(get_get_portfolio_summary_use_case)],
    tx_use_case: Annotated[ListTransactionsUseCaseType, Depends(get_list_transactions_use_case)],
) -> PortfolioPerformanceResponse:
    try:
        summary = await use_case.execute(
            PortfolioId.from_string(portfolio_id), str(current_user.user_id)
        )
        tx_result = await tx_use_case.execute(
            ListTransactionsQuery(
                portfolio_id=PortfolioId.from_string(portfolio_id),
                requesting_user_id=str(current_user.user_id),
                page=1,
                page_size=100,
            )
        )
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise

    total_inv = summary.total_investment.amount
    cur_val = summary.current_value.amount
    cash = summary.cash_balance.amount
    total_val = summary.total_portfolio_value.amount
    pnl = summary.profit_loss.amount
    pnl_pct = summary.profit_loss_pct
    daily = summary.daily_gain.amount
    prev_val = total_val - daily
    daily_pct = (daily / prev_val * Decimal("100")) if prev_val > Decimal("0") else Decimal("0")

    sorted_txs = sorted(tx_result.items, key=lambda t: t.executed_at)
    history: list[PerformancePointResponse] = []
    running_inv = Decimal("0")
    for tx in sorted_txs:
        if tx.type == TransactionType.BUY and tx.quantity and tx.price:
            running_inv += (tx.quantity.value * tx.price.amount) + tx.fees.amount
        elif tx.type == TransactionType.SELL and tx.quantity and tx.price:
            running_inv -= (tx.quantity.value * tx.price.amount)
        elif tx.type == TransactionType.DEPOSIT and tx.cash_amount:
            running_inv += tx.cash_amount.amount
        history.append(
            PerformancePointResponse(
                date=tx.executed_at.strftime("%Y-%m-%d"),
                portfolio_value=str(max(running_inv, Decimal("0"))),
                invested_capital=str(running_inv),
                profit_loss="0.00",
            )
        )

    today_str = datetime.now().strftime("%Y-%m-%d")
    if not history or history[-1].date != today_str:
        history.append(
            PerformancePointResponse(
                date=today_str,
                portfolio_value=str(total_val),
                invested_capital=str(total_inv),
                profit_loss=str(pnl),
            )
        )

    return PortfolioPerformanceResponse(
        portfolio_id=summary.portfolio_id,
        total_invested=str(total_inv),
        current_value=str(cur_val),
        cash_balance=str(cash),
        total_portfolio_value=str(total_val),
        total_profit_loss=str(pnl),
        total_return_pct=f"{pnl_pct:.2f}",
        daily_gain=str(daily),
        daily_return_pct=f"{daily_pct:.2f}",
        history=history,
    )


@router.get("/{portfolio_id}/analytics", response_model=PortfolioAnalyticsResponse)
async def get_portfolio_analytics(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[GetPortfolioSummaryUseCaseType, Depends(get_get_portfolio_summary_use_case)],
    ai_client: Annotated[AiServiceClient, Depends(get_ai_service_client)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> PortfolioAnalyticsResponse:
    try:
        summary = await use_case.execute(
            PortfolioId.from_string(portfolio_id), str(current_user.user_id)
        )
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise

    active_holdings = [h for h in summary.holdings if h.market_value is not None and h.market_value.amount > 0]
    if not active_holdings:
        return PortfolioAnalyticsResponse(
            portfolio_id=summary.portfolio_id,
            status="empty",
            message="No active priced holdings in this portfolio to analyze.",
        )

    risk_profile = "moderate"
    try:
        user_repo = SqlAlchemyUserRepository(session)
        user = await user_repo.get_by_id(current_user.user_id)
        if user and user.risk_profile:
            risk_profile = user.risk_profile.value
    except Exception:
        pass

    payload = {
        "holdings": [
            {
                "symbol": h.symbol or str(h.instrument_id)[:8],
                "quantity": float(h.quantity),
                "market_value": float(h.market_value.amount),
                "sector": h.sector or "Unknown",
            }
            for h in active_holdings
        ],
        "lookback_days": 400,
        "cash": float(summary.cash_balance.amount),
    }

    try:
        ai_resp = await ai_client.analyze_portfolio_intelligence(payload)
        data = (
            ai_resp.body
            if hasattr(ai_resp, "body")
            else (
                ai_resp.data
                if hasattr(ai_resp, "data")
                else (ai_resp if isinstance(ai_resp, dict) else {})
            )
        )
        if isinstance(data, dict):
            analytics = data.get("analytics") or {}
            risk_metrics = data.get("risk_metrics") or {}
            var_pct = risk_metrics.get("var_95_pct") or risk_metrics.get("value_at_risk_95_pct")
            cvar_pct = risk_metrics.get("cvar_95_pct") or risk_metrics.get("conditional_value_at_risk_95_pct")
            param_var_pct = risk_metrics.get("parametric_var_95_pct")
            tot_val_float = float(summary.total_portfolio_value.amount)

            var_monetary = round((tot_val_float * float(var_pct) / 100.0), 2) if var_pct is not None else None
            cvar_monetary = round((tot_val_float * float(cvar_pct) / 100.0), 2) if cvar_pct is not None else None
            param_var_monetary = round((tot_val_float * float(param_var_pct) / 100.0), 2) if param_var_pct is not None else None

            return PortfolioAnalyticsResponse(
                portfolio_id=summary.portfolio_id,
                status="ready",
                health_score=analytics.get("health_score"),
                diversification_score=analytics.get("diversification_score"),
                risk_score=analytics.get("risk_score"),
                risk_profile=risk_profile,
                risk_metrics=RiskMetricsSummaryResponse(
                    sharpe_ratio=risk_metrics.get("sharpe_ratio"),
                    beta=risk_metrics.get("beta"),
                    alpha_pct=risk_metrics.get("alpha_pct"),
                    treynor_ratio=risk_metrics.get("treynor_ratio"),
                    volatility_pct=risk_metrics.get("volatility_pct") or risk_metrics.get("standard_deviation_pct"),
                    max_drawdown_pct=risk_metrics.get("max_drawdown_pct"),
                    var_95_pct=var_pct,
                    cvar_95_pct=cvar_pct,
                    parametric_var_95_pct=param_var_pct,
                    var_95_monetary=var_monetary,
                    cvar_95_monetary=cvar_monetary,
                    parametric_var_95_monetary=param_var_monetary,
                ),
            )
    except Exception as exc:
        return PortfolioAnalyticsResponse(
            portfolio_id=summary.portfolio_id,
            status="unavailable",
            risk_profile=risk_profile,
            message=f"AI Portfolio Analytics service is unavailable ({exc}).",
        )

    return PortfolioAnalyticsResponse(
        portfolio_id=summary.portfolio_id,
        status="unavailable",
        risk_profile=risk_profile,
        message="AI analytics could not be retrieved.",
    )


@router.get("/{portfolio_id}/recommendations", response_model=PortfolioRecommendationResponse)
async def get_portfolio_recommendations(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    use_case: Annotated[GetPortfolioSummaryUseCaseType, Depends(get_get_portfolio_summary_use_case)],
    ai_client: Annotated[AiServiceClient, Depends(get_ai_service_client)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> PortfolioRecommendationResponse:
    try:
        summary = await use_case.execute(
            PortfolioId.from_string(portfolio_id), str(current_user.user_id)
        )
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise

    active_holdings = [h for h in summary.holdings if h.market_value is not None and h.market_value.amount > 0]
    if not active_holdings:
        return PortfolioRecommendationResponse(
            portfolio_id=summary.portfolio_id,
            status="empty",
            message="Add stock holdings to receive AI-powered allocation and rebalancing recommendations.",
        )

    risk_profile = "moderate"
    try:
        user_repo = SqlAlchemyUserRepository(session)
        user = await user_repo.get_by_id(current_user.user_id)
        if user and user.risk_profile:
            risk_profile = user.risk_profile.value
    except Exception:
        pass

    payload = {
        "holdings": [
            {
                "symbol": h.symbol or str(h.instrument_id)[:8],
                "quantity": float(h.quantity),
                "market_value": float(h.market_value.amount),
                "sector": h.sector or "Unknown",
            }
            for h in active_holdings
        ],
        "lookback_days": 400,
        "cash": float(summary.cash_balance.amount),
    }

    try:
        ai_resp = await ai_client.analyze_portfolio_intelligence(payload)
        data = (
            ai_resp.body
            if hasattr(ai_resp, "body")
            else (
                ai_resp.data
                if hasattr(ai_resp, "data")
                else (ai_resp if isinstance(ai_resp, dict) else {})
            )
        )
        if isinstance(data, dict):
            recs_raw = data.get("recommendations") or []
            recs = [
                RecommendationItemResponse(
                    type=r.get("type", "recommendation"),
                    reason=r.get("reason", ""),
                    risk_impact=r.get("risk_impact", ""),
                    expected_improvement=r.get("expected_improvement", ""),
                    confidence=float(r.get("confidence", 0.0)),
                    affected_assets=r.get("affected_assets", []),
                )
                for r in recs_raw
            ]
            opt = data.get("optimization") or {}
            rebal_raw = opt.get("suggested_rebalancing") or []
            rebalancing = [
                RebalancingTargetResponse(
                    symbol=s.get("symbol", ""),
                    current_weight_pct=float(s.get("current_weight_pct", 0.0)),
                    suggested_weight_pct=float(s.get("suggested_weight_pct", 0.0)),
                    weight_delta_pct=float(s.get("weight_delta_pct") or s.get("delta_pct") or 0.0),
                )
                for s in rebal_raw
            ]
            return PortfolioRecommendationResponse(
                portfolio_id=summary.portfolio_id,
                status="ready",
                overall_verdict="rebalance" if len(rebalancing) > 0 else "hold",
                user_risk_profile=risk_profile,
                recommendations=recs,
                suggested_rebalancing=rebalancing,
            )
    except Exception as exc:
        return PortfolioRecommendationResponse(
            portfolio_id=summary.portfolio_id,
            status="unavailable",
            user_risk_profile=risk_profile,
            message=f"AI recommendations service is currently unavailable ({exc}).",
        )

    return PortfolioRecommendationResponse(
        portfolio_id=summary.portfolio_id,
        status="unavailable",
        user_risk_profile=risk_profile,
        message="AI recommendations could not be computed.",
    )


@router.get("/{portfolio_id}/risk", response_model=PortfolioRiskResponse)
async def get_portfolio_risk(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    portfolio_use_case: Annotated[GetPortfolioUseCaseType, Depends(get_get_portfolio_use_case)],
    summary_use_case: Annotated[
        GetPortfolioSummaryUseCaseType, Depends(get_get_portfolio_summary_use_case)
    ],
    risk_service: Annotated[
        PortfolioRiskCalculationService, Depends(get_risk_calculation_service)
    ],
) -> PortfolioRiskResponse:
    try:
        portfolio = await portfolio_use_case.execute(
            PortfolioId.from_string(portfolio_id), str(current_user.user_id)
        )
        summary = await summary_use_case.execute(
            PortfolioId.from_string(portfolio_id), str(current_user.user_id)
        )
        risk_result = await risk_service.compute_risk(portfolio, summary)
    except PortfolioDomainError as exc:
        raise_portfolio_exception_as_http(exc)
        raise

    return PortfolioRiskResponse(
        portfolio_id=risk_result.portfolio_id,
        status=risk_result.status,
        confidence_level=risk_result.confidence_level,
        historical_var_95_pct=risk_result.historical_var_95_pct,
        parametric_var_95_pct=risk_result.parametric_var_95_pct,
        historical_cvar_95_pct=risk_result.historical_cvar_95_pct,
        daily_volatility_pct=risk_result.daily_volatility_pct,
        portfolio_volatility_pct=risk_result.portfolio_volatility_pct,
        annualized_volatility_pct=risk_result.annualized_volatility_pct,
        historical_var_95_monetary=str(risk_result.historical_var_95_monetary)
        if risk_result.historical_var_95_monetary is not None
        else None,
        parametric_var_95_monetary=str(risk_result.parametric_var_95_monetary)
        if risk_result.parametric_var_95_monetary is not None
        else None,
        historical_cvar_95_monetary=str(risk_result.historical_cvar_95_monetary)
        if risk_result.historical_cvar_95_monetary is not None
        else None,
        hhi_index=risk_result.hhi_index,
        hhi_status=risk_result.hhi_status,
        max_drawdown_pct=risk_result.max_drawdown_pct,
        correlation_matrix=risk_result.correlation_matrix,
        total_portfolio_value=str(risk_result.total_portfolio_value),
        base_currency=risk_result.base_currency,
        assets=[
            AssetRiskContributionResponse(
                symbol=a.symbol,
                weight_pct=a.weight_pct,
                market_value=str(a.market_value),
                quantity=str(a.quantity),
            )
            for a in risk_result.assets
        ],
        message=risk_result.message,
    )


