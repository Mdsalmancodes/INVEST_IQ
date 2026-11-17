"""
ai-service application factory — infrastructure skeleton only (Phase 1).

Per docs/architecture/02-clean-architecture-folder-frontend.md §5.3:

    app factory + router registration only

No business logic belongs here.

FastAPI's dependency injection is used for application dependencies.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.config import get_settings
from src.observability import (
    configure_logging,
    get_logger,
)
from src.presentation.internal_auth_middleware import (
    InternalServiceAuthMiddleware,
)
from src.presentation.routers.health_router import (
    router as health_router,
)
from src.presentation.routers.metrics_router import (
    router as metrics_router,
)
from src.presentation.routers.ml_router import (
    router as ml_router,
)
from src.presentation.routers.monitoring_router import (
    router as monitoring_router,
)
from src.presentation.routers.portfolio_intelligence_router import (
    router as portfolio_intelligence_router,
)
from src.presentation.routers.backtest_router import (
    router as backtest_router,
)


logger = get_logger(__name__)



# ============================================================================
# APPLICATION LIFESPAN
# ============================================================================


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    """
    Manage application startup and shutdown lifecycle.
    """

    settings = get_settings()

    configure_logging(
        service_name=settings.service_name,
        level=settings.log_level,
    )

    logger.info(
        "service.startup | environment=%s",
        settings.environment,
    )

    # Initialize MLOps background worker and run startup model health audit
    worker = None
    lifecycle = None
    http_client = None
    try:
        import httpx
        from src.application.ml.training_job_queue import TrainingJobQueue
        from src.application.ml.training_worker import TrainingWorker
        from src.application.ml.lifecycle_service import ModelLifecycleService
        from src.infrastructure.http.market_data_repository import HttpMarketDataRepository
        from src.infrastructure.ml.model_registry.file_system_model_registry_repository import (
            FileSystemModelRegistryRepository,
        )

        http_client = httpx.AsyncClient(timeout=30.0)
        market_repo = HttpMarketDataRepository(
            base_url=settings.core_api_base_url,
            client=http_client,
        )
        registry_repo = FileSystemModelRegistryRepository(
            settings.ml_model_registry_storage_path
        )
        queue = TrainingJobQueue.get_instance()

        worker = TrainingWorker(
            queue=queue,
            market_data_repository=market_repo,
            model_registry_repository=registry_repo,
            artifact_storage_root=str(settings.ml_artifact_storage_path),
        )
        await worker.start()
        logger.info("service.startup | ml_training_worker_active")

        lifecycle = ModelLifecycleService(
            registry=registry_repo,
            queue=queue,
            max_staleness_days=settings.ml_max_model_staleness_days,
            market_data_repository=market_repo,
            evaluation_interval_hours=6,
        )
        # Start periodic scheduled evaluation in background (runs startup check immediately, then every 6h)
        await lifecycle.start_scheduler()

    except Exception as exc:
        logger.error("service.startup | mlops_initialization_error: %s", exc, exc_info=True)

    yield

    logger.info("service.shutdown | stopping worker")
    if lifecycle:
        await lifecycle.stop_scheduler()
    if worker:
        await worker.stop()
    if http_client:
        await http_client.aclose()
    logger.info("service.shutdown | completed")


# ============================================================================
# APPLICATION FACTORY
# ============================================================================


def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.

    This function intentionally contains only:

        - application configuration
        - middleware registration
        - router registration

    No business logic is executed here.
    """

    app = FastAPI(
        title="INVEST IQ — ai-service",
        version="0.1.0",
        lifespan=lifespan,
    )

    # ------------------------------------------------------------------------
    # Middleware
    # ------------------------------------------------------------------------

    app.add_middleware(
        InternalServiceAuthMiddleware
    )

    # ------------------------------------------------------------------------
    # Routers
    # ------------------------------------------------------------------------

    app.include_router(
        health_router
    )

    app.include_router(
        ml_router
    )

    app.include_router(
        portfolio_intelligence_router
    )

    app.include_router(
        metrics_router
    )

    app.include_router(
        monitoring_router
    )

    app.include_router(
        backtest_router
    )

    return app



# ============================================================================
# APPLICATION INSTANCE
# ============================================================================


app = create_app()