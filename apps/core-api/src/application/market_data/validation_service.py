"""MarketDataValidationService — Document 5 §11.2 stage 2 (Validate &
Dedupe): "Reject bars with null/negative prices, volume anomalies beyond N
standard deviations (circuit breaker against vendor data glitches
propagating into predictions)."

This sits between a raw provider BarResult/QuoteResult and persistence —
the ingestion pipeline (background sync, task 7) and any use case that
persists provider-sourced data both call this before writing anything,
so a single vendor glitch can never silently corrupt stored data.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Literal

from src.application.market_data.provider import BarResult, QuoteResult

# Document 5 §11.2's "N standard deviations" threshold — a fixed multiplier
# applied to the AVERAGE of a reference volume sample (typically the
# instrument's recent trading history) rather than a true rolling
# standard deviation, since a full rolling-stddev computation requires
# historical volume data this phase's validation service doesn't have
# access to at call time (it validates one bar/quote in isolation, not a
# time series) — a disclosed simplification of "N standard deviations"
# down to "N times the reference average," which is directionally the
# same circuit-breaker intent (catch a vendor glitch reporting e.g.
# 1000x normal volume) without requiring a stateful rolling computation
# this phase doesn't build.
_VOLUME_ANOMALY_MULTIPLIER = Decimal("50")


@dataclass(frozen=True, slots=True)
class ValidationResult:
    is_valid: bool
    rejection_reason: str | None = None


@dataclass(frozen=True, slots=True)
class FreshnessReport:
    status: Literal["live", "recent", "delayed", "stale"]
    age_hours: float
    is_stale: bool
    latest_bar_time: datetime


class MarketDataValidationService:
    def validate_quote(self, quote: QuoteResult) -> ValidationResult:
        if quote.price.amount <= Decimal("0"):
            return ValidationResult(
                is_valid=False, rejection_reason=f"Non-positive price: {quote.price}"
            )
        if quote.previous_close is not None and quote.previous_close.amount < Decimal("0"):
            return ValidationResult(
                is_valid=False,
                rejection_reason=f"Negative previous_close: {quote.previous_close}",
            )
        return ValidationResult(is_valid=True)

    def validate_bar(
        self, bar: BarResult, reference_average_volume: int | None = None
    ) -> ValidationResult:
        if bar.open.amount <= Decimal("0") or bar.close.amount <= Decimal("0"):
            return ValidationResult(
                is_valid=False, rejection_reason="Non-positive open/close price"
            )
        if bar.high.amount < bar.low.amount:
            return ValidationResult(
                is_valid=False, rejection_reason=f"high ({bar.high}) < low ({bar.low})"
            )
        if not (bar.low.amount <= bar.open.amount <= bar.high.amount):
            return ValidationResult(
                is_valid=False, rejection_reason="open outside [low, high] range"
            )
        if not (bar.low.amount <= bar.close.amount <= bar.high.amount):
            return ValidationResult(
                is_valid=False, rejection_reason="close outside [low, high] range"
            )
        if bar.volume < 0:
            return ValidationResult(is_valid=False, rejection_reason="Negative volume")

        if reference_average_volume is not None and reference_average_volume > 0:
            threshold = Decimal(reference_average_volume) * _VOLUME_ANOMALY_MULTIPLIER
            if Decimal(bar.volume) > threshold:
                return ValidationResult(
                    is_valid=False,
                    rejection_reason=(
                        f"Volume anomaly: {bar.volume} exceeds "
                        f"{_VOLUME_ANOMALY_MULTIPLIER}x reference average "
                        f"({reference_average_volume})"
                    ),
                )
        return ValidationResult(is_valid=True)

    def dedupe_bars(self, bars: tuple[BarResult, ...]) -> tuple[BarResult, ...]:
        """Per Document 5 §11.2 stage 2: "Dedupe by (symbol, timestamp,
        vendor) — a reconnected stream replaying the last few ticks must
        not double-count." Keeps the LAST occurrence of each key (a
        re-fetch of an in-progress bar should reflect its most recent,
        presumably more complete, state)."""
        seen: dict[tuple[str, object, str], BarResult] = {}
        for bar in bars:
            key = (bar.symbol, bar.bar_time, bar.source)
            seen[key] = bar
        return tuple(seen.values())

    def validate_sequence(
        self,
        bars: tuple[BarResult, ...],
        reference_time: datetime | None = None,
        max_future_skew_seconds: int = 300,
    ) -> ValidationResult:
        """Validates chronological order, non-empty sequence, and ensures
        no bars carry impossible future timestamps."""
        if not bars:
            return ValidationResult(is_valid=False, rejection_reason="Empty bar sequence")

        now = reference_time or datetime.now(UTC)
        max_allowed_time = now + timedelta(seconds=max_future_skew_seconds)

        for i, bar in enumerate(bars):
            # Check individual bar validity
            bar_val = self.validate_bar(bar)
            if not bar_val.is_valid:
                return ValidationResult(
                    is_valid=False,
                    rejection_reason=f"Bar at index {i} invalid: {bar_val.rejection_reason}",
                )

            # Check future timestamp
            bar_dt = bar.bar_time if bar.bar_time.tzinfo else bar.bar_time.replace(tzinfo=UTC)
            if bar_dt > max_allowed_time:
                return ValidationResult(
                    is_valid=False,
                    rejection_reason=f"Impossible future timestamp at index {i}: {bar.bar_time} > {max_allowed_time}",
                )

            # Check chronological monotonicity
            if i > 0:
                prev_dt = bars[i - 1].bar_time
                prev_dt = prev_dt if prev_dt.tzinfo else prev_dt.replace(tzinfo=UTC)
                if bar_dt <= prev_dt:
                    return ValidationResult(
                        is_valid=False,
                        rejection_reason=f"Non-chronological bar at index {i}: {bar_dt} <= previous {prev_dt}",
                    )

        return ValidationResult(is_valid=True)

    def check_freshness(
        self,
        latest_bar_time: datetime,
        current_time: datetime | None = None,
        stale_threshold_hours: float = 72.0,
    ) -> FreshnessReport:
        """Evaluates timestamp freshness of market data observations.
        Distinguishes genuinely live (< 20m), recent (< 24h), delayed (< 72h),
        and stale (> 72h, typically spanning weekend/holiday or upstream pipeline failure)."""
        now = current_time or datetime.now(UTC)
        bar_dt = (
            latest_bar_time
            if latest_bar_time.tzinfo
            else latest_bar_time.replace(tzinfo=UTC)
        )
        age_seconds = max((now - bar_dt).total_seconds(), 0.0)
        age_hours = age_seconds / 3600.0

        if age_hours <= 0.35:  # ~21 minutes
            status: Literal["live", "recent", "delayed", "stale"] = "live"
        elif age_hours <= 24.0:
            status = "recent"
        elif age_hours <= stale_threshold_hours:
            status = "delayed"
        else:
            status = "stale"

        return FreshnessReport(
            status=status,
            age_hours=round(age_hours, 2),
            is_stale=age_hours > stale_threshold_hours,
            latest_bar_time=bar_dt,
        )
