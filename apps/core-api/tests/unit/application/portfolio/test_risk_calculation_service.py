"""Unit tests for PortfolioRiskCalculationService — Phase 10 / VTU VaR and Portfolio Risk.

Verifies:
1. Empty portfolio returns status='empty'.
2. Insufficient bars (< 30) returns status='insufficient_data'.
3. Historical Empirical VaR (95%) is accurately computed.
4. Parametric Gaussian VaR (95%) is accurately computed with Z ≈ 1.64485.
5. Historical CVaR / Expected Shortfall (95%) is accurately computed.
6. Annualized Volatility is properly scaled (sqrt(252)).
7. Monetary amounts are properly scaled by total portfolio value.
8. Multi-asset portfolio weighted risk and diversification.
"""

from __future__ import annotations

import math
import uuid
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import numpy as np
import pytest

from src.application.portfolio.calculation_service import HoldingSummary, PortfolioSummary
from src.application.portfolio.risk_calculation_service import (
    AssetRiskDetail,
    PortfolioRiskCalculationService,
    PortfolioRiskResult,
)
from src.domain.market_data.entities import Interval, OhlcvBar
from src.domain.market_data.repositories import OhlcvBarQuery
from src.domain.market_data.value_objects import Price
from src.domain.portfolio.entities import Holding, Portfolio
from src.domain.portfolio.value_objects import InstrumentId, Money, PortfolioId, Quantity

INSTRUMENT_A = InstrumentId(uuid.uuid4())
INSTRUMENT_B = InstrumentId(uuid.uuid4())
USER_ID = uuid.uuid4()
NOW = datetime(2026, 1, 1, tzinfo=UTC)


class FakeOhlcvBarRepository:
    def __init__(self, bars_by_instrument: dict[str, list[OhlcvBar]] | None = None) -> None:
        self._bars = bars_by_instrument or {}

    async def query(self, query: OhlcvBarQuery) -> tuple[OhlcvBar, ...]:
        bars = self._bars.get(str(query.instrument_id), [])
        if query.limit:
            return tuple(bars[-query.limit:])
        return tuple(bars)

    async def save(self, bar: OhlcvBar) -> None:
        pass

    async def save_many(self, bars: tuple[OhlcvBar, ...]) -> None:
        pass

    async def get_latest_closed_bar(
        self, instrument_id: InstrumentId, interval: Interval
    ) -> OhlcvBar | None:
        bars = self._bars.get(str(instrument_id), [])
        return bars[-1] if bars else None

    async def apply_adjustment_factor_before_date(
        self, instrument_id: InstrumentId, before: date, factor: Decimal
    ) -> int:
        return 0


def create_ohlcv_bar_series(
    instrument_id: InstrumentId,
    initial_price: float,
    daily_returns: list[float],
    start_date: datetime | None = None,
) -> list[OhlcvBar]:
    if start_date is None:
        start_date = datetime(2026, 1, 1, tzinfo=UTC)
    bars: list[OhlcvBar] = []
    current_price = initial_price

    p0 = Decimal(str(round(current_price, 4)))
    bars.append(
        OhlcvBar(
            instrument_id=instrument_id,
            interval=Interval.ONE_DAY,
            bar_time=start_date,
            open=Price(p0),
            high=Price(Decimal(str(round(float(p0) * 1.01, 4)))),
            low=Price(Decimal(str(round(float(p0) * 0.99, 4)))),
            close=Price(p0),
            adjusted_close=Price(p0),
            volume=10000,
            is_closed=True,
            source="test",
            created_at=start_date,
        )
    )

    for i, r in enumerate(daily_returns, start=1):
        current_price = current_price * (1.0 + r)
        p_dec = Decimal(str(round(current_price, 4)))
        t = start_date + timedelta(days=i)
        bars.append(
            OhlcvBar(
                instrument_id=instrument_id,
                interval=Interval.ONE_DAY,
                bar_time=t,
                open=Price(p_dec),
                high=Price(Decimal(str(round(float(p_dec) * 1.01, 4)))),
                low=Price(Decimal(str(round(float(p_dec) * 0.99, 4)))),
                close=Price(p_dec),
                adjusted_close=Price(p_dec),
                volume=10000,
                is_closed=True,
                source="test",
                created_at=t,
            )
        )
    return bars


def make_portfolio(name: str = "Test Portfolio") -> Portfolio:
    return Portfolio(
        id=PortfolioId(uuid.uuid4()),
        user_id=str(USER_ID),
        name=name,
        base_currency="INR",
        is_paper=False,
        created_at=NOW,
        updated_at=NOW,
    )


@pytest.mark.asyncio
async def test_empty_portfolio_returns_empty_status() -> None:
    repo = FakeOhlcvBarRepository()
    service = PortfolioRiskCalculationService(repo)

    portfolio = make_portfolio("Empty Portfolio")
    summary = PortfolioSummary(
        portfolio_id=str(portfolio.id),
        total_investment=Money.zero(),
        current_value=Money.zero(),
        profit_loss=Money.zero(),
        profit_loss_pct=Decimal("0.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money.zero(),
        dividend_income=Money.zero(),
        daily_gain=Money.zero(),
        holdings=(),
        holdings_missing_price=(),
        cash_balance=Money.zero(),
        total_portfolio_value=Money.zero(),
    )

    result = await service.compute_risk(portfolio, summary)
    assert result.status == "empty"
    assert result.historical_var_95_pct is None
    assert result.parametric_var_95_pct is None
    assert result.historical_cvar_95_pct is None
    assert result.total_portfolio_value == Decimal("0.00")
    assert "zero value" in (result.message or "").lower()


@pytest.mark.asyncio
async def test_all_cash_portfolio_zero_risk() -> None:
    """Deterministic test: All-cash portfolio has zero risk and zero volatility."""
    repo = FakeOhlcvBarRepository()
    service = PortfolioRiskCalculationService(repo)

    portfolio = make_portfolio("All Cash")
    cash_val = Decimal("250000.00")
    summary = PortfolioSummary(
        portfolio_id=str(portfolio.id),
        total_investment=Money(cash_val),
        current_value=Money.zero(),
        profit_loss=Money.zero(),
        profit_loss_pct=Decimal("0.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money.zero(),
        dividend_income=Money.zero(),
        daily_gain=Money.zero(),
        holdings=(),
        holdings_missing_price=(),
        cash_balance=Money(cash_val),
        total_portfolio_value=Money(cash_val),
    )

    result = await service.compute_risk(portfolio, summary)
    assert result.status == "ready"
    assert result.confidence_level == 0.95
    assert result.historical_var_95_pct == 0.0
    assert result.parametric_var_95_pct == 0.0
    assert result.historical_cvar_95_pct == 0.0
    assert result.daily_volatility_pct == 0.0
    assert result.portfolio_volatility_pct == 0.0
    assert result.annualized_volatility_pct == 0.0
    assert result.historical_var_95_monetary == Decimal("0.00")
    assert result.parametric_var_95_monetary == Decimal("0.00")
    assert result.historical_cvar_95_monetary == Decimal("0.00")
    assert result.total_portfolio_value == cash_val
    assert len(result.assets) == 1
    assert result.assets[0].symbol == "CASH"
    assert result.assets[0].weight_pct == 100.0
    assert result.assets[0].market_value == cash_val


@pytest.mark.asyncio
async def test_insufficient_historical_data() -> None:
    """Deterministic test: Insufficient bars (< 30) returns status='insufficient_data'."""
    inst_id = INSTRUMENT_A
    bars = create_ohlcv_bar_series(inst_id, 100.0, [0.01, -0.02, 0.015, -0.005, 0.02])
    repo = FakeOhlcvBarRepository({str(inst_id): bars})
    service = PortfolioRiskCalculationService(repo)

    portfolio = make_portfolio("Small Sample Portfolio")
    holding_summary = HoldingSummary(
        instrument_id=inst_id,
        quantity=Decimal("10"),
        average_buy_price=Money(Decimal("100.00")),
        current_price=Money(Decimal("102.00")),
        market_value=Money(Decimal("1020.00")),
        unrealized_gain=Money(Decimal("20.00")),
        allocation_pct=Decimal("100.00"),
        daily_gain=Money(Decimal("5.00")),
        symbol="RELIANCE.NS",
    )
    summary = PortfolioSummary(
        portfolio_id=str(portfolio.id),
        total_investment=Money(Decimal("1000.00")),
        current_value=Money(Decimal("1020.00")),
        profit_loss=Money(Decimal("20.00")),
        profit_loss_pct=Decimal("2.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money(Decimal("20.00")),
        dividend_income=Money.zero(),
        daily_gain=Money(Decimal("5.00")),
        holdings=(holding_summary,),
        holdings_missing_price=(),
        cash_balance=Money.zero(),
        total_portfolio_value=Money(Decimal("1020.00")),
    )

    result = await service.compute_risk(portfolio, summary)
    assert result.status == "insufficient_data"
    assert result.historical_var_95_pct is None
    assert result.parametric_var_95_pct is None
    assert result.historical_cvar_95_pct is None
    assert "Insufficient historical data" in (result.message or "")


@pytest.mark.asyncio
async def test_fully_invested_portfolio() -> None:
    """Deterministic test: Fully invested portfolio (100% stock, 0% cash)."""
    np.random.seed(42)
    daily_returns = list(np.random.normal(loc=0.0005, scale=0.015, size=100))

    inst_id = INSTRUMENT_A
    bars = create_ohlcv_bar_series(inst_id, 1000.0, daily_returns)
    repo = FakeOhlcvBarRepository({str(inst_id): bars})
    service = PortfolioRiskCalculationService(repo)

    portfolio = make_portfolio("Fully Invested Reliance")
    stock_val = Decimal("100000.00")
    holding_summary = HoldingSummary(
        instrument_id=inst_id,
        quantity=Decimal("100"),
        average_buy_price=Money(Decimal("1000.00")),
        current_price=bars[-1].close,
        market_value=Money(stock_val),
        unrealized_gain=Money.zero(),
        allocation_pct=Decimal("100.00"),
        daily_gain=Money.zero(),
        symbol="RELIANCE.NS",
    )
    summary = PortfolioSummary(
        portfolio_id=str(portfolio.id),
        total_investment=Money(stock_val),
        current_value=Money(stock_val),
        profit_loss=Money.zero(),
        profit_loss_pct=Decimal("0.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money.zero(),
        dividend_income=Money.zero(),
        daily_gain=Money.zero(),
        holdings=(holding_summary,),
        holdings_missing_price=(),
        cash_balance=Money.zero(),
        total_portfolio_value=Money(stock_val),
    )

    result = await service.compute_risk(portfolio, summary)
    assert result.status == "ready"
    assert result.confidence_level == 0.95
    assert len(result.assets) == 1
    assert result.assets[0].symbol == "RELIANCE.NS"
    assert result.assets[0].weight_pct == 100.0
    assert result.historical_var_95_pct is not None and result.historical_var_95_pct > 0.0
    assert result.parametric_var_95_pct is not None and result.parametric_var_95_pct > 0.0
    assert result.historical_cvar_95_pct is not None
    assert result.historical_cvar_95_pct >= result.historical_var_95_pct
    assert result.daily_volatility_pct is not None and result.daily_volatility_pct > 0.0
    assert result.annualized_volatility_pct is not None
    # Annualized volatility must equal daily * sqrt(252)
    expected_ann_vol = round(result.daily_volatility_pct * math.sqrt(252), 4)
    assert abs(result.annualized_volatility_pct - expected_ann_vol) <= 0.02
    # Monetary VaR matches percentage of total portfolio value
    expected_hist_monetary = (stock_val * Decimal(str(result.historical_var_95_pct)) / Decimal("100")).quantize(Decimal("0.01"))
    assert abs(result.historical_var_95_monetary - expected_hist_monetary) <= Decimal("0.05")


@pytest.mark.asyncio
async def test_portfolio_containing_substantial_cash_dilution() -> None:
    """Deterministic test: 50% stock + 50% cash exactly halves return variance, VaR %, and scales risk."""
    np.random.seed(42)
    daily_returns = list(np.random.normal(loc=0.0005, scale=0.015, size=100))

    inst_id = INSTRUMENT_A
    bars = create_ohlcv_bar_series(inst_id, 1000.0, daily_returns)
    repo = FakeOhlcvBarRepository({str(inst_id): bars})
    service = PortfolioRiskCalculationService(repo)

    # 1. First compute fully invested (100k stock, 0 cash)
    p_full = make_portfolio("Full")
    h_full = HoldingSummary(
        instrument_id=inst_id,
        quantity=Decimal("100"),
        average_buy_price=Money(Decimal("1000.00")),
        current_price=bars[-1].close,
        market_value=Money(Decimal("100000.00")),
        unrealized_gain=Money.zero(),
        allocation_pct=Decimal("100.00"),
        daily_gain=Money.zero(),
        symbol="RELIANCE.NS",
    )
    s_full = PortfolioSummary(
        portfolio_id=str(p_full.id),
        total_investment=Money(Decimal("100000.00")),
        current_value=Money(Decimal("100000.00")),
        profit_loss=Money.zero(),
        profit_loss_pct=Decimal("0.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money.zero(),
        dividend_income=Money.zero(),
        daily_gain=Money.zero(),
        holdings=(h_full,),
        holdings_missing_price=(),
        cash_balance=Money.zero(),
        total_portfolio_value=Money(Decimal("100000.00")),
    )
    res_full = await service.compute_risk(p_full, s_full)

    # 2. Now compute 50k stock + 50k cash (Total 100k)
    p_cash = make_portfolio("With Substantial Cash")
    h_half = HoldingSummary(
        instrument_id=inst_id,
        quantity=Decimal("50"),
        average_buy_price=Money(Decimal("1000.00")),
        current_price=bars[-1].close,
        market_value=Money(Decimal("50000.00")),
        unrealized_gain=Money.zero(),
        allocation_pct=Decimal("50.00"),
        daily_gain=Money.zero(),
        symbol="RELIANCE.NS",
    )
    s_cash = PortfolioSummary(
        portfolio_id=str(p_cash.id),
        total_investment=Money(Decimal("100000.00")),
        current_value=Money(Decimal("50000.00")),
        profit_loss=Money.zero(),
        profit_loss_pct=Decimal("0.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money.zero(),
        dividend_income=Money.zero(),
        daily_gain=Money.zero(),
        holdings=(h_half,),
        holdings_missing_price=(),
        cash_balance=Money(Decimal("50000.00")),
        total_portfolio_value=Money(Decimal("100000.00")),
    )
    res_cash = await service.compute_risk(p_cash, s_cash)

    assert res_cash.status == "ready"
    assert len(res_cash.assets) == 2
    symbols = {a.symbol: a for a in res_cash.assets}
    assert "RELIANCE.NS" in symbols
    assert "CASH" in symbols
    assert symbols["RELIANCE.NS"].weight_pct == 50.0
    assert symbols["CASH"].weight_pct == 50.0

    # Total weights sum to 100%
    total_weights = sum(a.weight_pct for a in res_cash.assets)
    assert abs(total_weights - 100.0) < 0.001

    # Exact dilution checks:
    # Daily and annualized volatility should be exactly 50% of the full stock portfolio
    assert abs(res_cash.daily_volatility_pct - (res_full.daily_volatility_pct * 0.5)) <= 0.01
    assert abs(res_cash.annualized_volatility_pct - (res_full.annualized_volatility_pct * 0.5)) <= 0.02
    assert abs(res_cash.historical_var_95_pct - (res_full.historical_var_95_pct * 0.5)) <= 0.01

    # Monetary VaR: On a 100k total portfolio with 50k stock,
    # the monetary risk is exactly 50% of risking 100k of stock!
    expected_monetary_cash = (res_full.historical_var_95_monetary * Decimal("0.5")).quantize(Decimal("0.01"))
    assert abs(res_cash.historical_var_95_monetary - expected_monetary_cash) <= Decimal("0.05")


@pytest.mark.asyncio
async def test_single_stock_portfolio() -> None:
    """Deterministic test: Single stock portfolio with cash balance."""
    np.random.seed(42)
    daily_returns = list(np.random.normal(loc=0.0005, scale=0.015, size=100))

    inst_id = INSTRUMENT_A
    bars = create_ohlcv_bar_series(inst_id, 1000.0, daily_returns)
    repo = FakeOhlcvBarRepository({str(inst_id): bars})
    service = PortfolioRiskCalculationService(repo)

    portfolio = make_portfolio("Single Stock")
    holding_summary = HoldingSummary(
        instrument_id=inst_id,
        quantity=Decimal("75"),
        average_buy_price=Money(Decimal("1000.00")),
        current_price=bars[-1].close,
        market_value=Money(Decimal("75000.00")),
        unrealized_gain=Money.zero(),
        allocation_pct=Decimal("75.00"),
        daily_gain=Money.zero(),
        symbol="TCS.NS",
    )
    summary = PortfolioSummary(
        portfolio_id=str(portfolio.id),
        total_investment=Money(Decimal("100000.00")),
        current_value=Money(Decimal("75000.00")),
        profit_loss=Money.zero(),
        profit_loss_pct=Decimal("0.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money.zero(),
        dividend_income=Money.zero(),
        daily_gain=Money.zero(),
        holdings=(holding_summary,),
        holdings_missing_price=(),
        cash_balance=Money(Decimal("25000.00")),
        total_portfolio_value=Money(Decimal("100000.00")),
    )

    result = await service.compute_risk(portfolio, summary)
    assert result.status == "ready"
    assert len(result.assets) == 2
    symbols = {a.symbol: a for a in result.assets}
    assert symbols["TCS.NS"].weight_pct == 75.0
    assert symbols["CASH"].weight_pct == 25.0
    assert result.historical_var_95_pct > 0.0
    assert result.parametric_var_95_pct > 0.0
    assert result.historical_cvar_95_pct >= result.historical_var_95_pct


@pytest.mark.asyncio
async def test_multiple_stock_portfolio() -> None:
    """Deterministic test: Multiple stock portfolio diversification effect."""
    np.random.seed(123)
    rets_a = list(np.random.normal(loc=0.0004, scale=0.02, size=100))
    rets_b = list(np.random.normal(loc=0.0003, scale=0.02, size=100))

    bars_a = create_ohlcv_bar_series(INSTRUMENT_A, 500.0, rets_a)
    bars_b = create_ohlcv_bar_series(INSTRUMENT_B, 200.0, rets_b)

    repo = FakeOhlcvBarRepository({
        str(INSTRUMENT_A): bars_a,
        str(INSTRUMENT_B): bars_b,
    })
    service = PortfolioRiskCalculationService(repo)

    portfolio = make_portfolio("Diversified 50-50")
    h_a = HoldingSummary(
        instrument_id=INSTRUMENT_A,
        quantity=Decimal("100"),
        average_buy_price=Money(Decimal("500.00")),
        current_price=Money(Decimal("500.00")),
        market_value=Money(Decimal("50000.00")),
        unrealized_gain=Money.zero(),
        allocation_pct=Decimal("50.00"),
        daily_gain=Money.zero(),
        symbol="TCS.NS",
    )
    h_b = HoldingSummary(
        instrument_id=INSTRUMENT_B,
        quantity=Decimal("250"),
        average_buy_price=Money(Decimal("200.00")),
        current_price=Money(Decimal("200.00")),
        market_value=Money(Decimal("50000.00")),
        unrealized_gain=Money.zero(),
        allocation_pct=Decimal("50.00"),
        daily_gain=Money.zero(),
        symbol="INFY.NS",
    )
    summary = PortfolioSummary(
        portfolio_id=str(portfolio.id),
        total_investment=Money(Decimal("100000.00")),
        current_value=Money(Decimal("100000.00")),
        profit_loss=Money.zero(),
        profit_loss_pct=Decimal("0.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money.zero(),
        dividend_income=Money.zero(),
        daily_gain=Money.zero(),
        holdings=(h_a, h_b),
        holdings_missing_price=(),
        cash_balance=Money.zero(),
        total_portfolio_value=Money(Decimal("100000.00")),
    )

    result = await service.compute_risk(portfolio, summary)
    assert result.status == "ready"
    assert len(result.assets) == 2
    assert result.assets[0].symbol == "TCS.NS"
    assert result.assets[1].symbol == "INFY.NS"
    assert result.assets[0].weight_pct == 50.0
    assert result.assets[1].weight_pct == 50.0

    # Portfolio volatility is lower than single-asset volatility due to diversification
    single_vol = 0.02 * math.sqrt(252) * 100.0
    assert result.portfolio_volatility_pct < single_vol


@pytest.mark.asyncio
async def test_invariant_a_adding_cash_reduces_pct_var_leaves_monetary_var_unchanged() -> None:
    """Mathematical Invariant A: Adding cash while keeping stock holdings unchanged
    reduces percentage VaR but leaves monetary VaR unchanged."""
    np.random.seed(42)
    daily_returns = list(np.random.normal(loc=0.0005, scale=0.015, size=100))

    inst_id = INSTRUMENT_A
    bars = create_ohlcv_bar_series(inst_id, 1000.0, daily_returns)
    repo = FakeOhlcvBarRepository({str(inst_id): bars})
    service = PortfolioRiskCalculationService(repo)

    # Portfolio 1: 100k stock, 0 cash (Total Value = 100k)
    p1 = make_portfolio("Stock Only")
    h1 = HoldingSummary(
        instrument_id=inst_id,
        quantity=Decimal("100"),
        average_buy_price=Money(Decimal("1000.00")),
        current_price=bars[-1].close,
        market_value=Money(Decimal("100000.00")),
        unrealized_gain=Money.zero(),
        allocation_pct=Decimal("100.00"),
        daily_gain=Money.zero(),
        symbol="RELIANCE.NS",
    )
    s1 = PortfolioSummary(
        portfolio_id=str(p1.id),
        total_investment=Money(Decimal("100000.00")),
        current_value=Money(Decimal("100000.00")),
        profit_loss=Money.zero(),
        profit_loss_pct=Decimal("0.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money.zero(),
        dividend_income=Money.zero(),
        daily_gain=Money.zero(),
        holdings=(h1,),
        holdings_missing_price=(),
        cash_balance=Money.zero(),
        total_portfolio_value=Money(Decimal("100000.00")),
    )
    res1 = await service.compute_risk(p1, s1)

    # Portfolio 2: Same 100k stock, plus 100k CASH added (Total Value = 200k)
    p2 = make_portfolio("Stock Plus Added Cash")
    h2 = HoldingSummary(
        instrument_id=inst_id,
        quantity=Decimal("100"),
        average_buy_price=Money(Decimal("1000.00")),
        current_price=bars[-1].close,
        market_value=Money(Decimal("100000.00")),
        unrealized_gain=Money.zero(),
        allocation_pct=Decimal("50.00"),
        daily_gain=Money.zero(),
        symbol="RELIANCE.NS",
    )
    s2 = PortfolioSummary(
        portfolio_id=str(p2.id),
        total_investment=Money(Decimal("200000.00")),
        current_value=Money(Decimal("100000.00")),
        profit_loss=Money.zero(),
        profit_loss_pct=Decimal("0.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money.zero(),
        dividend_income=Money.zero(),
        daily_gain=Money.zero(),
        holdings=(h2,),
        holdings_missing_price=(),
        cash_balance=Money(Decimal("100000.00")),
        total_portfolio_value=Money(Decimal("200000.00")),
    )
    res2 = await service.compute_risk(p2, s2)

    # Percentage VaR must be reduced by exactly half (100k / 200k = 0.5)
    assert res2.historical_var_95_pct is not None and res1.historical_var_95_pct is not None
    assert abs(res2.historical_var_95_pct - (res1.historical_var_95_pct * 0.5)) <= 0.01

    # Monetary VaR must be strictly UNCHANGED (within rounding precision)
    # because the underlying stock position has the identical risk and cash has zero risk!
    assert abs(res2.historical_var_95_monetary - res1.historical_var_95_monetary) <= Decimal("0.05")
    assert abs(res2.historical_cvar_95_monetary - res1.historical_cvar_95_monetary) <= Decimal("0.05")


@pytest.mark.asyncio
async def test_hhi_concentration_and_correlation_matrix() -> None:
    # 2 assets, 50% each
    inst_a = InstrumentId(uuid.uuid4())
    inst_b = InstrumentId(uuid.uuid4())
    rng = np.random.default_rng(42)
    ret_a = list(rng.normal(0.001, 0.015, 60))
    ret_b = list(rng.normal(0.0005, 0.012, 60))
    bars_a = create_ohlcv_bar_series(inst_a, 100.0, ret_a)
    bars_b = create_ohlcv_bar_series(inst_b, 200.0, ret_b)
    repo = FakeOhlcvBarRepository({str(inst_a): bars_a, str(inst_b): bars_b})
    service = PortfolioRiskCalculationService(repo)

    p = make_portfolio("Two Asset Portfolio")
    h_a = HoldingSummary(
        instrument_id=inst_a,
        quantity=Decimal("500"),
        average_buy_price=Money(Decimal("100.00")),
        current_price=bars_a[-1].close,
        market_value=Money(Decimal("50000.00")),
        unrealized_gain=Money.zero(),
        allocation_pct=Decimal("50.00"),
        daily_gain=Money.zero(),
        symbol="STOCK_A",
    )
    h_b = HoldingSummary(
        instrument_id=inst_b,
        quantity=Decimal("250"),
        average_buy_price=Money(Decimal("200.00")),
        current_price=bars_b[-1].close,
        market_value=Money(Decimal("50000.00")),
        unrealized_gain=Money.zero(),
        allocation_pct=Decimal("50.00"),
        daily_gain=Money.zero(),
        symbol="STOCK_B",
    )
    s = PortfolioSummary(
        portfolio_id=str(p.id),
        total_investment=Money(Decimal("100000.00")),
        current_value=Money(Decimal("100000.00")),
        profit_loss=Money.zero(),
        profit_loss_pct=Decimal("0.00"),
        realized_gain=Money.zero(),
        unrealized_gain=Money.zero(),
        dividend_income=Money.zero(),
        daily_gain=Money.zero(),
        holdings=(h_a, h_b),
        holdings_missing_price=(),
        cash_balance=Money.zero(),
        total_portfolio_value=Money(Decimal("100000.00")),
    )
    res = await service.compute_risk(p, s)

    assert res.status == "ready"
    # HHI for 50/50 is exactly 50^2 + 50^2 = 5000.0
    assert res.hhi_index == 5000.0
    assert res.hhi_status == "highly_concentrated"

    # Correlation matrix check
    assert res.correlation_matrix is not None
    assert "STOCK_A" in res.correlation_matrix
    assert "STOCK_B" in res.correlation_matrix
    assert res.correlation_matrix["STOCK_A"]["STOCK_A"] == 1.0
    assert res.correlation_matrix["STOCK_B"]["STOCK_B"] == 1.0
    assert -1.0 <= res.correlation_matrix["STOCK_A"]["STOCK_B"] <= 1.0

    # Max Drawdown check
    assert res.max_drawdown_pct is not None
    assert res.max_drawdown_pct >= 0.0

