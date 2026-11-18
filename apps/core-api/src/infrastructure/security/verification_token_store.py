"""Single-purpose token generation for email verification and password
reset links — same opaque-token-plus-hash pattern as refresh tokens
(Document 3 §7.4), stored in Redis (redis-session, Document 3 §7.7).

Every newly issued token for a given (purpose, user_id) immediately invalidates
any previously issued active token for that same (purpose, user_id), ensuring
superseded verification or reset links can no longer be used.
"""

from __future__ import annotations

from redis.asyncio import Redis

from src.infrastructure.security.refresh_token_generator import (
    generate_refresh_token,
    hash_refresh_token,
)

_EMAIL_VERIFICATION_TTL_SECONDS = 24 * 60 * 60  # 24 hours
_PASSWORD_RESET_TTL_SECONDS = 60 * 60  # 1 hour


class VerificationTokenStore:
    """Generic Redis-backed store for {purpose}:{token_hash} -> user_id."""

    def __init__(self, redis: Redis, *, key_prefix: str, ttl_seconds: int) -> None:
        self._redis = redis
        self._key_prefix = key_prefix
        self._ttl_seconds = ttl_seconds

    def _key(self, token_hash: str) -> str:
        return f"{self._key_prefix}:{token_hash}"

    def _active_user_key(self, user_id: str) -> str:
        return f"{self._key_prefix}:active:{user_id}"

    async def issue(self, user_id: str) -> str:
        """Issues a fresh single-use opaque token and invalidates any superseded
        active token previously issued for the same user and purpose."""
        active_key = self._active_user_key(user_id)
        previous_hash = await self._redis.get(active_key)
        if previous_hash:
            await self._redis.delete(self._key(str(previous_hash)))

        raw_token = generate_refresh_token()
        token_hash = hash_refresh_token(raw_token)
        await self._redis.set(self._key(token_hash), user_id, ex=self._ttl_seconds)
        await self._redis.set(active_key, token_hash, ex=self._ttl_seconds)
        return raw_token

    async def consume(self, raw_token: str) -> str | None:
        """Looks up and DELETES the token (single-use semantics). Returns the
        associated user_id, or None if unknown/expired/superseded/already used."""
        token_hash = hash_refresh_token(raw_token)
        key = self._key(token_hash)
        user_id = await self._redis.get(key)
        if user_id is None:
            return None
        await self._redis.delete(key)

        active_key = self._active_user_key(str(user_id))
        current_active = await self._redis.get(active_key)
        if current_active == token_hash:
            await self._redis.delete(active_key)
        return str(user_id)


def email_verification_store(redis: Redis) -> VerificationTokenStore:
    return VerificationTokenStore(
        redis, key_prefix="verify_email", ttl_seconds=_EMAIL_VERIFICATION_TTL_SECONDS
    )


def password_reset_store(redis: Redis) -> VerificationTokenStore:
    return VerificationTokenStore(
        redis, key_prefix="reset_password", ttl_seconds=_PASSWORD_RESET_TTL_SECONDS
    )
