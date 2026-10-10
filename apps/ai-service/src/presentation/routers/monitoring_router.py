"""
Monitoring Router — Phase 15 Model Health, Drift, and Calibration Monitoring API.

Exposes read-only endpoints:
- GET  /api/v1/ml/monitoring/{symbol}
- POST /api/v1/ml/monitoring/{symbol}/evaluate
- GET  /api/v1/ml/monitoring/{symbol}/records
- GET  /api/v1/ml/monitoring/summary
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.application.ml.model_monitoring_service import ModelMonitoringService
from src.domain.ml.monitoring_entities import MonitoringReport
from src.infrastructure.persistence.monitoring_repository import (
    FileSystemMonitoringRepository,
    _report_to_dict,
)
from src.presentation.dependencies.ml_use_cases import (
    get_monitoring_repository,
    get_monitoring_service,
)

router = APIRouter(
    prefix="/api/v1/ml/monitoring",
    tags=["Model Monitoring"],
)

PRODUCTION_ASSETS = (
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS",
)


@router.get(
    "/summary",
    summary="Get multi-asset health summary across all production assets",
    response_model=dict[str, Any],
)
async def get_multi_asset_summary(
    monitoring_service: Annotated[
        ModelMonitoringService,
        Depends(get_monitoring_service),
    ],
    monitoring_repo: Annotated[
        FileSystemMonitoringRepository,
        Depends(get_monitoring_repository),
    ],
) -> dict[str, Any]:
    """Retrieve the latest health status and key alerts across all 5 production assets."""
    summary: dict[str, Any] = {}
    for sym in PRODUCTION_ASSETS:
        report = await monitoring_repo.get_latest_report(sym)
        if report is None:
            # Generate initial report on-demand if none exists yet
            try:
                report = await monitoring_service.evaluate_symbol(sym)
            except Exception as e:
                summary[sym] = {"status": "ERROR", "error": str(e)}
                continue

        summary[sym] = {
            "symbol": sym,
            "overall_health": report.overall_health,
            "latest_market_bar": report.latest_market_bar,
            "current_consensus_probability": report.current_consensus_probability,
            "current_verdict": report.current_verdict,
            "freshness_status": report.freshness.freshness_status,
            "alert_count": len(report.alerts),
            "alerts": [
                {
                    "severity": a.severity,
                    "component": a.component,
                    "metric_name": a.metric_name,
                    "message": a.message,
                }
                for a in report.alerts
            ],
            "evaluation_timestamp": report.timestamp.isoformat(),
        }
    return summary


@router.get(
    "/{symbol}",
    summary="Get latest monitoring report for a specific symbol",
    response_model=dict[str, Any],
)
async def get_monitoring_report(
    symbol: str,
    monitoring_service: Annotated[
        ModelMonitoringService,
        Depends(get_monitoring_service),
    ],
    monitoring_repo: Annotated[
        FileSystemMonitoringRepository,
        Depends(get_monitoring_repository),
    ],
    refresh: bool = Query(
        False,
        description="Force recalculation of monitoring metrics rather than returning cached latest report",
    ),
) -> dict[str, Any]:

    """
    Get detailed model health, drift, and calibration monitoring report.

    Distinguishes:
    - Prediction-time metrics (available immediately)
    - Outcome-dependent metrics (strictly causal, returns INSUFFICIENT_DATA if future actuals not yet realized)
    """
    sym = symbol.upper()
    if not refresh:
        cached = await monitoring_repo.get_latest_report(sym)
        if cached is not None:
            return _report_to_dict(cached)

    try:
        report = await monitoring_service.evaluate_symbol(sym)
        return _report_to_dict(report)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Monitoring evaluation failed for {sym}: {e}",
        ) from e


@router.post(
    "/{symbol}/evaluate",
    summary="Trigger an on-demand monitoring evaluation for a symbol",
    response_model=dict[str, Any],
)
async def evaluate_symbol_on_demand(
    symbol: str,
    monitoring_service: Annotated[
        ModelMonitoringService,
        Depends(get_monitoring_service),
    ],
) -> dict[str, Any]:
    """Execute an idempotent on-demand model monitoring evaluation."""
    sym = symbol.upper()
    try:
        report = await monitoring_service.evaluate_symbol(sym)
        return _report_to_dict(report)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Evaluation failed for {sym}: {e}",
        ) from e


@router.get(
    "/{symbol}/records",
    summary="Query historical evaluation metric records for a symbol",
    response_model=list[dict[str, Any]],
)
async def list_monitoring_records(
    symbol: str,
    monitoring_repo: Annotated[
        FileSystemMonitoringRepository,
        Depends(get_monitoring_repository),
    ],
    metric_name: str | None = Query(None, description="Filter by metric name"),
    limit: int = Query(100, ge=1, le=500),
) -> list[dict[str, Any]]:

    """Query append-only historical metric records for auditing or charting."""
    records = await monitoring_repo.list_records(
        symbol=symbol.upper(),
        metric_name=metric_name,
        limit=limit,
    )
    return [
        {
            "timestamp": r.timestamp.isoformat(),
            "symbol": r.symbol,
            "model_family": r.model_family,
            "metric_name": r.metric_name,
            "metric_value": r.metric_value,
            "reference_value": r.reference_value,
            "threshold": r.threshold,
            "severity": r.severity,
            "sample_count": r.sample_count,
            "evaluation_window": r.evaluation_window,
            "status": r.status,
            "notes": r.notes,
        }
        for r in records
    ]
