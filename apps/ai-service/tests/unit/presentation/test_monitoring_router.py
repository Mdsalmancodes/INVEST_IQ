"""
Router tests for Phase 15 Model Health, Drift, and Calibration Monitoring endpoints:
- GET  /api/v1/ml/monitoring/{symbol}
- POST /api/v1/ml/monitoring/{symbol}/evaluate
- GET  /api/v1/ml/monitoring/{symbol}/records
- GET  /api/v1/ml/monitoring/summary
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import pytest
from fastapi.testclient import TestClient

from src.application.ml.model_monitoring_service import ModelMonitoringService
from src.domain.ml.monitoring_entities import (
    CalibrationMetric,
    FreshnessMetric,
    MonitoringAlert,
    MonitoringRecord,
    MonitoringReport,
)
from src.infrastructure.ml.monitoring.metrics_calculator import (
    calculate_model_disagreement,
)
from src.infrastructure.persistence.monitoring_repository import (
    FileSystemMonitoringRepository,
)
from src.presentation.dependencies.ml_use_cases import (
    get_monitoring_repository,
    get_monitoring_service,
)
from tests.unit.presentation._fixtures import app, build_test_client


@pytest.fixture
def client() -> Iterator[TestClient]:
    yield build_test_client()
    app.dependency_overrides.clear()


class FakeMonitoringRepo:
    def __init__(self, reports: dict[str, MonitoringReport] | None = None) -> None:
        self.reports = reports or {}
        self.records: list[MonitoringRecord] = []

    async def get_latest_report(self, symbol: str) -> MonitoringReport | None:
        return self.reports.get(symbol.upper())

    async def save_report(self, report: MonitoringReport) -> None:
        self.reports[report.symbol.upper()] = report

    async def list_records(
        self, symbol: str, metric_name: str | None = None, limit: int = 100
    ) -> list[MonitoringRecord]:
        return self.records


class FakeMonitoringService:
    def __init__(self, repo: FakeMonitoringRepo) -> None:
        self._repo = repo

    async def evaluate_symbol(self, symbol: str) -> MonitoringReport:
        now = datetime(2026, 10, 4, 12, 0, 0, tzinfo=timezone.utc)
        rep = MonitoringReport(
            symbol=symbol.upper(),
            timestamp=now,
            overall_health="NORMAL",
            latest_market_bar="2026-09-30T18:30:00+00:00",
            current_consensus_probability=0.4677,
            current_verdict="HOLD",
            freshness=FreshnessMetric(
                market_data_bar_time="2026-09-30T18:30:00+00:00",
                market_data_age_days=3.7,
                model_age_days={"rf": 0.5, "xgb": 0.5},
                freshness_status="NORMAL",
            ),
            calibration=(
                CalibrationMetric(
                    model_family="random_forest",
                    window=20,
                    brier_score=0.2475,
                    log_loss=0.6881,
                    ece=0.0054,
                    sample_count=20,
                    status="NORMAL",
                ),
            ),
            probability_distributions=(),
            distribution_drift=(),
            decision_distribution=(),
            predictive_performance=(),
            model_disagreement=calculate_model_disagreement([[0.46, 0.46, 0.46, 0.46]], [0.46]),
            alerts=(),
        )
        await self._repo.save_report(rep)
        return rep


class TestMonitoringRouter:
    def test_get_monitoring_report_cached_and_evaluated(self, client: TestClient) -> None:
        repo = FakeMonitoringRepo()
        service = FakeMonitoringService(repo)
        app.dependency_overrides[get_monitoring_repository] = lambda: repo
        app.dependency_overrides[get_monitoring_service] = lambda: service

        # 1. Request when not cached triggers evaluate
        resp = client.get("/api/v1/ml/monitoring/RELIANCE.NS")
        assert resp.status_code == 200
        data = resp.json()
        assert data["symbol"] == "RELIANCE.NS"
        assert data["overall_health"] == "NORMAL"
        assert data["current_verdict"] == "HOLD"
        assert len(data["calibration"]) == 1

        # 2. Subsequent request uses cached report
        resp2 = client.get("/api/v1/ml/monitoring/RELIANCE.NS")
        assert resp2.status_code == 200
        assert resp2.json()["symbol"] == "RELIANCE.NS"

    def test_evaluate_on_demand_endpoint(self, client: TestClient) -> None:
        repo = FakeMonitoringRepo()
        service = FakeMonitoringService(repo)
        app.dependency_overrides[get_monitoring_repository] = lambda: repo
        app.dependency_overrides[get_monitoring_service] = lambda: service

        resp = client.post("/api/v1/ml/monitoring/TCS.NS/evaluate")
        assert resp.status_code == 200
        data = resp.json()
        assert data["symbol"] == "TCS.NS"
        assert data["overall_health"] == "NORMAL"

    def test_list_records_endpoint(self, client: TestClient) -> None:
        repo = FakeMonitoringRepo()
        repo.records.append(
            MonitoringRecord(
                timestamp=datetime(2026, 10, 4, 12, 0, 0, tzinfo=timezone.utc),
                symbol="RELIANCE.NS",
                model_family="random_forest",
                metric_name="brier_score",
                metric_value=0.2475,
                reference_value=None,
                threshold=0.28,
                severity="NORMAL",
                sample_count=20,
                evaluation_window=20,
                status="NORMAL",
            )
        )
        service = FakeMonitoringService(repo)
        app.dependency_overrides[get_monitoring_repository] = lambda: repo
        app.dependency_overrides[get_monitoring_service] = lambda: service

        resp = client.get("/api/v1/ml/monitoring/RELIANCE.NS/records")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["metric_name"] == "brier_score"
        assert data[0]["metric_value"] == 0.2475

    def test_multi_asset_summary_endpoint(self, client: TestClient) -> None:
        repo = FakeMonitoringRepo()
        service = FakeMonitoringService(repo)
        app.dependency_overrides[get_monitoring_repository] = lambda: repo
        app.dependency_overrides[get_monitoring_service] = lambda: service

        resp = client.get("/api/v1/ml/monitoring/summary")
        assert resp.status_code == 200
        data = resp.json()
        assert "RELIANCE.NS" in data
        assert "TCS.NS" in data
        assert "INFY.NS" in data
        assert "HDFCBANK.NS" in data
        assert "ICICIBANK.NS" in data
        assert data["RELIANCE.NS"]["overall_health"] == "NORMAL"
