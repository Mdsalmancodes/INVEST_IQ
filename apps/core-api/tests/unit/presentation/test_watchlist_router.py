"""Unit presentation tests for watchlist_router.py:
Tests CRUD, user ownership isolation, validation errors, and item operations.
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from src.application.watchlist.add_remove_watchlist_item_use_case import (
    AddWatchlistItemUseCase,
    RemoveWatchlistItemUseCase,
)
from src.application.watchlist.create_watchlist_use_case import (
    CreateWatchlistUseCase,
    DeleteWatchlistUseCase,
)
from src.application.watchlist.enrichment_service import (
    EnrichedWatchlist,
    ItemQuote,
    WatchlistEnrichmentService,
)
from src.application.watchlist.ensure_default_watchlist_use_case import (
    EnsureDefaultWatchlistUseCase,
)
from src.application.watchlist.get_watchlist_use_case import (
    GetWatchlistUseCase,
    ListWatchlistsUseCase,
)
from src.application.watchlist.update_watchlist_item_use_case import (
    UpdateWatchlistItemUseCase,
)
from src.application.watchlist.update_watchlist_use_case import (
    UpdateWatchlistUseCase,
)
from src.domain.auth.entities import Role
from src.domain.auth.value_objects import UserId
from src.domain.market_data.exceptions import InstrumentNotFoundError
from src.domain.watchlist.entities import Watchlist, WatchlistItem
from src.domain.watchlist.exceptions import (
    DuplicateWatchlistItemError,
    WatchlistItemNotFoundError,
    WatchlistNotFoundError,
    WatchlistOwnershipError,
)
from src.domain.watchlist.repositories import WatchlistPageResult
from src.domain.watchlist.value_objects import InstrumentId, WatchlistId, WatchlistItemId
from src.presentation.dependencies.auth import CurrentUser, get_current_user
from src.presentation.dependencies.watchlist_use_cases import (
    get_add_watchlist_item_use_case,
    get_create_watchlist_use_case,
    get_delete_watchlist_use_case,
    get_ensure_default_watchlist_use_case,
    get_get_watchlist_use_case,
    get_list_watchlists_use_case,
    get_remove_watchlist_item_use_case,
    get_update_watchlist_item_use_case,
    get_update_watchlist_use_case,
    get_watchlist_enrichment_service,
)
from src.presentation.routers.watchlist_router import router as watchlist_router

test_app = FastAPI()
test_app.include_router(watchlist_router)

USER_A_ID = UserId(uuid.uuid4())
USER_B_ID = UserId(uuid.uuid4())
WATCHLIST_ID = WatchlistId(uuid.uuid4())
ITEM_ID = WatchlistItemId(uuid.uuid4())
INSTRUMENT_ID = InstrumentId(uuid.uuid4())


def _make_watchlist(user_id: str, watchlist_id: WatchlistId | None = None) -> Watchlist:
    w = Watchlist.create(user_id=user_id, name="Tech Stocks", is_default=True)
    if watchlist_id is not None:
        w.id = watchlist_id
    return w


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


class TestWatchlistRouter:
    async def test_create_watchlist_success(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_use_case = AsyncMock(spec=CreateWatchlistUseCase)
        created = _make_watchlist(str(USER_A_ID), WATCHLIST_ID)
        mock_use_case.execute.return_value = created

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_create_watchlist_use_case] = lambda: mock_use_case

        response = await client.post(
            "/api/v1/watchlists",
            json={"name": "Tech Stocks", "is_default": True},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["id"] == str(WATCHLIST_ID)
        assert data["name"] == "Tech Stocks"
        assert data["is_default"] is True

    async def test_create_watchlist_unauthenticated(self, client: AsyncClient) -> None:
        response = await client.post(
            "/api/v1/watchlists",
            json={"name": "Tech Stocks"},
        )
        assert response.status_code == 401

    async def test_list_watchlists_for_user(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_ensure = AsyncMock(spec=EnsureDefaultWatchlistUseCase)
        mock_list = AsyncMock(spec=ListWatchlistsUseCase)
        w1 = _make_watchlist(str(USER_A_ID))
        mock_list.execute.return_value = WatchlistPageResult(
            items=(w1,), total_count=1, page=1, page_size=20
        )

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_ensure_default_watchlist_use_case] = lambda: mock_ensure
        test_app.dependency_overrides[get_list_watchlists_use_case] = lambda: mock_list

        response = await client.get("/api/v1/watchlists")
        assert response.status_code == 200
        data = response.json()
        assert data["total_count"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["name"] == "Tech Stocks"

    async def test_get_watchlist_ownership_isolation(
        self, client: AsyncClient, current_user_b: CurrentUser
    ) -> None:
        mock_get = AsyncMock(spec=GetWatchlistUseCase)
        mock_get.execute.side_effect = WatchlistOwnershipError(
            f"User {USER_B_ID} does not own watchlist {WATCHLIST_ID}"
        )

        test_app.dependency_overrides[get_current_user] = lambda: current_user_b
        test_app.dependency_overrides[get_get_watchlist_use_case] = lambda: mock_get

        response = await client.get(f"/api/v1/watchlists/{WATCHLIST_ID}")
        assert response.status_code == 403

    async def test_get_watchlist_not_found(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_get = AsyncMock(spec=GetWatchlistUseCase)
        mock_get.execute.side_effect = WatchlistNotFoundError(f"No watchlist {WATCHLIST_ID}")

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_get_watchlist_use_case] = lambda: mock_get

        response = await client.get(f"/api/v1/watchlists/{WATCHLIST_ID}")
        assert response.status_code == 404

    async def test_get_watchlist_enriched_success(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_get = AsyncMock(spec=GetWatchlistUseCase)
        mock_enrich = AsyncMock(spec=WatchlistEnrichmentService)
        w = _make_watchlist(str(USER_A_ID), WATCHLIST_ID)
        item = WatchlistItem(
            id=ITEM_ID,
            instrument_id=INSTRUMENT_ID,
            position=0,
            is_pinned=False,
            added_at=datetime.now(UTC),
        )
        w.items.append(item)
        mock_get.execute.return_value = w

        mock_enrich.enrich.return_value = EnrichedWatchlist(
            watchlist=w,
            quotes_by_item_id={
                str(ITEM_ID): ItemQuote(
                    instrument_id=INSTRUMENT_ID,
                    symbol="RELIANCE.NS",
                    price=Decimal("1226.00"),
                    previous_close=Decimal("1200.00"),
                    daily_change=Decimal("26.00"),
                    daily_change_pct=Decimal("2.17"),
                    source="live",
                    is_delayed=False,
                    last_updated=None,
                    error=None,
                )
            },
            market_status="open",
        )

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_get_watchlist_use_case] = lambda: mock_get
        test_app.dependency_overrides[get_watchlist_enrichment_service] = lambda: mock_enrich

        response = await client.get(f"/api/v1/watchlists/{WATCHLIST_ID}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(WATCHLIST_ID)
        assert data["market_status"] == "open"
        assert len(data["items"]) == 1
        item_data = data["items"][0]
        assert item_data["symbol"] == "RELIANCE.NS"
        assert item_data["quote"]["price"] == "1226.00"
        assert item_data["quote"]["daily_change"] == "26.00"
        assert item_data["quote"]["daily_change_pct"] == "2.17"

    async def test_add_watchlist_item_success(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_add = AsyncMock(spec=AddWatchlistItemUseCase)
        new_item = WatchlistItem(
            id=ITEM_ID,
            instrument_id=INSTRUMENT_ID,
            position=0,
            is_pinned=False,
            added_at=datetime.now(UTC),
        )
        mock_add.execute.return_value = new_item

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_add_watchlist_item_use_case] = lambda: mock_add

        response = await client.post(
            f"/api/v1/watchlists/{WATCHLIST_ID}/items",
            json={"symbol": "RELIANCE.NS"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["id"] == str(ITEM_ID)
        assert data["symbol"] == "RELIANCE.NS"

    async def test_add_watchlist_item_duplicate_conflict(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_add = AsyncMock(spec=AddWatchlistItemUseCase)
        mock_add.execute.side_effect = DuplicateWatchlistItemError("Instrument already in watchlist")

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_add_watchlist_item_use_case] = lambda: mock_add

        response = await client.post(
            f"/api/v1/watchlists/{WATCHLIST_ID}/items",
            json={"symbol": "RELIANCE.NS"},
        )
        assert response.status_code == 409

    async def test_add_watchlist_item_unknown_symbol(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_add = AsyncMock(spec=AddWatchlistItemUseCase)
        mock_add.execute.side_effect = InstrumentNotFoundError("No instrument NONEXISTENT")

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_add_watchlist_item_use_case] = lambda: mock_add

        response = await client.post(
            f"/api/v1/watchlists/{WATCHLIST_ID}/items",
            json={"symbol": "NONEXISTENT"},
        )
        assert response.status_code == 404

    async def test_remove_watchlist_item_ownership_isolation(
        self, client: AsyncClient, current_user_b: CurrentUser
    ) -> None:
        mock_remove = AsyncMock(spec=RemoveWatchlistItemUseCase)
        mock_remove.execute.side_effect = WatchlistOwnershipError("Forbidden")

        test_app.dependency_overrides[get_current_user] = lambda: current_user_b
        test_app.dependency_overrides[get_remove_watchlist_item_use_case] = lambda: mock_remove

        response = await client.delete(f"/api/v1/watchlists/{WATCHLIST_ID}/items/{ITEM_ID}")
        assert response.status_code == 403

    async def test_remove_watchlist_item_success(
        self, client: AsyncClient, current_user_a: CurrentUser
    ) -> None:
        mock_remove = AsyncMock(spec=RemoveWatchlistItemUseCase)

        test_app.dependency_overrides[get_current_user] = lambda: current_user_a
        test_app.dependency_overrides[get_remove_watchlist_item_use_case] = lambda: mock_remove

        response = await client.delete(f"/api/v1/watchlists/{WATCHLIST_ID}/items/{ITEM_ID}")
        assert response.status_code == 204
