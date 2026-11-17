"""PredictionHistoryUseCase — backs the "Prediction History" API endpoint.

Provides:
1. execute() -> tuple[PredictionRun, ...] (raw deduplicated history, backward-compatible)
2. execute_reconciled() -> tuple[ReconciledPredictionRecord, ...]
   Reconciles eligible historical predictions against genuine historical OHLCV
   closing prices from MarketDataRepository using exchange-local session dates
   (Asia/Kolkata IST for NSE/BSE .NS/.BO equities; America/New_York for US tickers).
   Clearly distinguishes prediction creation time, inference market-data cutoff,
   target trading session, and forecast-price direction correctness without ever
   fabricating actual prices or mutating archived audit records.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from src.domain.ml.entities import PredictionRun
from src.domain.ml.repositories import MarketDataRepository, PredictionRunRepository

logger = logging.getLogger(__name__)

_IST = ZoneInfo("Asia/Kolkata")
_EST = ZoneInfo("America/New_York")


def _exchange_tz(symbol: str) -> ZoneInfo:
    sym = symbol.upper().strip()
    if sym.endswith(".NS") or sym.endswith(".BO"):
        return _IST
    return _EST


def _to_exchange_date(dt: datetime | date | str, tz: ZoneInfo) -> date:
    if isinstance(dt, datetime):
        aware = dt if dt.tzinfo is not None else dt.replace(tzinfo=UTC)
        return aware.astimezone(tz).date()
    if isinstance(dt, date):
        return dt
    raw = str(dt)
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        aware = parsed if parsed.tzinfo is not None else parsed.replace(tzinfo=UTC)
        return aware.astimezone(tz).date()
    except Exception:
        return date.fromisoformat(raw[:10])


@dataclass(frozen=True, slots=True)
class PredictionHistoryQuery:
    symbol: str
    limit: int = 20


@dataclass(frozen=True, slots=True)
class ReconciledPredictionRecord:
    id: str
    symbol: str
    ensemble_price: float
    ensemble_confidence: float
    data_quality: str
    created_at: str
    actual_price: float | None = None
    reference_price: float | None = None
    target_session_date: str | None = None
    forecast_horizon_days: int = 1
    market_data_cutoff: str | None = None
    model_versions: dict[str, str] = field(default_factory=dict)
    absolute_error: float | None = None
    percentage_error: float | None = None
    direction_correct: bool | None = None
    reconciliation_status: str = "pending"  # reconciled | pending | unavailable


class PredictionHistoryUseCase:
    def __init__(
        self,
        prediction_run_repository: PredictionRunRepository,
        market_data_repository: MarketDataRepository | None = None,
    ) -> None:
        self._prediction_run_repository = prediction_run_repository
        self._market_data_repository = market_data_repository

    async def execute(self, query: PredictionHistoryQuery) -> tuple[PredictionRun, ...]:
        return await self._prediction_run_repository.list_for_symbol(
            query.symbol, limit=query.limit
        )

    async def execute_reconciled(
        self, query: PredictionHistoryQuery
    ) -> tuple[ReconciledPredictionRecord, ...]:
        symbol = query.symbol.upper().strip()
        ex_tz = _exchange_tz(symbol)
        runs = await self._prediction_run_repository.list_for_symbol(
            symbol, limit=query.limit
        )
        if not runs:
            return ()

        now_ex = datetime.now(UTC).astimezone(ex_tz)
        today_ex = now_ex.date()
        # NSE market closes at 15:30 IST; US market closes at 16:00 ET.
        market_closed_today = (
            (now_ex.hour > 15 or (now_ex.hour == 15 and now_ex.minute >= 35))
            if ex_tz == _IST
            else (now_ex.hour >= 16)
        )

        # Fetch genuine historical OHLCV bars covering all prediction dates through today
        close_by_session: dict[date, float] = {}
        if self._market_data_repository is not None:
            try:
                earliest_date = min(_to_exchange_date(r.created_at, ex_tz) for r in runs)
                start_date = earliest_date - timedelta(days=7)
                end_date = today_ex + timedelta(days=1)
                bars = await self._market_data_repository.get_ohlcv_bars(
                    symbol, start_date, end_date
                )
                for bar in bars:
                    session_d = _to_exchange_date(bar.bar_time, ex_tz)
                    close_by_session[session_d] = float(bar.close)
            except Exception as exc:
                logger.warning(
                    "prediction_history.ohlcv_fetch_failed | symbol=%s error=%s",
                    symbol,
                    exc,
                )

        sorted_sessions = sorted(close_by_session.keys())
        records: list[ReconciledPredictionRecord] = []

        for run in runs:
            pred_session_date = _to_exchange_date(run.created_at, ex_tz)
            horizon_days = 1
            if run.member_forecasts and run.member_forecasts[0].points:
                horizon_days = int(run.member_forecasts[0].points[0].horizon_days)

            # Determine inference market-data cutoff (latest completed session <= pred_session_date)
            prior_or_same = [d for d in sorted_sessions if d <= pred_session_date]
            cutoff_date: date | None = prior_or_same[-1] if prior_or_same else None

            raw_base = float(run.explainability.base_value) if run.explainability else 0.0
            reference_price: float | None = None
            if raw_base > 10.0:
                reference_price = round(raw_base, 2)
                # If raw_base exactly matches a session close on or before pred_session_date,
                # anchor cutoff_date precisely to that session (avoids off-by-one when created after close).
                for d in reversed(prior_or_same):
                    if abs(close_by_session[d] - raw_base) <= 0.05:
                        cutoff_date = d
                        break
            elif cutoff_date is not None:
                reference_price = round(close_by_session[cutoff_date], 2)

            # Target session is strictly the h-th exchange trading session AFTER inference cutoff
            anchor_date = cutoff_date if cutoff_date is not None else pred_session_date
            subsequent_sessions = [d for d in sorted_sessions if d > anchor_date]

            actual_price: float | None = run.actual_price
            target_session_date: str | None = None
            status = "pending"

            if actual_price is not None:
                status = "reconciled"
                if subsequent_sessions:
                    target_session_date = subsequent_sessions[0].isoformat()
            elif len(subsequent_sessions) >= horizon_days:
                target_d = subsequent_sessions[horizon_days - 1]
                # Eligible for reconciliation once target exchange session has actually closed
                if target_d < today_ex or (target_d == today_ex and market_closed_today):
                    actual_price = round(close_by_session[target_d], 2)
                    target_session_date = target_d.isoformat()
                    status = "reconciled"
                else:
                    target_session_date = target_d.isoformat()
                    status = "pending"
            else:
                if (today_ex - pred_session_date).days > 7:
                    status = "unavailable"
                else:
                    status = "pending"

            abs_error: float | None = None
            pct_error: float | None = None
            direction_correct: bool | None = None

            if actual_price is not None and actual_price > 0:
                abs_error = round(abs(run.ensemble_price - actual_price), 2)
                pct_error = round((abs_error / actual_price) * 100.0, 2)
                if reference_price is not None and reference_price > 0:
                    pred_delta = run.ensemble_price - reference_price
                    actual_delta = actual_price - reference_price
                    if abs(actual_delta) > 1e-6 and abs(pred_delta) > 1e-6:
                        direction_correct = (pred_delta > 0) == (actual_delta > 0)
                    elif abs(actual_delta) <= 1e-6 and abs(pred_delta) <= 1e-6:
                        direction_correct = True

            model_versions: dict[str, str] = {}
            for mf in run.member_forecasts:
                model_versions[str(mf.model_family)] = str(mf.model_version_id)[:8]

            records.append(
                ReconciledPredictionRecord(
                    id=str(run.id),
                    symbol=run.symbol,
                    ensemble_price=round(float(run.ensemble_price), 2),
                    ensemble_confidence=round(float(run.ensemble_confidence.value), 4),
                    data_quality=str(run.data_quality),
                    created_at=run.created_at.isoformat(),
                    actual_price=actual_price,
                    reference_price=reference_price,
                    target_session_date=target_session_date,
                    forecast_horizon_days=horizon_days,
                    market_data_cutoff=(
                        cutoff_date.isoformat() if cutoff_date else pred_session_date.isoformat()
                    ),
                    model_versions=model_versions,
                    absolute_error=abs_error,
                    percentage_error=pct_error,
                    direction_correct=direction_correct,
                    reconciliation_status=status,
                )
            )

        return tuple(records)
