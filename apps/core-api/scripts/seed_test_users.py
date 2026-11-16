"""Repeatable test user seed script for E2E tests in investiq_test.

Ensures:
- test_user_a@investiq.test (password: Password123!) with verified email and default watchlist containing RELIANCE.NS.
- test_user_b@investiq.test (password: Password123!) with verified email and default empty watchlist for tenant isolation testing.

Strictly restricted to databases ending in /investiq_test.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import datetime, timezone

from sqlalchemy import select

from src.config import get_settings
from src.domain.auth.value_objects import PlaintextPassword
from src.infrastructure.persistence.postgres.models import UserModel
from src.infrastructure.persistence.postgres.portfolio_models import InstrumentModel
from src.infrastructure.persistence.postgres.session import get_session_factory
from src.infrastructure.persistence.postgres.watchlist_models import (
    WatchlistItemModel,
    WatchlistModel,
)
from src.infrastructure.security.password_hasher import Argon2PasswordHasher


async def seed_test_users() -> None:
    settings = get_settings()
    db_url = str(settings.database_url)

    # Unconditional safety check: refuse to run on any database other than investiq_test
    if not db_url.endswith("/investiq_test"):
        raise RuntimeError(
            f"Safety check failed: database URL does not end with '/investiq_test'. "
            f"Refusing to seed any other database."
        )

    hasher = Argon2PasswordHasher()
    hashed_password = hasher.hash(PlaintextPassword("Password123!")).value
    now = datetime.now(timezone.utc)
    session_factory = get_session_factory()

    async with session_factory() as session:
        # 1. Fetch RELIANCE.NS instrument
        reliance_stmt = select(InstrumentModel).where(InstrumentModel.symbol == "RELIANCE.NS")
        reliance_result = await session.execute(reliance_stmt)
        reliance_instrument = reliance_result.scalar_one_or_none()

        if not reliance_instrument:
            raise RuntimeError(
                "RELIANCE.NS instrument not found in database. Seed instruments before running test user seed."
            )

        # 2. Seed User A
        stmt_a = select(UserModel).where(UserModel.email == "test_user_a@investiq.test")
        result_a = await session.execute(stmt_a)
        user_a = result_a.scalar_one_or_none()

        if not user_a:
            user_a = UserModel(
                id=uuid.uuid4(),
                email="test_user_a@investiq.test",
                hashed_password=hashed_password,
                full_name="Test User A",
                role="user",
                email_verified_at=now,
            )
            session.add(user_a)
            await session.flush()
            print("  Created user: test_user_a@investiq.test")
        else:
            user_a.hashed_password = hashed_password
            user_a.email_verified_at = now
            print("  Updated user: test_user_a@investiq.test")

        # Ensure User A default watchlist with RELIANCE.NS
        wl_stmt_a = select(WatchlistModel).where(
            WatchlistModel.user_id == user_a.id,
            WatchlistModel.is_default == True,  # noqa: E712
        )
        wl_res_a = await session.execute(wl_stmt_a)
        wl_a = wl_res_a.scalar_one_or_none()

        if not wl_a:
            wl_a = WatchlistModel(
                id=uuid.uuid4(),
                user_id=user_a.id,
                name="My Watchlist",
                is_default=True,
            )
            session.add(wl_a)
            await session.flush()
            print("  Created default watchlist for User A")

        # Check if RELIANCE.NS is in User A's watchlist
        item_stmt = select(WatchlistItemModel).where(
            WatchlistItemModel.watchlist_id == wl_a.id,
            WatchlistItemModel.instrument_id == reliance_instrument.id,
        )
        item_res = await session.execute(item_stmt)
        if not item_res.scalar_one_or_none():
            item_a = WatchlistItemModel(
                id=uuid.uuid4(),
                watchlist_id=wl_a.id,
                instrument_id=reliance_instrument.id,
                position=0,
                is_pinned=False,
            )
            session.add(item_a)
            print("  Added RELIANCE.NS to User A watchlist")

        # 3. Seed User B
        stmt_b = select(UserModel).where(UserModel.email == "test_user_b@investiq.test")
        result_b = await session.execute(stmt_b)
        user_b = result_b.scalar_one_or_none()

        if not user_b:
            user_b = UserModel(
                id=uuid.uuid4(),
                email="test_user_b@investiq.test",
                hashed_password=hashed_password,
                full_name="Test User B",
                role="user",
                email_verified_at=now,
            )
            session.add(user_b)
            await session.flush()
            print("  Created user: test_user_b@investiq.test")
        else:
            user_b.hashed_password = hashed_password
            user_b.email_verified_at = now
            print("  Updated user: test_user_b@investiq.test")

        # Ensure User B default watchlist (empty)
        wl_stmt_b = select(WatchlistModel).where(
            WatchlistModel.user_id == user_b.id,
            WatchlistModel.is_default == True,  # noqa: E712
        )
        wl_res_b = await session.execute(wl_stmt_b)
        wl_b = wl_res_b.scalar_one_or_none()

        if not wl_b:
            wl_b = WatchlistModel(
                id=uuid.uuid4(),
                user_id=user_b.id,
                name="My Watchlist",
                is_default=True,
            )
            session.add(wl_b)
            await session.flush()
            print("  Created empty default watchlist for User B")

        await session.commit()

    print("[seed_test_users] Successfully seeded test users in investiq_test.")


if __name__ == "__main__":
    asyncio.run(seed_test_users())

