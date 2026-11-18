"""Fake in-memory VerificationTokenStore for unit-testing email verification
and password reset use cases without real Redis."""

from __future__ import annotations

from src.infrastructure.security.refresh_token_generator import (
    generate_refresh_token,
    hash_refresh_token,
)


class FakeVerificationTokenStore:
    """Implements the same interface and superseded-token invalidation semantics
    as VerificationTokenStore without needing a real Redis connection."""

    def __init__(self) -> None:
        self._store: dict[str, str] = {}
        self._active_by_user: dict[str, str] = {}

    async def issue(self, user_id: str) -> str:
        previous_hash = self._active_by_user.get(user_id)
        if previous_hash is not None:
            self._store.pop(previous_hash, None)
        raw_token = generate_refresh_token()
        token_hash = hash_refresh_token(raw_token)
        self._store[token_hash] = user_id
        self._active_by_user[user_id] = token_hash
        return raw_token

    async def consume(self, raw_token: str) -> str | None:
        token_hash = hash_refresh_token(raw_token)
        user_id = self._store.pop(token_hash, None)
        if user_id is not None and self._active_by_user.get(user_id) == token_hash:
            del self._active_by_user[user_id]
        return user_id
