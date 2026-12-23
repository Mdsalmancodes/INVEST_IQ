"""GetOhlcvBarsUseCase — the full OHLCV bar series for an instrument,
reading from Postgres (never live-fetching from a provider on every
request — that's the background sync job's, task 7, responsibility to
keep the table populated). Falls back to a live provider fetch ONLY if
the database has no coverage at all for the requested range, so a
first-time symbol request doesn't return empty (Document 5 §11.3's
historical-backfill-on-first-request behavior), persisting what it fetches
so subsequent requests are served from Postgres.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import date, datetime, timedelta

from observability import get_logger

from src.application.market_data.instrument_resolution import get_instrument_by_symbol_or_raise
from src.application.market_data.provider_router import ProviderRouter
from src.application.market_data.validation_service import MarketDataValidationService
from src.domain.market_data.entities import OhlcvBar
from src.domain.market_data.repositories import (
    InstrumentRepository,
    OhlcvBarQuery,
    OhlcvBarRepository,
)
from src.domain.market_data.value_objects import Interval

logger = get_logger(__name__)


@dataclass(frozen=True, slots=True)
class OhlcvBarsResult:
    symbol: str
    interval: Interval
    bars: tuple[OhlcvBar, ...]
    data_completeness: str  # "complete" | "partial" - Document 5 §11.3's dataCompleteness field


class GetOhlcvBarsUseCase:
    def __init__(
        self,
        instrument_repository: InstrumentRepository,
        ohlcv_bar_repository: OhlcvBarRepository,
        provider_router: ProviderRouter,
        validation_service: MarketDataValidationService,
    ) -> None:
        self._instrument_repository = instrument_repository
        self._ohlcv_bar_repository = ohlcv_bar_repository
        self._provider_router = provider_router
        self._validation_service = validation_service

    _MAX_FETCH_ATTEMPTS = 3
    _RETRY_BASE_DELAY_SECONDS = 0.75

    async def _fetch_validated_bars_with_retry(
        self,
        instrument: object,
        symbol: str,
        interval: Interval,
        start: date,
        end: date,
        log_event: str,
    ) -> tuple[tuple[OhlcvBar, ...], bool, bool, bool]:
        """Fetch, validate, and dedupe bars with bounded exponential-backoff retries.

        Returns ``(domain_bars, fetch_succeeded, raw_non_empty, all_raw_valid)``.
        """
        last_error: Exception | None = None
        raw_bars = ()
        for attempt in range(1, self._MAX_FETCH_ATTEMPTS + 1):
            try:
                raw_bars = await self._provider_router.resolve_bars(
                    instrument.symbol, interval, start, end  # type: ignore[attr-defined]
                )
                last_error = None
                break
            except Exception as exc:
                last_error = exc
                logger.warning(
                    log_event,
                    symbol=symbol,
                    attempt=attempt,
                    error=str(exc),
                )
                if attempt < self._MAX_FETCH_ATTEMPTS:
                    await asyncio.sleep(self._RETRY_BASE_DELAY_SECONDS * (2 ** (attempt - 1)))

        if last_error is not None:
            return (), False, False, False

        valid_bars = tuple(
            bar for bar in raw_bars if self._validation_service.validate_bar(bar).is_valid
        )
        deduped_bars = self._validation_service.dedupe_bars(valid_bars)
        all_raw_valid = len(deduped_bars) == len(raw_bars)
        domain_bars = tuple(
            OhlcvBar(
                instrument_id=instrument.id,  # type: ignore[attr-defined]
                interval=bar.interval,
                bar_time=bar.bar_time,
                open=bar.open,
                high=bar.high,
                low=bar.low,
                close=bar.close,
                adjusted_close=bar.adjusted_close if bar.adjusted_close is not None else bar.close,
                volume=bar.volume,
                is_closed=bar.is_closed,
                source=bar.source,
                created_at=bar.bar_time,
            )
            for bar in deduped_bars
        )
        return domain_bars, True, bool(raw_bars), all_raw_valid

    async def execute(
        self, symbol: str, interval: Interval, start: date, end: date
    ) -> OhlcvBarsResult:
        symbol = symbol.strip().upper()
        instrument = await get_instrument_by_symbol_or_raise(self._instrument_repository, symbol)

        query = OhlcvBarQuery(
            instrument_id=instrument.id,
            interval=interval,
            start=datetime.combine(start, datetime.min.time()),
            end=datetime.combine(end, datetime.max.time()),
        )
        existing_bars = await self._ohlcv_bar_repository.query(query)

        # Case 1: No bars at all exist in the requested range
        if not existing_bars:
            domain_bars, fetch_succeeded, raw_non_empty, all_raw_valid = (
                await self._fetch_validated_bars_with_retry(
                    instrument, symbol, interval, start, end, "market_data.fetch_failed"
                )
            )
            if not fetch_succeeded:
                return OhlcvBarsResult(
                    symbol=symbol, interval=interval, bars=(), data_completeness="partial"
                )

            if domain_bars:
                await self._ohlcv_bar_repository.save_many(domain_bars)

            completeness = "complete" if (raw_non_empty and all_raw_valid) else "partial"
            return OhlcvBarsResult(
                symbol=symbol, interval=interval, bars=domain_bars, data_completeness=completeness
            )

        # Case 2: Existing bars exist in range. Check for incremental gaps.
        new_bars_added = False
        sync_complete = True
        latest_bar_date = existing_bars[-1].bar_time.date()
        today = date.today()

        # Incremental forward sync: fetch missing recent days up to today/end
        if end >= today and latest_bar_date < today:
            missing_start = latest_bar_date + timedelta(days=1)
            if missing_start <= end:
                domain_inc, fetch_ok, _, all_valid = await self._fetch_validated_bars_with_retry(
                    instrument,
                    symbol,
                    interval,
                    missing_start,
                    end,
                    "market_data.incremental_sync_failed",
                )
                if not fetch_ok or not all_valid:
                    sync_complete = False
                if domain_inc:
                    await self._ohlcv_bar_repository.save_many(domain_inc)
                    new_bars_added = True

        # Backward backfill: fetch missing earlier history before `start`
        first_bar_date = existing_bars[0].bar_time.date()
        if first_bar_date > start:
            earlier_end = first_bar_date - timedelta(days=1)
            if start <= earlier_end:
                domain_earlier, fetch_ok, _, all_valid = await self._fetch_validated_bars_with_retry(
                    instrument,
                    symbol,
                    interval,
                    start,
                    earlier_end,
                    "market_data.backfill_sync_failed",
                )
                if not fetch_ok or not all_valid:
                    sync_complete = False
                if domain_earlier:
                    await self._ohlcv_bar_repository.save_many(domain_earlier)
                    new_bars_added = True

        if new_bars_added:
            existing_bars = await self._ohlcv_bar_repository.query(query)

        return OhlcvBarsResult(
            symbol=symbol,
            interval=interval,
            bars=existing_bars,
            data_completeness="complete" if sync_complete else "partial",
        )
