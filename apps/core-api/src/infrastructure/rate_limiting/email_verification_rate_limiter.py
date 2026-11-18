"""Redis-backed cooldown and rate limiting for verification email resend requests.

Enforces:
- 60-second per-email cooldown (applied uniformly regardless of whether an
  account exists so timing/status never leaks account enumeration).
- Hourly per-email cap (5 resends per hour) to prevent inbox flooding.
- Per-IP abuse cap (15 requests per 15 minutes).
"""

from __future__ import annotations

from dataclasses import dataclass

from redis.asyncio import Redis

_COOLDOWN_KEY_PREFIX = "ratelimit:verify_resend:cooldown:"
_HOURLY_EMAIL_KEY_PREFIX = "ratelimit:verify_resend:hourly:"
_IP_KEY_PREFIX = "ratelimit:verify_resend:ip:"

RESEND_COOLDOWN_SECONDS = 60
RESEND_HOURLY_EMAIL_LIMIT = 5
RESEND_HOURLY_WINDOW_SECONDS = 60 * 60
RESEND_IP_LIMIT = 15
RESEND_IP_WINDOW_SECONDS = 15 * 60


@dataclass(frozen=True, slots=True)
class ResendRateLimitResult:
    allowed: bool
    retry_after_seconds: int = 0
    reason: str = ""


class EmailVerificationRateLimiter:
    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    async def check_and_consume(
        self, normalized_email: str, client_ip: str | None
    ) -> ResendRateLimitResult:
        # 1. Per-IP abuse protection
        if client_ip:
            ip_key = f"{_IP_KEY_PREFIX}{client_ip}"
            ip_count = await self._redis.incr(ip_key)
            if ip_count == 1:
                await self._redis.expire(ip_key, RESEND_IP_WINDOW_SECONDS)
            if ip_count > RESEND_IP_LIMIT:
                ttl = max(int(await self._redis.ttl(ip_key)), 1)
                return ResendRateLimitResult(
                    allowed=False,
                    retry_after_seconds=ttl,
                    reason="Too many verification requests from this network. Please try again later.",
                )

        # 2. Per-email 60-second cooldown (enumeration-safe: always keyed by email)
        cooldown_key = f"{_COOLDOWN_KEY_PREFIX}{normalized_email}"
        existing_ttl = int(await self._redis.ttl(cooldown_key))
        if existing_ttl > 0:
            return ResendRateLimitResult(
                allowed=False,
                retry_after_seconds=existing_ttl,
                reason=f"Please wait {existing_ttl} seconds before requesting another verification email.",
            )

        # 3. Hourly per-email cap
        hourly_key = f"{_HOURLY_EMAIL_KEY_PREFIX}{normalized_email}"
        hourly_count = await self._redis.incr(hourly_key)
        if hourly_count == 1:
            await self._redis.expire(hourly_key, RESEND_HOURLY_WINDOW_SECONDS)
        if hourly_count > RESEND_HOURLY_EMAIL_LIMIT:
            ttl = max(int(await self._redis.ttl(hourly_key)), 60)
            return ResendRateLimitResult(
                allowed=False,
                retry_after_seconds=ttl,
                reason="Too many verification emails requested recently. Please wait and check your Inbox, Spam, or Junk folder.",
            )

        # Record 60-second cooldown atomically
        await self._redis.set(cooldown_key, "1", ex=RESEND_COOLDOWN_SECONDS)
        return ResendRateLimitResult(allowed=True, retry_after_seconds=0)

