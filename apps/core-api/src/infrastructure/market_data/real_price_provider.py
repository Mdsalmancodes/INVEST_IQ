"""RealPriceProvider — implements Portfolio's PriceProvider Protocol
(src.application.portfolio.price_provider.PriceProvider), backed by the
Market Data Foundation's OhlcvBarRepository. This is the upgrade
NullPriceProvider's own docstring specified exactly: "once Document 8 §24
is implemented, replace this class with one backed by ohlcv_bars (latest
closed bar = current price, previous trading day's close =
previous_close) — no change needed to PortfolioCalculationService or any
use case, since they only depend on the PriceProvider Protocol."

Per Portfolio's PriceProvider contract: returns None (never raises) when
no price is available, so PortfolioCalculationService's existing
graceful-degradation logic (holdings_missing_price) continues to work
unchanged for instruments this phase's market data hasn't covered yet.
"""

from __future__ import annotations

from typing import Any

from src.domain.market_data.repositories import InstrumentRepository, OhlcvBarQuery, OhlcvBarRepository
from src.domain.market_data.value_objects import Interval
from src.domain.portfolio.value_objects import InstrumentId, Money


class RealPriceProvider:
    def __init__(
        self,
        ohlcv_bar_repository: OhlcvBarRepository,
        instrument_repository: InstrumentRepository | None = None,
        get_current_price_use_case: Any | None = None,
    ) -> None:
        self._ohlcv_bar_repository = ohlcv_bar_repository
        self._instrument_repository = instrument_repository
        self._get_current_price_use_case = get_current_price_use_case

    async def get_current_price(self, instrument_id: InstrumentId) -> Money | None:
        # 1. First attempt: live market quote provider/cache if wired
        if self._instrument_repository is not None and self._get_current_price_use_case is not None:
            try:
                inst = await self._instrument_repository.get_by_id(instrument_id)
                if inst is not None:
                    quote = await self._get_current_price_use_case.execute(inst.symbol)
                    if quote and quote.price:
                        return Money(quote.price.amount)
            except Exception:
                pass

        # 2. Fallback: database OHLCV closed bars
        latest_bar = await self._ohlcv_bar_repository.get_latest_closed_bar(
            instrument_id, Interval.ONE_DAY
        )
        if latest_bar is not None:
            return Money(latest_bar.adjusted_close.amount)

        return None

    async def get_previous_close(self, instrument_id: InstrumentId) -> Money | None:
        # 1. First attempt: live market quote provider/cache if wired
        if self._instrument_repository is not None and self._get_current_price_use_case is not None:
            try:
                inst = await self._instrument_repository.get_by_id(instrument_id)
                if inst is not None:
                    quote = await self._get_current_price_use_case.execute(inst.symbol)
                    if quote and quote.previous_close:
                        return Money(quote.previous_close.amount)
            except Exception:
                pass

        # 2. Fallback: database OHLCV closed bars
        query = OhlcvBarQuery(instrument_id=instrument_id, interval=Interval.ONE_DAY)
        bars = await self._ohlcv_bar_repository.query(query)
        if len(bars) >= 2:
            last_two = bars[-2:]
            return Money(last_two[0].adjusted_close.amount)

        return None

