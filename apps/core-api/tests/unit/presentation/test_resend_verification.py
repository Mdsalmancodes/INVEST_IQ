"""Unit tests for resend-verification cooldown, rate limiting, token invalidation,
and enumeration-safe responses."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from src.application.auth.verify_email_use_case import RequestEmailVerificationUseCase
from src.domain.auth.entities import Role, User
from src.domain.auth.value_objects import Email, UserId
from src.infrastructure.persistence.redis.clients import RedisClients, get_redis_clients
from src.infrastructure.security.verification_token_store import email_verification_store
from src.presentation.dependencies.use_cases import get_request_email_verification_use_case
from src.presentation.routers.auth_router import router as auth_router
from tests.unit.application.fakes import FakeUserRepository


class InMemoryAsyncRedis:
    """Minimal async Redis fake supporting get/set/delete/incr/expire/ttl."""

    def __init__(self) -> None:
        self._data: dict[str, str] = {}
        self._ttls: dict[str, int] = {}

    async def get(self, key: str) -> str | None:
        return self._data.get(key)

    async def set(self, key: str, value: str, ex: int | None = None) -> None:
        self._data[key] = str(value)
        if ex is not None:
            self._ttls[key] = ex

    async def delete(self, key: str) -> int:
        existed = 1 if key in self._data else 0
        self._data.pop(key, None)
        self._ttls.pop(key, None)
        return existed

    async def incr(self, key: str) -> int:
        next_val = int(self._data.get(key, "0")) + 1
        self._data[key] = str(next_val)
        return next_val

    async def expire(self, key: str, seconds: int) -> None:
        self._ttls[key] = seconds

    async def ttl(self, key: str) -> int:
        if key not in self._data:
            return -2
        return self._ttls.get(key, -1)


class SpyEmailService:
    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []

    async def send_verification_email(self, to_email: str, token: str) -> bool:
        self.sent.append((to_email, token))
        return True

    async def send_password_reset_email(self, to_email: str, token: str) -> bool:
        return True


def _build_app(
    user_repo: FakeUserRepository,
    fake_redis: InMemoryAsyncRedis,
    spy_email: SpyEmailService,
) -> FastAPI:
    app = FastAPI()
    app.include_router(auth_router)
    token_store = email_verification_store(fake_redis)  # type: ignore[arg-type]
    use_case = RequestEmailVerificationUseCase(user_repo, token_store, spy_email)  # type: ignore[arg-type]
    app.dependency_overrides[get_request_email_verification_use_case] = lambda: use_case
    app.dependency_overrides[get_redis_clients] = lambda: RedisClients(
        cache=fake_redis, broker=fake_redis, session=fake_redis  # type: ignore[arg-type]
    )
    return app


class TestResendVerificationRecovery:
    async def test_resend_verification_sends_fresh_token_and_enforces_60s_cooldown(self) -> None:
        repo = FakeUserRepository()
        now = datetime.now(UTC)
        user = User(
            id=UserId.new(),
            email=Email("pending@example.com"),
            hashed_password=None,
            full_name="Pending User",
            role=Role.USER,
            token_version=0,
            email_verified_at=None,
            created_at=now,
            updated_at=now,
        )
        await repo.save(user)

        fake_redis = InMemoryAsyncRedis()
        spy = SpyEmailService()
        app = _build_app(repo, fake_redis, spy)

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            r1 = await client.post(
                "/api/v1/auth/resend-verification",
                json={"email": "Pending@Example.com"},
            )
            assert r1.status_code == 200
            assert "Spam" in r1.json()["message"]
            assert len(spy.sent) == 1
            assert spy.sent[0][0] == "pending@example.com"

            # Immediate second attempt hits 60-second cooldown
            r2 = await client.post(
                "/api/v1/auth/request-email-verification",
                json={"email": "pending@example.com"},
            )
            assert r2.status_code == 429
            assert int(r2.headers["Retry-After"]) == 60
            assert len(spy.sent) == 1

            # Clear cooldown simulating 60s elapsed -> fresh token invalidates superseded token
            await fake_redis.delete("ratelimit:verify_resend:cooldown:pending@example.com")
            r3 = await client.post(
                "/api/v1/auth/resend-verification",
                json={"email": "pending@example.com"},
            )
            assert r3.status_code == 200
            assert len(spy.sent) == 2
            first_token, second_token = spy.sent[0][1], spy.sent[1][1]
            assert first_token != second_token

            store = email_verification_store(fake_redis)  # type: ignore[arg-type]
            assert await store.consume(first_token) is None
            assert await store.consume(second_token) == str(user.id)

    async def test_unknown_email_gets_identical_enumeration_safe_response_and_cooldown(self) -> None:
        repo = FakeUserRepository()
        fake_redis = InMemoryAsyncRedis()
        spy = SpyEmailService()
        app = _build_app(repo, fake_redis, spy)

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            r1 = await client.post(
                "/api/v1/auth/resend-verification",
                json={"email": "unknown@example.com"},
            )
            assert r1.status_code == 200
            assert "Spam" in r1.json()["message"]
            assert len(spy.sent) == 0

            r2 = await client.post(
                "/api/v1/auth/resend-verification",
                json={"email": "unknown@example.com"},
            )
            assert r2.status_code == 429
            assert int(r2.headers["Retry-After"]) == 60

