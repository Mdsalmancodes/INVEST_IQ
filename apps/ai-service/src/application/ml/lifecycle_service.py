"""
MLOps Lifecycle and Intelligent Automatic Training Scheduler Service.

INVEST IQ — Phase 3/8 MLOps Lifecycle

Responsibilities:
- Startup and periodic scheduled inspection of the 5 core Indian equities:
    RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS, ICICIBANK.NS
- Verify active champion models across all 5 trainable families
  (LSTM, ARIMA, Prophet, Random Forest, XGBoost). FinBERT is pretrained NLP.
- Detect:
    1. Missing active models
    2. Stale artifacts exceeding max staleness threshold
    3. New completed market sessions beyond training-data cutoff (> session_lag_days)
    4. Model deterioration (e.g., degraded validation accuracy or invalid RMSE)
- Schedule background training ONLY when necessary via Redis-locked queue
  (never retrains on user page refreshes).
- Expose last evaluation timestamp and next scheduled evaluation timestamp.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, date, datetime, timedelta
from typing import Any

from src.application.ml.training_job_queue import TrainingJobQueue
from src.application.ml.train_model_use_case import _TRAINABLE_FAMILIES
from src.domain.ml.repositories import MarketDataRepository, ModelRegistryRepository

logger = logging.getLogger(__name__)

CORE_EQUITIES: tuple[str, ...] = (
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS",
)

# Module-level state exposed to ModelStatus API
_LIFECYCLE_STATE: dict[str, Any] = {
    "auto_training_enabled": True,
    "evaluation_interval_hours": 6,
    "last_evaluation_at": None,
    "next_scheduled_evaluation": None,
    "last_audit_summary": None,
}


def get_lifecycle_schedule_state() -> dict[str, Any]:
    """Return a copy of the latest scheduled evaluation telemetry."""
    return dict(_LIFECYCLE_STATE)


class ModelLifecycleService:
    """Verifies and maintains model readiness for core universe instruments."""

    def __init__(
        self,
        registry: ModelRegistryRepository,
        queue: TrainingJobQueue,
        max_staleness_days: int = 90,
        market_data_repository: MarketDataRepository | None = None,
        evaluation_interval_hours: int = 6,
        session_lag_days: int = 14,
    ) -> None:
        self._registry = registry
        self._queue = queue
        self._max_staleness_days = max_staleness_days
        self._market_data_repo = market_data_repository
        self._evaluation_interval_hours = evaluation_interval_hours
        self._session_lag_days = session_lag_days
        self._scheduler_task: asyncio.Task[None] | None = None
        self._running = False

    async def start_scheduler(self) -> None:
        """Launch background periodic model health & freshness evaluator."""
        if self._running:
            return
        self._running = True
        _LIFECYCLE_STATE["evaluation_interval_hours"] = self._evaluation_interval_hours
        self._scheduler_task = asyncio.create_task(
            self._scheduler_loop(),
            name="mlops-lifecycle-scheduler",
        )

    async def stop_scheduler(self) -> None:
        self._running = False
        if self._scheduler_task:
            self._scheduler_task.cancel()
            try:
                await self._scheduler_task
            except asyncio.CancelledError:
                pass

    async def _scheduler_loop(self) -> None:
        while self._running:
            try:
                await self.run_startup_audit()
            except Exception as exc:
                logger.error("mlops.lifecycle.scheduled_audit_error | error=%s", exc)
            next_run = datetime.now(UTC) + timedelta(hours=self._evaluation_interval_hours)
            _LIFECYCLE_STATE["next_scheduled_evaluation"] = next_run.isoformat()
            try:
                await asyncio.sleep(self._evaluation_interval_hours * 3600)
            except asyncio.CancelledError:
                break

    async def _get_latest_market_session(self, symbol: str) -> date | None:
        if self._market_data_repo is None:
            return None
        try:
            end = date.today()
            start = end - timedelta(days=14)
            bars = await self._market_data_repo.get_ohlcv_bars(symbol, start, end)
            if bars:
                last_t = bars[-1].bar_time
                return (
                    last_t.date()
                    if hasattr(last_t, "date")
                    else date.fromisoformat(str(last_t)[:10])
                )
        except Exception as exc:
            logger.debug("mlops.lifecycle.market_check_skipped | symbol=%s err=%s", symbol, exc)
        return None

    async def run_startup_audit(self) -> dict[str, Any]:
        """
        Run model health, market-session freshness, and deterioration audit on all 5 core equities.
        Enqueues background training ONLY for missing, stale, lagging, or deteriorated families.
        """
        now = datetime.now(UTC)
        logger.info("mlops.lifecycle.audit_start | checking %d core equities", len(CORE_EQUITIES))
        audit_results: dict[str, Any] = {
            "timestamp": now.isoformat(),
            "max_staleness_days": self._max_staleness_days,
            "session_lag_days": self._session_lag_days,
            "symbols": {},
            "healthy_count": 0,
            "stale_count": 0,
            "missing_count": 0,
            "deteriorated_count": 0,
            "enqueued_jobs": [],
        }

        max_age_delta = timedelta(days=self._max_staleness_days)

        for symbol in CORE_EQUITIES:
            symbol_status: dict[str, Any] = {"families": {}, "status": "ready"}
            families_needing_retrain: list[str] = []
            latest_session = await self._get_latest_market_session(symbol)

            for fam in _TRAINABLE_FAMILIES:
                active = await self._registry.get_active_for_family_and_symbol(fam, symbol)
                if not active:
                    symbol_status["families"][fam] = {
                        "status": "missing",
                        "active": False,
                        "trained_at": None,
                        "reason": "No active champion artifact in registry",
                    }
                    symbol_status["status"] = "missing_models"
                    audit_results["missing_count"] += 1
                    families_needing_retrain.append(fam)
                    continue

                trained_at = active.trained_at
                if trained_at.tzinfo is None:
                    trained_at = trained_at.replace(tzinfo=UTC)
                age = now - trained_at

                cutoff_dt = active.training_data_range_end
                cutoff_date = cutoff_dt.date() if hasattr(cutoff_dt, "date") else date.today()
                session_lag = (latest_session - cutoff_date).days if latest_session else 0

                # Check deterioration (classifiers below random 0.42 or broken RMSE)
                metrics = active.validation_metrics or {}
                is_deteriorated = False
                deterioration_reason = ""
                if fam in ("random_forest", "xgboost"):
                    acc = metrics.get("accuracy")
                    if acc is not None and float(acc) < 0.40:
                        is_deteriorated = True
                        deterioration_reason = f"Validation accuracy degraded ({acc:.2f} < 0.40)"
                else:
                    rmse = metrics.get("rmse")
                    if rmse is not None and (float(rmse) <= 0 or float(rmse) > 5000.0):
                        is_deteriorated = True
                        deterioration_reason = f"Validation RMSE anomalous ({rmse})"

                if age > max_age_delta:
                    symbol_status["families"][fam] = {
                        "status": "stale",
                        "age_days": age.days,
                        "session_lag_days": session_lag,
                        "active": True,
                        "trained_at": trained_at.isoformat(),
                        "training_cutoff": cutoff_date.isoformat(),
                        "version_id": str(active.id),
                        "reason": f"Artifact age {age.days}d exceeds {self._max_staleness_days}d",
                    }
                    audit_results["stale_count"] += 1
                    families_needing_retrain.append(fam)
                elif session_lag > self._session_lag_days and fam != "prophet":
                    symbol_status["families"][fam] = {
                        "status": "lagging_market_sessions",
                        "age_days": age.days,
                        "session_lag_days": session_lag,
                        "active": True,
                        "trained_at": trained_at.isoformat(),
                        "training_cutoff": cutoff_date.isoformat(),
                        "version_id": str(active.id),
                        "reason": f"New market sessions available ({session_lag}d beyond cutoff)",
                    }
                    audit_results["stale_count"] += 1
                    families_needing_retrain.append(fam)
                elif is_deteriorated:
                    symbol_status["families"][fam] = {
                        "status": "deteriorated",
                        "age_days": age.days,
                        "active": True,
                        "trained_at": trained_at.isoformat(),
                        "training_cutoff": cutoff_date.isoformat(),
                        "version_id": str(active.id),
                        "reason": deterioration_reason,
                    }
                    audit_results["deteriorated_count"] += 1
                    families_needing_retrain.append(fam)
                else:
                    symbol_status["families"][fam] = {
                        "status": "healthy",
                        "age_days": age.days,
                        "session_lag_days": session_lag,
                        "active": True,
                        "trained_at": trained_at.isoformat(),
                        "training_cutoff": cutoff_date.isoformat(),
                        "version_id": str(active.id),
                    }
                    audit_results["healthy_count"] += 1

            audit_results["symbols"][symbol] = symbol_status

            for fam in families_needing_retrain:
                logger.info(
                    "mlops.lifecycle.enqueuing_retraining | symbol=%s family=%s",
                    symbol,
                    fam,
                )
                try:
                    job = await self._queue.enqueue_job(
                        symbol=symbol,
                        family=fam,
                        triggered_by="lifecycle_auto_scheduler",
                    )
                    audit_results["enqueued_jobs"].append(
                        {"symbol": symbol, "family": fam, "job_id": job.get("job_id")}
                    )
                except Exception as exc:
                    logger.warning(
                        "mlops.lifecycle.auto_enqueue_failed | symbol=%s family=%s error=%s",
                        symbol,
                        fam,
                        exc,
                    )

        _LIFECYCLE_STATE["last_evaluation_at"] = now.isoformat()
        _LIFECYCLE_STATE["next_scheduled_evaluation"] = (
            now + timedelta(hours=self._evaluation_interval_hours)
        ).isoformat()
        _LIFECYCLE_STATE["last_audit_summary"] = {
            "healthy_count": audit_results["healthy_count"],
            "stale_count": audit_results["stale_count"],
            "missing_count": audit_results["missing_count"],
            "deteriorated_count": audit_results["deteriorated_count"],
            "enqueued_count": len(audit_results["enqueued_jobs"]),
        }

        logger.info(
            "mlops.lifecycle.audit_complete | healthy=%d stale=%d missing=%d deteriorated=%d",
            audit_results["healthy_count"],
            audit_results["stale_count"],
            audit_results["missing_count"],
            audit_results["deteriorated_count"],
        )
        return audit_results
