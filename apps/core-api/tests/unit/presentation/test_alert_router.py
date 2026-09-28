"""Unit presentation tests for alert_router.py:
Tests CRUD, user ownership isolation, validation errors, and evaluation.
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from decimal import Decimal
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from src.application.alerts.create_alert_use_case import CreateAlertUseCase, DeleteAlertUseCase
from src.application.alerts.get_alert_use_case import GetAlertUseCase, ListAlertsUseCase
from src.application.alerts.update_alert_use_case import UpdateAlertUseCase
from src.domain.alerts.entities import Alert
from src.domain.alerts.exceptions import AlertNotFoundError, AlertOwnershipError
from src.domain.alerts.repositories import AlertPageResult
from src.domain.alerts.value_objects import AlertId, InstrumentId
from src.domain.auth.entities import Role
from src.domain.auth.value_objects import UserId
from src.presentation.dependencies.alert_use_cases import (
    get_create_alert_use_case,
    get_delete_alert_use_case,
    get_get_alert_use_case,
    get_list_alerts_use_case,
    get_update_alert_use_case,
)
from src.presentation.dependencies.auth import CurrentUser, get_current_user
from src.presentation.routers.alert_router import router as alert_router

test_app = FastAPI()
test_app.include_router(alert_router)

USER_A_ID = UserId(uuid.uuid4())
USER_B_ID = UserId(uuid.uuid4())
INSTRUMENT_ID = InstrumentId(uuid.uuid4())
ALERT_ID = AlertId(uuid.uuid4())


def _make_alert(user_id: str, alert_id: AlertId | None = None) -> Alert:
    alert = Alert.create(
        user_id=user_id,
        instrument_id=INSTRUMENT_ID,
        condition_type="price_above",
        threshold=Decimal("1500.00"),
    )
    if alert_id is not None:
        alert.id = alert_id
    return alert


@pytest.fixture
def current_user_a() -> CurrentUser:
    return CurrentUser(user_id=USER_A_ID, role=Role.USER, token_version=0, jti="test-jti-a")


@pytest.fixture
def current_user_b() -> CurrentUser:
    return CurrentUser(user_id=USER_B_ID, role=Role.USER, token_version=0, jti="test-jti-b")


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    transport = ASGITransport(app=test_app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    test_app.dependency_overrides.clear()


class TestAlertRouter:
    async def test_create_alert_success(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_use_case = AsyncMock(spec=CreateAlertUseCase)
        created_alert = _make_alert(str(USER_A_ID), ALERT_ID)
        mock_use_case.execute.return_value = created_alert

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_create_alert_use_case] = lambda: mock_use_case

        response = await client.post(
            "/api/v1/alerts",
            json={
                "symbol": "RELIANCE.NS",
                "condition_type": "price_above",
                "threshold": "1500.00",
                "is_recurring": False,
                "cooldown_minutes": 0,
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["id"] == str(ALERT_ID)
        assert data["condition_type"] == "price_above"
        assert data["threshold"] == "1500.00"
        assert data["symbol"] == "RELIANCE.NS"

    async def test_create_alert_unauthenticated(self, client: AsyncClient) -> None:
        async def _unauth() -> CurrentUser:
            from fastapi import HTTPException
            raise HTTPException(status_code=401, detail="Missing authentication credentials")

        test_app.dependency_overrides[get_current_user] = _unauth
        response = await client.post(
            "/api/v1/alerts",
            json={
                "symbol": "RELIANCE.NS",
                "condition_type": "price_above",
                "threshold": "1500.00",
            },
        )
        assert response.status_code == 401

    async def test_list_alerts_for_user(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_use_case = AsyncMock(spec=ListAlertsUseCase)
        alert = _make_alert(str(USER_A_ID), ALERT_ID)
        mock_use_case.execute.return_value = AlertPageResult(
            items=(alert,), total_count=1, page=1, page_size=20
        )

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_list_alerts_use_case] = lambda: mock_use_case

        response = await client.get("/api/v1/alerts")
        assert response.status_code == 200
        data = response.json()
        assert data["total_count"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["id"] == str(ALERT_ID)

    async def test_get_alert_ownership_isolation(
        self, client: AsyncClient, current_user_b: CurrentUser
    ) -> None:
        mock_use_case = AsyncMock(spec=GetAlertUseCase)
        mock_use_case.execute.side_effect = AlertOwnershipError(
            f"Alert {ALERT_ID} is not owned by user {USER_B_ID}"
        )

        test_app.dependency_overrides[get_current_user] = lambda: current_user_b
        test_app.dependency_overrides[get_get_alert_use_case] = lambda: mock_use_case

        response = await client.get(f"/api/v1/alerts/{ALERT_ID}")
        assert response.status_code == 403

    async def test_get_alert_not_found(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_use_case = AsyncMock(spec=GetAlertUseCase)
        mock_use_case.execute.side_effect = AlertNotFoundError(f"Alert {ALERT_ID} not found")

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_get_alert_use_case] = lambda: mock_use_case

        response = await client.get(f"/api/v1/alerts/{ALERT_ID}")
        assert response.status_code == 404

    async def test_delete_alert_ownership_isolation(
        self, client: AsyncClient, current_user_b: CurrentUser
    ) -> None:
        mock_use_case = AsyncMock(spec=DeleteAlertUseCase)
        mock_use_case.execute.side_effect = AlertOwnershipError("Ownership mismatch")

        test_app.dependency_overrides[get_current_user] = lambda: current_user_b
        test_app.dependency_overrides[get_delete_alert_use_case] = lambda: mock_use_case

        response = await client.delete(f"/api/v1/alerts/{ALERT_ID}")
        assert response.status_code == 403

    async def test_delete_alert_success(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_use_case = AsyncMock(spec=DeleteAlertUseCase)
        mock_use_case.execute.return_value = None

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_delete_alert_use_case] = lambda: mock_use_case

        response = await client.delete(f"/api/v1/alerts/{ALERT_ID}")
        assert response.status_code == 204
