"""
Redis-backed durable training job queue for AI/ML Operations.

INVEST IQ — Phase 3 MLOps Lifecycle

Provides:
- Durable job metadata storage in Redis
- FIFO queue for training jobs
- Distributed locking to prevent concurrent runs on the same (symbol, family)
- Job cancellation
- Worker heartbeat monitoring
- Idempotency & duplicate job prevention
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import UTC, datetime
from typing import Any

from redis.asyncio import Redis

from src.infrastructure.cache.redis_clients import get_redis_clients

logger = logging.getLogger(__name__)

JOB_KEY_PREFIX = "ml:training:job:"
JOB_QUEUE_KEY = "ml:training:queue"
ACTIVE_LOCK_PREFIX = "ml:training:locks:"
WORKER_HEARTBEAT_KEY = "ml:worker:heartbeat"
WORKER_HEARTBEAT_TTL = 30  # seconds
LOCK_TTL = 600  # 10 minutes max lock duration for training


class DuplicateJobError(Exception):
    """Raised when a training job is already queued or active for symbol and family."""
    pass


class JobNotFoundError(Exception):
    """Raised when the requested job ID does not exist."""
    pass


class TrainingJobQueue:
    """Manages Redis-backed training job queue and distributed locks."""

    def __init__(self, redis: Redis | None = None) -> None:
        self._redis = redis or get_redis_clients().broker

    @classmethod
    def get_instance(cls) -> TrainingJobQueue:
        return cls()

    async def enqueue_job(
        self,
        symbol: str,
        family: str,
        triggered_by: str = "manual",
        lookback_days: int = 400,
    ) -> dict[str, Any]:
        """
        Enqueue a model training job.
        Checks for duplicate active/queued jobs for the same (symbol, family).
        """
        normalized_symbol = symbol.upper().strip()
        normalized_family = family.lower().strip()

        # Check existing active locks to prevent duplicates
        lock_key = f"{ACTIVE_LOCK_PREFIX}{normalized_symbol}:{normalized_family}"
        existing_job_id = await self._redis.get(lock_key)
        if existing_job_id:
            # Check if that job is still actually running or queued
            job_data = await self.get_job(existing_job_id)
            if job_data and job_data.get("status") in ("queued", "running", "validating"):
                logger.info(
                    "ml.queue.duplicate_prevented | symbol=%s family=%s existing_job_id=%s",
                    normalized_symbol,
                    normalized_family,
                    existing_job_id,
                )
                return job_data

        job_id = str(uuid.uuid4())
        now_iso = datetime.now(UTC).isoformat()

        job_payload = {
            "job_id": job_id,
            "symbol": normalized_symbol,
            "family": normalized_family,
            "status": "queued",
            "progress": 0,
            "message": "Job queued for background worker",
            "created_at": now_iso,
            "updated_at": now_iso,
            "started_at": "",
            "completed_at": "",
            "triggered_by": triggered_by,
            "lookback_days": lookback_days,
            "cancelled": "false",
            "error": "",
            "model_version_id": "",
            "metrics": "{}",
        }

        # Store job details in Redis Hash
        job_key = f"{JOB_KEY_PREFIX}{job_id}"
        await self._redis.hset(job_key, mapping={k: str(v) for k, v in job_payload.items()})
        await self._redis.expire(job_key, 86400 * 7)  # keep 7 days

        # Reserve the lock key pointing to this job_id
        await self._redis.set(lock_key, job_id, ex=LOCK_TTL)

        # Push job_id to the FIFO queue
        await self._redis.rpush(JOB_QUEUE_KEY, job_id)

        # Track job in global job set for easy listing
        await self._redis.zadd("ml:training:job_timeline", {job_id: datetime.now(UTC).timestamp()})

        logger.info(
            "ml.queue.enqueued | job_id=%s symbol=%s family=%s triggered_by=%s",
            job_id,
            normalized_symbol,
            normalized_family,
            triggered_by,
        )
        return (await self.get_job(job_id)) or job_payload

    async def get_job(self, job_id: str) -> dict[str, Any] | None:
        """Fetch job status and payload by job_id."""
        job_key = f"{JOB_KEY_PREFIX}{job_id}"
        raw = await self._redis.hgetall(job_key)
        if not raw:
            return None

        # Format numeric fields
        try:
            progress = int(raw.get("progress", 0))
        except (ValueError, TypeError):
            progress = 0

        try:
            metrics = json.loads(raw.get("metrics", "{}"))
        except Exception:
            metrics = {}

        return {
            "job_id": raw.get("job_id", job_id),
            "symbol": raw.get("symbol", ""),
            "family": raw.get("family", ""),
            "status": raw.get("status", "unknown"),
            "progress": progress,
            "message": raw.get("message", ""),
            "created_at": raw.get("created_at", ""),
            "updated_at": raw.get("updated_at", ""),
            "started_at": raw.get("started_at", ""),
            "completed_at": raw.get("completed_at", ""),
            "triggered_by": raw.get("triggered_by", "manual"),
            "lookback_days": int(raw.get("lookback_days", 400)),
            "cancelled": raw.get("cancelled", "false").lower() == "true",
            "error": raw.get("error", ""),
            "model_version_id": raw.get("model_version_id", ""),
            "metrics": metrics,
        }

    async def update_job(self, job_id: str, **fields: Any) -> None:
        """Update fields for a training job."""
        job_key = f"{JOB_KEY_PREFIX}{job_id}"
        fields["updated_at"] = datetime.now(UTC).isoformat()
        
        # Serialize dicts or booleans if necessary
        string_fields: dict[str, str] = {}
        for k, v in fields.items():
            if isinstance(v, dict):
                string_fields[k] = json.dumps(v)
            elif isinstance(v, bool):
                string_fields[k] = "true" if v else "false"
            else:
                string_fields[k] = str(v)

        await self._redis.hset(job_key, mapping=string_fields)

    async def cancel_job(self, job_id: str) -> dict[str, Any]:
        """Mark a job as cancelled and release lock."""
        job = await self.get_job(job_id)
        if not job:
            raise JobNotFoundError(f"Job {job_id} not found")

        if job["status"] in ("completed", "failed", "cancelled"):
            return job

        now_iso = datetime.now(UTC).isoformat()
        await self.update_job(
            job_id,
            status="cancelled",
            cancelled=True,
            message="Training job was cancelled by user/admin",
            completed_at=now_iso,
        )

        # Release lock
        lock_key = f"{ACTIVE_LOCK_PREFIX}{job['symbol']}:{job['family']}"
        current_lock = await self._redis.get(lock_key)
        if current_lock == job_id:
            await self._redis.delete(lock_key)

        logger.info("ml.queue.cancelled | job_id=%s symbol=%s family=%s", job_id, job["symbol"], job["family"])
        updated = await self.get_job(job_id)
        return updated or job

    async def is_cancelled(self, job_id: str) -> bool:
        """Check if job has received a cancellation signal."""
        job = await self.get_job(job_id)
        return bool(job and job.get("cancelled"))

    async def list_jobs(self, symbol: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
        """List recent jobs sorted by creation time (descending)."""
        job_ids = await self._redis.zrevrange("ml:training:job_timeline", 0, limit - 1)
        results: list[dict[str, Any]] = []
        for j_id in job_ids:
            job = await self.get_job(j_id)
            if job:
                if symbol and job["symbol"].upper() != symbol.upper():
                    continue
                results.append(job)
        return results

    async def pop_next_job_id(self, timeout: int = 1) -> str | None:
        """Pop the next job_id from the queue (blocking pop with timeout)."""
        result = await self._redis.blpop(JOB_QUEUE_KEY, timeout=timeout)
        if result:
            _, job_id = result
            return job_id
        return None

    async def release_lock(self, symbol: str, family: str) -> None:
        """Release the active lock for symbol and family."""
        lock_key = f"{ACTIVE_LOCK_PREFIX}{symbol.upper()}:{family.lower()}"
        await self._redis.delete(lock_key)

    async def emit_heartbeat(self, worker_id: str = "ai-service-worker-1") -> None:
        """Record worker heartbeat in Redis."""
        payload = {
            "worker_id": worker_id,
            "status": "healthy",
            "timestamp": datetime.now(UTC).isoformat(),
        }
        await self._redis.set(
            WORKER_HEARTBEAT_KEY,
            json.dumps(payload),
            ex=WORKER_HEARTBEAT_TTL,
        )

    async def get_heartbeat(self) -> dict[str, Any]:
        """Fetch worker heartbeat status."""
        raw = await self._redis.get(WORKER_HEARTBEAT_KEY)
        if not raw:
            return {
                "status": "degraded",
                "worker_id": None,
                "timestamp": None,
                "alive": False,
                "message": "No active worker heartbeat found within TTL",
            }
        try:
            data = json.loads(raw)
            data["alive"] = True
            return data
        except Exception:
            return {
                "status": "unknown",
                "worker_id": None,
                "timestamp": None,
                "alive": False,
                "message": "Corrupted heartbeat payload",
            }
