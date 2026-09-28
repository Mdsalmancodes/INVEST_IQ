"""Unit tests for portfolio_router.py presentation endpoints:
allocation, performance, analytics, recommendations, and enriched summary.
"""

from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import ASGITransport, AsyncClient

from src.application.ai_proxy.ai_service_client import AiServiceResponse
from src.application.portfolio.calculation_service import HoldingSummary, PortfolioSummary
from src.domain.auth.entities import Role
from src.domain.auth.value_objects import UserId
from src.domain.portfolio.entities import Transaction, TransactionType
from src.domain.portfolio.value_objects import InstrumentId, Money, PortfolioId, Quantity, TransactionId
from src.main import app
from src.presentation.dependencies.ai_proxy_use_cases import get_ai_service_client
from src.presentation.dependencies.auth import CurrentUser, get_current_user
from src.presentation.dependencies.portfolio_use_cases import (
    get_get_portfolio_summary_use_case,
    get_list_transactions_use_case,
)
from src.infrastructure.persistence.postgres.session import get_db_session

USER_ID = UserId(uuid.uuid4())
PORTFOLIO_ID = PortfolioId.new()
INSTRUMENT_AAPL = InstrumentId(uuid.uuid4())
INSTRUMENT_MSFT = InstrumentId(uuid.uuid4())


class FakeAiServiceClient:
    def __init__(self, data: dict[str, Any]) -> None:
        self._data = data

    async def analyze_portfolio_intelligence(self, payload: dict[str, Any]) -> AiServiceResponse:
        return AiServiceResponse(status_code=200, body=self._data)


@pytest.fixture
def test_summary() -> PortfolioSummary:
    return PortfolioSummary(
        portfolio_id=str(PORTFOLIO_ID),
        total_investment=Money(Decimal("10000.00")),
        current_value=Money(Decimal("12500.00")),
        profit_loss=Money(Decimal("2500.00")),
        profit_loss_pct=Decimal("25.00"),
        realized_gain=Money(Decimal("500.00")),
        unrealized_gain=Money(Decimal("2000.00")),
        dividend_income=Money(Decimal("150.00")),
        daily_gain=Money(Decimal("120.00")),
        holdings=(
            HoldingSummary(
                instrument_id=INSTRUMENT_AAPL,
                quantity=Decimal("50"),
                average_buy_price=Money(Decimal("150.00")),
                current_price=Money(Decimal("190.00")),
                market_value=Money(Decimal("9500.00")),
                unrealized_gain=Money(Decimal("2000.00")),
                allocation_pct=Decimal("76.00"),
                daily_gain=Money(Decimal("100.00")),
                symbol="AAPL",
                name="Apple Inc.",
                sector="Technology",
                asset_type="equity",
            ),
            HoldingSummary(
                instrument_id=INSTRUMENT_MSFT,
                quantity=Decimal("10"),
                average_buy_price=Money(Decimal("250.00")),
                current_price=Money(Decimal("300.00")),
                market_value=Money(Decimal("3000.00")),
                unrealized_gain=Money(Decimal("500.00")),
                allocation_pct=Decimal("24.00"),
                daily_gain=Money(Decimal("20.00")),
                symbol="MSFT",
                name="Microsoft Corporation",
                sector="Technology",
                asset_type="equity",
            ),
        ),
        holdings_missing_price=(),
        cash_balance=Money(Decimal("2500.00")),
        total_portfolio_value=Money(Decimal("15000.00")),
        sector_allocation=(("Technology", Decimal("12500.00"), Decimal("100.00")),),
    )


@pytest.mark.asyncio
async def test_get_portfolio_summary_returns_enriched_fields(test_summary: PortfolioSummary) -> None:
    fake_summary_uc = AsyncMock()
    fake_summary_uc.execute.return_value = test_summary

    app.dependency_overrides[get_current_user] = lambda: CurrentUser(
        user_id=USER_ID, role=Role.USER, token_version=1
    )
    app.dependency_overrides[get_get_portfolio_summary_use_case] = lambda: fake_summary_uc

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(f"/api/v1/portfolios/{PORTFOLIO_ID}/summary")

    assert resp.status_code == 200
    data = resp.json()
    assert data["portfolio_id"] == str(PORTFOLIO_ID)
    assert Decimal(data["cash_balance"]) == Decimal("2500.00")
    assert Decimal(data["total_portfolio_value"]) == Decimal("15000.00")
    assert len(data["holdings"]) == 2
    assert data["holdings"][0]["symbol"] == "AAPL"
    assert data["holdings"][0]["name"] == "Apple Inc."
    assert data["holdings"][0]["sector"] == "Technology"
    assert len(data["sector_allocation"]) == 1
    assert data["sector_allocation"][0]["sector"] == "Technology"

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_get_portfolio_allocation_endpoint(test_summary: PortfolioSummary) -> None:
    fake_summary_uc = AsyncMock()
    fake_summary_uc.execute.return_value = test_summary

    app.dependency_overrides[get_current_user] = lambda: CurrentUser(
        user_id=USER_ID, role=Role.USER, token_version=1
    )
    app.dependency_overrides[get_get_portfolio_summary_use_case] = lambda: fake_summary_uc

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(f"/api/v1/portfolios/{PORTFOLIO_ID}/allocation")

    assert resp.status_code == 200
    data = resp.json()
    assert data["portfolio_id"] == str(PORTFOLIO_ID)
    assert Decimal(data["total_value"]) == Decimal("15000.00")
    assert Decimal(data["cash_balance"]) == Decimal("2500.00")
    assert len(data["holdings"]) == 2
    assert data["holdings"][0]["symbol"] == "AAPL"
    assert len(data["sectors"]) == 1
    assert data["number_of_holdings"] == 2
    assert data["number_of_sectors"] == 1

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_get_portfolio_performance_endpoint(test_summary: PortfolioSummary) -> None:
    fake_summary_uc = AsyncMock()
    fake_summary_uc.execute.return_value = test_summary

    fake_tx_uc = AsyncMock()
    tx_page = MagicMock()
    tx_page.items = []
    fake_tx_uc.execute.return_value = tx_page

    app.dependency_overrides[get_current_user] = lambda: CurrentUser(
        user_id=USER_ID, role=Role.USER, token_version=1
    )
    app.dependency_overrides[get_get_portfolio_summary_use_case] = lambda: fake_summary_uc
    app.dependency_overrides[get_list_transactions_use_case] = lambda: fake_tx_uc

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(f"/api/v1/portfolios/{PORTFOLIO_ID}/performance")

    assert resp.status_code == 200
    data = resp.json()
    assert data["portfolio_id"] == str(PORTFOLIO_ID)
    assert Decimal(data["total_invested"]) == Decimal("10000.00")
    assert Decimal(data["total_portfolio_value"]) == Decimal("15000.00")
    assert Decimal(data["total_profit_loss"]) == Decimal("2500.00")
    assert len(data["history"]) >= 1

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_get_portfolio_analytics_endpoint(test_summary: PortfolioSummary) -> None:
    fake_summary_uc = AsyncMock()
    fake_summary_uc.execute.return_value = test_summary

    ai_data = {
        "analytics": {
            "health_score": 85.0,
            "diversification_score": 78.0,
            "risk_score": 45.0,
        },
        "risk_metrics": {
            "sharpe_ratio": 1.85,
            "beta": 1.05,
            "volatility_pct": 14.5,
            "max_drawdown_pct": 9.2,
            "var_95_pct": 2.1,
            "cvar_95_pct": 3.4,
        },
    }
    fake_ai_client = FakeAiServiceClient(ai_data)

    mock_session = AsyncMock()
    mock_session.get.return_value = None

    app.dependency_overrides[get_current_user] = lambda: CurrentUser(
        user_id=USER_ID, role=Role.USER, token_version=1
    )
    app.dependency_overrides[get_get_portfolio_summary_use_case] = lambda: fake_summary_uc
    app.dependency_overrides[get_ai_service_client] = lambda: fake_ai_client
    app.dependency_overrides[get_db_session] = lambda: mock_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(f"/api/v1/portfolios/{PORTFOLIO_ID}/analytics")

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ready"
    assert data["health_score"] == 85.0
    assert data["risk_metrics"]["sharpe_ratio"] == 1.85
    assert data["risk_metrics"]["volatility_pct"] == 14.5

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_get_portfolio_recommendations_endpoint(test_summary: PortfolioSummary) -> None:
    fake_summary_uc = AsyncMock()
    fake_summary_uc.execute.return_value = test_summary

    ai_data = {
        "recommendations": [
            {
                "type": "reduce_sector_exposure",
                "reason": "Technology allocation at 100% exceeds 40% concentration threshold.",
                "risk_impact": "High concentration risk",
                "expected_improvement": "Lowers portfolio beta and drawdowns",
                "confidence": 0.88,
                "affected_assets": ["AAPL", "MSFT"],
            }
        ],
        "optimization": {
            "suggested_rebalancing": [
                {
                    "symbol": "AAPL",
                    "current_weight_pct": 76.0,
                    "suggested_weight_pct": 55.0,
                    "weight_delta_pct": -21.0,
                },
                {
                    "symbol": "MSFT",
                    "current_weight_pct": 24.0,
                    "suggested_weight_pct": 45.0,
                    "weight_delta_pct": 21.0,
                },
            ]
        },
    }
    fake_ai_client = FakeAiServiceClient(ai_data)

    mock_session = AsyncMock()
    mock_session.get.return_value = None

    app.dependency_overrides[get_current_user] = lambda: CurrentUser(
        user_id=USER_ID, role=Role.USER, token_version=1
    )
    app.dependency_overrides[get_get_portfolio_summary_use_case] = lambda: fake_summary_uc
    app.dependency_overrides[get_ai_service_client] = lambda: fake_ai_client
    app.dependency_overrides[get_db_session] = lambda: mock_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(f"/api/v1/portfolios/{PORTFOLIO_ID}/recommendations")

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ready"
    assert data["overall_verdict"] == "rebalance"
    assert len(data["recommendations"]) == 1
    assert data["recommendations"][0]["type"] == "reduce_sector_exposure"
    assert len(data["suggested_rebalancing"]) == 2
    assert data["suggested_rebalancing"][0]["symbol"] == "AAPL"

    app.dependency_overrides.clear()
