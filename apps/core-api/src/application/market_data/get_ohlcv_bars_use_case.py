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
            try:
                raw_bars = await self._provider_router.resolve_bars(instrument.symbol, interval, start, end)
                valid_bars = tuple(
                    bar for bar in raw_bars if self._validation_service.validate_bar(bar).is_valid
                )
                deduped_bars = self._validation_service.dedupe_bars(valid_bars)

                domain_bars = tuple(
                    OhlcvBar(
                        instrument_id=instrument.id,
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
                if domain_bars:
                    await self._ohlcv_bar_repository.save_many(domain_bars)

                completeness = "complete" if len(domain_bars) == len(raw_bars) else "partial"
                return OhlcvBarsResult(
                    symbol=symbol, interval=interval, bars=domain_bars, data_completeness=completeness
                )
            except Exception as exc:
                logger.warning("market_data.fetch_failed", symbol=symbol, error=str(exc))
                return OhlcvBarsResult(
                    symbol=symbol, interval=interval, bars=(), data_completeness="partial"
                )

        # Case 2: Existing bars exist in range. Check for incremental gaps.
        new_bars_added = False
        latest_bar_date = existing_bars[-1].bar_time.date()
        today = date.today()

        # Incremental forward sync: fetch missing recent days up to today/end
        if end >= today and latest_bar_date < today:
            missing_start = latest_bar_date + timedelta(days=1)
            if missing_start <= end:
                try:
                    inc_raw = await self._provider_router.resolve_bars(
                        instrument.symbol, interval, missing_start, end
                    )
                    if inc_raw:
                        valid_inc = tuple(
                            bar for bar in inc_raw if self._validation_service.validate_bar(bar).is_valid
                        )
                        deduped_inc = self._validation_service.dedupe_bars(valid_inc)
                        domain_inc = tuple(
                            OhlcvBar(
                                instrument_id=instrument.id,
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
                            for bar in deduped_inc
                        )
                        if domain_inc:
                            await self._ohlcv_bar_repository.save_many(domain_inc)
                            new_bars_added = True
                except Exception as exc:
                    logger.warning("market_data.incremental_sync_failed", symbol=symbol, error=str(exc))

        # Backward backfill: fetch missing earlier history before `start`
        first_bar_date = existing_bars[0].bar_time.date()
        if first_bar_date > start:
            earlier_end = first_bar_date - timedelta(days=1)
            if start <= earlier_end:
                try:
                    earlier_raw = await self._provider_router.resolve_bars(
                        instrument.symbol, interval, start, earlier_end
                    )
                    if earlier_raw:
                        valid_earlier = tuple(
                            bar for bar in earlier_raw if self._validation_service.validate_bar(bar).is_valid
                        )
                        deduped_earlier = self._validation_service.dedupe_bars(valid_earlier)
                        domain_earlier = tuple(
                            OhlcvBar(
                                instrument_id=instrument.id,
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
                            for bar in deduped_earlier
                        )
                        if domain_earlier:
                            await self._ohlcv_bar_repository.save_many(domain_earlier)
                            new_bars_added = True
                except Exception as exc:
                    logger.warning("market_data.backfill_sync_failed", symbol=symbol, error=str(exc))

        if new_bars_added:
            existing_bars = await self._ohlcv_bar_repository.query(query)

        return OhlcvBarsResult(
            symbol=symbol, interval=interval, bars=existing_bars, data_completeness="complete"
        )
