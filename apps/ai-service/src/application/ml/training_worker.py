"""
Background training worker for INVEST IQ AI/ML Operations.

INVEST IQ — Phase 3 MLOps Lifecycle

Responsibilities:
- Background asynchronous task executing jobs from the Redis queue
- Emitting worker heartbeat every 5 seconds (monitored by UI & health checks)
- Startup recovery: gracefully marks orphaned running jobs as failed
- Cooperative cancellation checking between pipeline stages
- Real-time progress updates (0% to 100%) with status messages
- Distributed lock release on completion, cancellation, or failure
"""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, date, datetime, timedelta
from typing import Any

from src.application.ml.training_job_queue import TrainingJobQueue
from src.application.ml.train_model_use_case import (
    TrainModelCommand,
    TrainModelUseCase,
    _TRAINABLE_FAMILIES,
)
from src.domain.ml.exceptions import InsufficientDataError
from src.domain.ml.repositories import (
    MarketDataRepository,
    ModelRegistryRepository,
)
from src.domain.ml.value_objects import ModelFamily

logger = logging.getLogger(__name__)
_MIN_TRAINING_BARS = 50


class TrainingWorker:
    """Async background worker processing model training jobs."""

    def __init__(
        self,
        queue: TrainingJobQueue,
        market_data_repository: MarketDataRepository,
        model_registry_repository: ModelRegistryRepository,
        artifact_storage_root: str,
        worker_id: str = "ai-service-worker-primary",
    ) -> None:
        self._queue = queue
        self._market_data_repo = market_data_repository
        self._model_registry_repo = model_registry_repository
        self._artifact_storage_root = artifact_storage_root
        self._worker_id = worker_id
        self._is_running = False
        self._worker_task: asyncio.Task[None] | None = None
        self._heartbeat_task: asyncio.Task[None] | None = None

    async def start(self) -> None:
        """Start the background worker and heartbeat tasks."""
        if self._is_running:
            logger.warning("training_worker.already_running | worker_id=%s", self._worker_id)
            return

        self._is_running = True
        logger.info("training_worker.starting | worker_id=%s", self._worker_id)

        # 1. Recover any orphaned jobs from previous crashes
        await self._recover_orphaned_jobs()

        # 2. Launch heartbeat loop
        self._heartbeat_task = asyncio.create_task(
            self._heartbeat_loop(),
            name=f"{self._worker_id}-heartbeat",
        )

        # 3. Launch main processing loop
        self._worker_task = asyncio.create_task(
            self._process_queue_loop(),
            name=f"{self._worker_id}-processor",
        )

    async def stop(self) -> None:
        """Stop worker tasks gracefully."""
        self._is_running = False
        if self._heartbeat_task:
            self._heartbeat_task.cancel()
        if self._worker_task:
            self._worker_task.cancel()

        logger.info("training_worker.stopped | worker_id=%s", self._worker_id)

    async def _heartbeat_loop(self) -> None:
        """Emit periodic heartbeat to Redis every 5 seconds."""
        while self._is_running:
            try:
                await self._queue.emit_heartbeat(self._worker_id)
            except Exception as e:
                logger.warning("training_worker.heartbeat_failed | error=%s", e)
            await asyncio.sleep(5)

    async def _recover_orphaned_jobs(self) -> None:
        """Scan recent jobs and mark orphaned 'running' or 'validating' jobs as failed."""
        try:
            recent_jobs = await self._queue.list_jobs(limit=100)
            now_iso = datetime.now(UTC).isoformat()
            for job in recent_jobs:
                if job.get("status") in ("running", "validating"):
                    job_id = job["job_id"]
                    logger.warning(
                        "training_worker.recovering_orphaned_job | job_id=%s symbol=%s family=%s",
                        job_id,
                        job.get("symbol"),
                        job.get("family"),
                    )
                    await self._queue.update_job(
                        job_id,
                        status="failed",
                        error="Job interrupted by server restart or unexpected crash",
                        message="Failed due to worker restart",
                        completed_at=now_iso,
                    )
                    await self._queue.release_lock(job["symbol"], job["family"])
        except Exception as e:
            logger.error("training_worker.recovery_failed | error=%s", e)

    async def _process_queue_loop(self) -> None:
        """Continuously pull and execute training jobs from Redis queue."""
        while self._is_running:
            try:
                job_id = await self._queue.pop_next_job_id(timeout=2)
                if not job_id:
                    continue

                await self._execute_job(job_id)

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("training_worker.loop_error | error=%s", e, exc_info=True)
                await asyncio.sleep(2)

    async def _execute_job(self, job_id: str) -> None:
        """Execute a single training job with status and progress reporting."""
        job = await self._queue.get_job(job_id)
        if not job:
            logger.warning("training_worker.job_not_found | job_id=%s", job_id)
            return

        symbol = job["symbol"]
        family = job["family"]
        lookback_days = job.get("lookback_days", 400)

        # Check early cancellation
        if job.get("cancelled") or job.get("status") == "cancelled":
            logger.info("training_worker.job_already_cancelled | job_id=%s", job_id)
            await self._queue.release_lock(symbol, family)
            return

        now_iso = datetime.now(UTC).isoformat()
        current_stage = "validate_symbol"
        await self._queue.update_job(
            job_id,
            status="running",
            progress=5,
            message="[Stage: validate_symbol] Validating symbol and requested model families",
            started_at=now_iso,
        )

        try:
            clean_symbol = symbol.strip().upper()
            if not clean_symbol or " " in clean_symbol:
                raise ValueError(f"Invalid symbol format: {symbol!r}")

            normalized_family = family.strip().lower()
            if normalized_family == "finbert":
                raise ValueError(
                    "FinBERT is pretrained-only and cannot be trained as a price-prediction model."
                )

            # Check if this is an ensemble/all-models request
            families_to_train: list[ModelFamily] = []
            if normalized_family in ("all", "ensemble"):
                families_to_train = list(_TRAINABLE_FAMILIES)
            elif normalized_family in _TRAINABLE_FAMILIES:
                families_to_train = [normalized_family]  # type: ignore[list-item]
            else:
                raise ValueError(
                    f"Unsupported trainable family {family!r}. "
                    f"Allowed: {', '.join(_TRAINABLE_FAMILIES)}, all."
                )

            # Preflight Stage 2: Fetch historical OHLCV (bounded retries inside HttpMarketDataRepository)
            current_stage = "fetch_market_data"
            await self._queue.update_job(
                job_id,
                progress=8,
                message=f"[Stage: fetch_market_data] Fetching {lookback_days}d OHLCV history for {clean_symbol}",
            )
            end_dt = date.today()
            start_dt = end_dt - timedelta(days=lookback_days)
            preflight_bars = await self._market_data_repo.get_ohlcv_bars(
                clean_symbol,
                start_dt,
                end_dt,
            )

            # Preflight Stage 3: Verify sufficient training observations
            current_stage = "validate_history"
            if len(preflight_bars) < _MIN_TRAINING_BARS:
                raise InsufficientDataError(
                    f"Insufficient OHLCV history for {clean_symbol!r}: received {len(preflight_bars)} "
                    f"bar(s), minimum {_MIN_TRAINING_BARS} required."
                )

            await self._queue.update_job(
                job_id,
                progress=12,
                message=(
                    f"[Stage: validate_history] Verified {len(preflight_bars)} daily OHLCV bars "
                    f"for {clean_symbol}; starting training"
                ),
            )

            train_use_case = TrainModelUseCase(
                market_data_repository=self._market_data_repo,
                model_registry_repository=self._model_registry_repo,
                artifact_storage_root=self._artifact_storage_root,
            )

            total_families = len(families_to_train)
            combined_metrics: dict[str, Any] = {}
            last_version_id = ""

            for idx, fam in enumerate(families_to_train):
                # Check cancellation at checkpoint
                if await self._queue.is_cancelled(job_id):
                    logger.info("training_worker.job_cancelled_midway | job_id=%s family=%s", job_id, fam)
                    await self._queue.update_job(
                        job_id,
                        status="cancelled",
                        progress=int(12 + (idx / total_families) * 78),
                        message=f"Training cancelled by user during {fam} stage",
                        completed_at=datetime.now(UTC).isoformat(),
                    )
                    return

                current_stage = f"train:{fam}"
                pct_start = int(12 + (idx / total_families) * 78)
                await self._queue.update_job(
                    job_id,
                    progress=pct_start,
                    message=f"[Stage: {current_stage}] Training {fam.upper()} model for {clean_symbol} (lookback={lookback_days}d)",
                )

                command = TrainModelCommand(
                    family=fam,
                    symbol=clean_symbol,
                    lookback_days=lookback_days,
                )

                result = await train_use_case.execute(command)
                last_version_id = str(result.model_version_id)
                combined_metrics[fam] = result.validation_metrics

                pct_end = int(12 + ((idx + 1) / total_families) * 78)
                await self._queue.update_job(
                    job_id,
                    progress=pct_end,
                    message=f"Completed {fam.upper()} training. Validation RMSE: {result.validation_metrics.get('rmse', 'N/A')}",
                )

            # Stage 5: Verify active model registry entries exist for every trained family
            current_stage = "verify_registry"
            await self._queue.update_job(
                job_id,
                status="validating",
                progress=95,
                message=f"[Stage: verify_registry] Verifying active registry entries for {clean_symbol}",
            )
            missing_registry: list[str] = []
            for fam in families_to_train:
                active = await self._model_registry_repo.get_active_for_family_and_symbol(
                    fam, clean_symbol
                )
                if active is None:
                    missing_registry.append(str(fam))
            if missing_registry:
                raise RuntimeError(
                    f"Missing active model registry entries after training: {', '.join(missing_registry)}"
                )

            # Successfully completed
            completed_iso = datetime.now(UTC).isoformat()
            await self._queue.update_job(
                job_id,
                status="completed",
                progress=100,
                message=f"Successfully trained and verified {len(families_to_train)} model(s) for {clean_symbol}",
                completed_at=completed_iso,
                model_version_id=last_version_id,
                metrics=combined_metrics,
            )
            logger.info("training_worker.job_success | job_id=%s symbol=%s families=%s", job_id, clean_symbol, families_to_train)

        except Exception as e:
            staged_error = f"[Stage: {current_stage}] {e}"
            logger.error(
                "training_worker.job_failed | job_id=%s symbol=%s stage=%s error=%s",
                job_id,
                symbol,
                current_stage,
                e,
                exc_info=True,
            )
            completed_iso = datetime.now(UTC).isoformat()
            await self._queue.update_job(
                job_id,
                status="failed",
                error=staged_error,
                message=f"Training failed at {current_stage}: {e}",
                completed_at=completed_iso,
            )

        finally:
            await self._queue.release_lock(symbol, family)

