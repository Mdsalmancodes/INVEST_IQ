"""
MLOps Lifecycle and Model Health Verification Service.

INVEST IQ — Phase 3 MLOps Lifecycle

Responsibilities:
- Startup inspection of the 5 core benchmark equities:
    - RELIANCE.NS
    - TCS.NS
    - INFY.NS
    - HDFCBANK.NS
    - ICICIBANK.NS
- Verify active champion models across all required families (LSTM, ARIMA, Prophet, Random Forest, XGBoost)
- Detect missing or stale models exceeding max staleness threshold (90 days)
- Safe automated retraining trigger via Redis background queue
- Diagnostic health audit logging
"""

from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from typing import Any

from src.application.ml.training_job_queue import TrainingJobQueue
from src.application.ml.train_model_use_case import _TRAINABLE_FAMILIES
from src.domain.ml.repositories import ModelRegistryRepository
from src.domain.ml.value_objects import ModelFamily

logger = logging.getLogger(__name__)

CORE_EQUITIES: tuple[str, ...] = (
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS",
)


class ModelLifecycleService:
    """Verifies and maintains model readiness for core universe instruments."""

    def __init__(
        self,
        registry: ModelRegistryRepository,
        queue: TrainingJobQueue,
        max_staleness_days: int = 90,
    ) -> None:
        self._registry = registry
        self._queue = queue
        self._max_staleness_days = max_staleness_days

    async def run_startup_audit(self) -> dict[str, Any]:
        """
        Run startup health check on all core assets.
        Returns detailed readiness audit and enqueues missing models.
        """
        logger.info("mlops.lifecycle.startup_audit | beginning model health check")
        audit_results: dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "max_staleness_days": self._max_staleness_days,
            "symbols": {},
            "healthy_count": 0,
            "stale_count": 0,
            "missing_count": 0,
        }

        now = datetime.now(UTC)
        max_age_delta = timedelta(days=self._max_staleness_days)

        for symbol in CORE_EQUITIES:
            symbol_status: dict[str, Any] = {"families": {}, "status": "ready"}
            needs_retrain = False

            for fam in _TRAINABLE_FAMILIES:
                active = await self._registry.get_active_for_family_and_symbol(fam, symbol)
                if not active:
                    symbol_status["families"][fam] = {
                        "status": "missing",
                        "active": False,
                        "trained_at": None,
                    }
                    symbol_status["status"] = "missing_models"
                    audit_results["missing_count"] += 1
                    needs_retrain = True
                else:
                    trained_at = active.trained_at
                    # Handle timezone-aware / naive datetimes
                    if trained_at.tzinfo is None:
                        trained_at = trained_at.replace(tzinfo=UTC)
                    age = now - trained_at

                    if age > max_age_delta:
                        symbol_status["families"][fam] = {
                            "status": "stale",
                            "age_days": age.days,
                            "active": True,
                            "trained_at": trained_at.isoformat(),
                            "version_id": str(active.id),
                        }
                        audit_results["stale_count"] += 1
                        needs_retrain = True
                    else:
                        symbol_status["families"][fam] = {
                            "status": "healthy",
                            "age_days": age.days,
                            "active": True,
                            "trained_at": trained_at.isoformat(),
                            "version_id": str(active.id),
                        }
                        audit_results["healthy_count"] += 1

            audit_results["symbols"][symbol] = symbol_status

            if needs_retrain:
                logger.info(
                    "mlops.lifecycle.enqueuing_retraining | symbol=%s status=%s",
                    symbol,
                    symbol_status["status"],
                )
                try:
                    await self._queue.enqueue_job(
                        symbol=symbol,
                        family="all",
                        triggered_by="lifecycle_startup_check",
                    )
                except Exception as e:
                    logger.warning(
                        "mlops.lifecycle.auto_enqueue_failed | symbol=%s error=%s",
                        symbol,
                        e,
                    )

        logger.info(
            "mlops.lifecycle.audit_complete | healthy=%d stale=%d missing=%d",
            audit_results["healthy_count"],
            audit_results["stale_count"],
            audit_results["missing_count"],
        )
        return audit_results
