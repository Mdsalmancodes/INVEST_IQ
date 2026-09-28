"""GetMarketStatusUseCase — NEW addition per the founder's explicit Phase 4
"Market Status API" requirement (no such endpoint exists in the frozen
Document 4 catalog; consistent with how Portfolio's /summary endpoint was
added in Phase 3 for a founder-requested capability the frozen catalog
didn't yet have).

Computes US equity market session status (NYSE/NASDAQ hours, the only
market this phase's instrument universe covers — Document 3 §8.1's
`instruments.exchange` values used elsewhere in this codebase are all
NASDAQ) using standard trading hours. Does NOT account for market
holidays (a real holiday calendar is a disclosed simplification, not
built this phase — the founder's requirement was "Market Status API" as
a capability, not a fully holiday-aware implementation, and this is
lower-risk to defer than the calculation/provider logic).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

_EXCHANGE_CONFIGS: dict[str, tuple[ZoneInfo, time, time]] = {
    "NYSE": (ZoneInfo("America/New_York"), time(9, 30), time(16, 0)),
    "NASDAQ": (ZoneInfo("America/New_York"), time(9, 30), time(16, 0)),
    "US": (ZoneInfo("America/New_York"), time(9, 30), time(16, 0)),
    "NSE": (ZoneInfo("Asia/Kolkata"), time(9, 15), time(15, 30)),
    "BSE": (ZoneInfo("Asia/Kolkata"), time(9, 15), time(15, 30)),
    "INDIA": (ZoneInfo("Asia/Kolkata"), time(9, 15), time(15, 30)),
}

_DEFAULT_CONFIG = (ZoneInfo("America/New_York"), time(9, 30), time(16, 0))


@dataclass(frozen=True, slots=True)
class MarketStatusResult:
    is_open: bool
    session: str  # "open" | "closed" | "pre-market" | "after-hours"
    as_of: datetime
    next_open: datetime | None


class GetMarketStatusUseCase:
    def execute(self, exchange: str | None = None) -> MarketStatusResult:
        tz, open_time, close_time = (
            _EXCHANGE_CONFIGS.get(exchange.upper().strip(), _DEFAULT_CONFIG)
            if exchange
            else _DEFAULT_CONFIG
        )
        now_utc = datetime.now(UTC)
        now_market_tz = now_utc.astimezone(tz)
        current_time = now_market_tz.time()
        is_weekday = now_market_tz.weekday() < 5  # Mon-Fri

        if is_weekday and open_time <= current_time < close_time:
            return MarketStatusResult(is_open=True, session="open", as_of=now_utc, next_open=None)

        session = "closed"
        if is_weekday and current_time < open_time:
            session = "pre-market"
        elif is_weekday and current_time >= close_time:
            session = "after-hours"

        next_open = self._compute_next_open(now_market_tz, open_time)
        return MarketStatusResult(
            is_open=False, session=session, as_of=now_utc, next_open=next_open
        )

    def _compute_next_open(self, now_market_tz: datetime, open_time: time) -> datetime:
        # Start from today's market-open time in market-local time, then
        # advance forward (at least one day if today's open has already
        # passed) until we land on a weekday.
        candidate = now_market_tz.replace(
            hour=open_time.hour, minute=open_time.minute, second=0, microsecond=0
        )
        if now_market_tz.time() >= open_time:
            candidate += timedelta(days=1)
        while candidate.weekday() >= 5:  # skip weekends (no holiday calendar - disclosed above)
            candidate += timedelta(days=1)
        return candidate.astimezone(UTC)
