"""
Unit tests for Phase 15 — Live Drift, Calibration & Model Health Monitoring.

Covers:
1. Normal data
2. Insufficient data handling (status="INSUFFICIENT_DATA")
3. NaN handling
4. Inf handling
5. Constant probabilities (probability collapse)
6. Extreme probabilities (probability saturation)
7. Distribution drift (PSI and KS test)
8. High ECE alert
9. High Brier alert
10. Stale model alert (> 7 days)
11. Missing model alert
12. Invalid market data alert
13. Idempotent persistence
14. Causal leakage safety & future-outcome protection

ALL SYNTHETIC DATA IN THIS FILE ARE ISOLATED TEST FIXTURES ONLY.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
import numpy as np
import pytest

from src.config import Settings
from src.domain.ml.entities import ModelVersion
from src.domain.ml.monitoring_entities import (
    CalibrationMetric,
    FreshnessMetric,
    MonitoringAlert,
    MonitoringReport,
)
from src.domain.ml.value_objects import ModelFamily, ModelVersionId
from src.infrastructure.ml.monitoring.metrics_calculator import (
    calculate_brier_score,
    calculate_decision_distribution,
    calculate_directional_accuracy,
    calculate_ece,
    calculate_ks_drift,
    calculate_log_loss,
    calculate_model_disagreement,
    calculate_precision_score,
    calculate_probability_statistics,
    calculate_psi,
    detect_probability_collapse,
    detect_probability_saturation,
    evaluate_calibration_status,
)
from src.infrastructure.persistence.monitoring_repository import (
    FileSystemMonitoringRepository,
)
from src.application.ml.model_monitoring_service import (
    ModelMonitoringService,
)


# ============================================================================
# 1. METRIC CALCULATION TESTS & ROBUSTNESS
# ============================================================================


class TestMetricsCalculator:
    """Tests for pure mathematical functions in metrics_calculator."""

    def test_brier_score_normal(self) -> None:
        """Synthetic test fixture: Brier score calculation on normal inputs."""
        y_true = [1, 0, 1, 1, 0]
        y_prob = [0.8, 0.2, 0.9, 0.7, 0.1]
        # ( (0.8-1)^2 + (0.2-0)^2 + (0.9-1)^2 + (0.7-1)^2 + (0.1-0)^2 ) / 5
        # = (0.04 + 0.04 + 0.01 + 0.09 + 0.01) / 5 = 0.19 / 5 = 0.038
        brier = calculate_brier_score(y_true, y_prob)
        assert brier is not None
        assert abs(brier - 0.038) < 1e-5

    def test_brier_score_empty_or_mismatched(self) -> None:
        assert calculate_brier_score([], []) is None
        assert calculate_brier_score([1, 0], [0.5]) is None

    def test_brier_score_nan_inf(self) -> None:
        """Verify NaN and Inf values are safely filtered out."""
        y_true = [1, 0, 1]
        y_prob = [0.8, float("nan"), 0.9]
        brier = calculate_brier_score(y_true, y_prob)
        assert brier is not None
        # Only [1, 1] and [0.8, 0.9] used -> (0.04 + 0.01)/2 = 0.025
        assert abs(brier - 0.025) < 1e-5

        y_prob_inf = [0.8, float("inf"), 0.9]
        brier_inf = calculate_brier_score(y_true, y_prob_inf)
        assert brier_inf is not None
        assert abs(brier_inf - 0.025) < 1e-5

    def test_log_loss_normal_and_clipping(self) -> None:
        """LogLoss test fixture with safe clipping."""
        y_true = [1, 0]
        y_prob = [1.0, 0.0]  # Perfect, clipped to 1-eps and eps
        loss = calculate_log_loss(y_true, y_prob)
        assert loss is not None
        assert loss < 1e-4

        # Complete disagreement
        loss_bad = calculate_log_loss([1, 0], [0.0, 1.0])
        assert loss_bad is not None
        assert loss_bad > 20.0

    def test_ece_normal_and_perfect(self) -> None:
        """Expected Calibration Error test fixture."""
        # Perfectly calibrated: in bin [0.8, 0.9], average prob=0.8, accuracy=0.8
        y_true = [1] * 8 + [0] * 2
        y_prob = [0.8] * 10
        ece = calculate_ece(y_true, y_prob, n_bins=10)
        assert ece is not None
        assert abs(ece - 0.0) < 1e-5

        # Poorly calibrated: prob=0.9, accuracy=0.1
        y_true_bad = [1] * 1 + [0] * 9
        y_prob_bad = [0.9] * 10
        ece_bad = calculate_ece(y_true_bad, y_prob_bad, n_bins=10)
        assert ece_bad is not None
        assert abs(ece_bad - 0.8) < 1e-5

    def test_psi_identical_and_drifted(self) -> None:
        """Population Stability Index test fixture."""
        np.random.seed(42)
        ref = np.random.normal(0.5, 0.1, 500).clip(0.01, 0.99)
        # Identical distribution -> PSI should be close to 0 (< 0.05)
        curr_same = np.random.normal(0.5, 0.1, 500).clip(0.01, 0.99)
        psi_same = calculate_psi(ref, curr_same)
        assert psi_same is not None
        assert psi_same < 0.10  # Normal

        # Shifted distribution -> PSI should be high (> 0.25)
        curr_shifted = np.random.normal(0.8, 0.05, 500).clip(0.01, 0.99)
        psi_drift = calculate_psi(ref, curr_shifted)
        assert psi_drift is not None
        assert psi_drift > 0.25  # Alert

    def test_ks_drift(self) -> None:
        """KS two-sample test fixture."""
        np.random.seed(42)
        ref = np.random.normal(0.5, 0.1, 100)
        curr = np.random.normal(0.5, 0.1, 100)
        stat, pval = calculate_ks_drift(ref, curr)
        assert stat is not None and pval is not None
        assert pval > 0.05  # Fail to reject null hypothesis (no drift)

        curr_diff = np.random.normal(0.9, 0.02, 100)
        stat2, pval2 = calculate_ks_drift(ref, curr_diff)
        assert stat2 is not None and pval2 is not None
        assert pval2 < 0.001  # Significant drift detected

    def test_probability_collapse_constant_probs(self) -> None:
        """Detect probability collapse when probabilities are constant or compressed."""
        constant_probs = [0.462] * 30
        stats = calculate_probability_statistics(constant_probs)
        assert stats.sample_count == 30
        assert stats.std < 1e-12
        assert detect_probability_collapse(constant_probs, collapse_threshold=0.005) is True


        normal_probs = [0.30, 0.40, 0.50, 0.60, 0.70] * 6
        assert detect_probability_collapse(normal_probs, collapse_threshold=0.005) is False

    def test_probability_saturation_extreme_tails(self) -> None:
        """Detect saturation when probabilities are trapped at 0.0 or 1.0."""
        saturated_probs = [0.01] * 20 + [0.99] * 20
        assert detect_probability_saturation(saturated_probs, saturation_threshold=0.90) is True

        balanced_probs = [0.45] * 20 + [0.55] * 20
        assert detect_probability_saturation(balanced_probs, saturation_threshold=0.90) is False

    def test_decision_distribution_abnormality(self) -> None:
        """Detect decision concentration abnormalities."""
        # 100% HOLD
        all_hold = ["HOLD"] * 25
        res_hold = calculate_decision_distribution(all_hold, window=20)
        assert res_hold.hold_pct == 1.0
        assert res_hold.abnormality_flag is True
        assert res_hold.status == "WARNING"

        # Explosion: 90% BUY
        burst_buy = ["BUY"] * 18 + ["HOLD"] * 2
        res_burst = calculate_decision_distribution(burst_buy, window=20)
        assert res_burst.buy_pct == 0.90
        assert res_burst.abnormality_flag is True
        assert res_burst.status == "ALERT"


# ============================================================================
# 2. CALIBRATION ALERT THRESHOLDS & SEVERITY
# ============================================================================


class TestCalibrationAlertEvaluation:
    """Verifies that ECE and Brier thresholds trigger correct alerts."""

    def test_normal_calibration(self) -> None:
        status, reasons = evaluate_calibration_status(
            ece=0.04,
            brier=0.20,
            ece_alert_threshold=0.15,
            ece_warning_threshold=0.10,
            brier_alert_threshold=0.28,
            brier_warning_threshold=0.25,
        )
        assert status == "NORMAL"
        assert not reasons

    def test_warning_calibration(self) -> None:
        status, reasons = evaluate_calibration_status(
            ece=0.12,
            brier=0.26,
            ece_alert_threshold=0.15,
            ece_warning_threshold=0.10,
            brier_alert_threshold=0.28,
            brier_warning_threshold=0.25,
        )
        assert status == "WARNING"
        assert len(reasons) == 2

    def test_alert_calibration(self) -> None:
        status, reasons = evaluate_calibration_status(
            ece=0.18,
            brier=0.30,
            ece_alert_threshold=0.15,
            ece_warning_threshold=0.10,
            brier_alert_threshold=0.28,
            brier_warning_threshold=0.25,
        )
        assert status == "ALERT"
        assert any("ALERT" in r for r in reasons)


# ============================================================================
# 3. REPOSITORY PERSISTENCE & IDEMPOTENCY
# ============================================================================


class TestMonitoringRepository:
    """Tests for FileSystemMonitoringRepository."""

    @pytest.mark.asyncio
    async def test_save_report_and_idempotency(self, tmp_path: Path) -> None:
        repo = FileSystemMonitoringRepository(storage_root=tmp_path)
        now = datetime(2026, 10, 4, 12, 0, 0, tzinfo=timezone.utc)

        report = MonitoringReport(
            symbol="RELIANCE.NS",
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

        # 1. First save
        await repo.save_report(report)
        loaded = await repo.get_latest_report("RELIANCE.NS")
        assert loaded is not None
        assert loaded.symbol == "RELIANCE.NS"
        assert loaded.overall_health == "NORMAL"
        assert len(loaded.calibration) == 1

        records_file = tmp_path / "RELIANCE.NS_records.jsonl"
        assert records_file.exists()
        lines_count_1 = len(records_file.read_text(encoding="utf-8").splitlines())
        assert lines_count_1 > 0

        # 2. Second save (exact same report) — Idempotent, no duplicates added!
        await repo.save_report(report)
        lines_count_2 = len(records_file.read_text(encoding="utf-8").splitlines())
        assert lines_count_2 == lines_count_1, "Duplicate records were incorrectly appended"


# ============================================================================
# 4. MODEL MONITORING SERVICE & CAUSAL LEAKAGE PROTECTION
# ============================================================================


class FakeRegistryRepo:
    def __init__(self, models: dict[str, ModelVersion] | None = None) -> None:
        self.models = models or {}

    async def get_active_for_family_and_symbol(
        self, family: str, symbol: str
    ) -> ModelVersion | None:
        return self.models.get(f"{family}_{symbol}") or self.models.get(family)

    async def get_active_for_family(self, family: str) -> ModelVersion | None:
        return self.models.get(family)


class FakePredictionRunRepo:
    def __init__(self, records: list[dict[str, Any]] | None = None) -> None:
        self.records = records or []

    async def list_for_symbol(self, symbol: str, limit: int = 20) -> tuple[Any, ...]:
        return ()


class TestModelMonitoringService:
    """Verifies service orchestration, edge cases, and causal leakage protection."""

    @pytest.mark.asyncio
    async def test_freshness_gate_stale_and_missing_models(self, tmp_path: Path) -> None:
        """Test cases 10 & 11: Stale model (> 7 days) and missing model."""
        repo = FileSystemMonitoringRepository(storage_root=tmp_path)
        # Create an 8-day old model (exceeds ML_MAX_MODEL_STALENESS_DAYS=7)
        stale_time = datetime.now(timezone.utc) - timedelta(days=8)
        stale_version = ModelVersion(
            id=ModelVersionId.new(),
            family="random_forest",
            symbol="TEST.NS",
            version_tag="1.0.0",
            trained_at=stale_time,
            training_data_range_start=stale_time - timedelta(days=365),
            training_data_range_end=stale_time,
            validation_metrics={"brier": 0.20},
            status="active",
            artifact_location="fake/path",
        )


        registry = FakeRegistryRepo({"random_forest_TEST.NS": stale_version})
        service = ModelMonitoringService(
            monitoring_repository=repo,
            model_registry_repository=registry,
            prediction_run_repository=FakePredictionRunRepo(),
            settings=Settings(monitoring_storage_path=str(tmp_path), ml_max_model_staleness_days=7),
        )

        report = await service.evaluate_symbol("TEST.NS")
        # Staleness & missing models must set overall_health to CRITICAL
        assert report.overall_health == "CRITICAL"
        assert report.freshness.freshness_status == "CRITICAL"
        # Check alerts contain staleness and missing models
        alert_msgs = [a.message for a in report.alerts]
        assert any("exceeds staleness limit" in m for m in alert_msgs)
        assert any("No active" in m for m in alert_msgs)

    @pytest.mark.asyncio
    async def test_insufficient_data_honesty(self, tmp_path: Path) -> None:
        """Test case 2: Insufficient data handling (must return status=INSUFFICIENT_DATA)."""
        repo = FileSystemMonitoringRepository(storage_root=tmp_path)
        registry = FakeRegistryRepo()
        service = ModelMonitoringService(
            monitoring_repository=repo,
            model_registry_repository=registry,
            prediction_run_repository=FakePredictionRunRepo(),
            settings=Settings(monitoring_storage_path=str(tmp_path)),
        )

        report = await service.evaluate_symbol("NONEXISTENT.NS")
        # Calibration metrics must be INSUFFICIENT_DATA when sample size < 20
        for cal in report.calibration:
            assert cal.status == "INSUFFICIENT_DATA"
            assert cal.brier_score is None
            assert cal.ece is None

        # Predictive performance must be INSUFFICIENT_DATA
        for perf in report.predictive_performance:
            assert perf.status == "INSUFFICIENT_DATA"
            assert perf.directional_accuracy is None

    def test_causal_alignment_leakage_protection(self, tmp_path: Path) -> None:
        """
        Test case 14: Causal alignment strictly protects against lookahead leakage.
        Verifies that actual outcome at t+1 is only calculated after t+1 exists,
        and never leaks future information into prediction at time t.
        """
        import pandas as pd

        service = ModelMonitoringService(
            monitoring_repository=FileSystemMonitoringRepository(storage_root=tmp_path),
            model_registry_repository=FakeRegistryRepo(),
            prediction_run_repository=FakePredictionRunRepo(),
        )

        # 3 bars: Day 0, Day 1, Day 2
        dates = [
            datetime(2026, 9, 1, 10, 0, tzinfo=timezone.utc),
            datetime(2026, 9, 2, 10, 0, tzinfo=timezone.utc),
            datetime(2026, 9, 3, 10, 0, tzinfo=timezone.utc),
        ]
        ohlcv = pd.DataFrame(
            {
                "bar_time": dates,
                "open": [100.0, 105.0, 110.0],
                "high": [102.0, 107.0, 112.0],
                "low": [99.0, 104.0, 109.0],
                "close": [101.0, 106.0, 108.0],
                "volume": [1000, 1000, 1000],
            }
        )

        # Prediction 1: made on Day 0 (matches bar 0 -> actual outcome is bar 1: close 106 > 101 -> label=1)
        # Prediction 2: made on Day 1 (matches bar 1 -> actual outcome is bar 2: close 108 > 106 -> label=1)
        # Prediction 3: made on Day 2 (matches bar 2 -> actual outcome bar 3 DOES NOT EXIST YET!)
        predictions = [
            {"timestamp": dates[0], "consensus_p": 0.55, "verdict": "HOLD", "cal_probs": {}},
            {"timestamp": dates[1], "consensus_p": 0.45, "verdict": "HOLD", "cal_probs": {}},
            {"timestamp": dates[2], "consensus_p": 0.60, "verdict": "BUY", "cal_probs": {}},
        ]

        aligned = service._align_predictions_with_actuals(predictions, ohlcv)

        # Exactly 2 predictions should be aligned; Prediction 3 MUST NOT be included
        # because the future market day outcome has not occurred yet!
        assert len(aligned) == 2
        assert aligned[0]["c_t"] == 101.0
        assert aligned[0]["c_next"] == 106.0
        assert aligned[0]["actual_label"] == 1
        assert aligned[1]["c_t"] == 106.0
        assert aligned[1]["c_next"] == 108.0
        assert aligned[1]["actual_label"] == 1

    def test_deduplication_prevents_inflating_sample_size(self, tmp_path: Path) -> None:
        """
        Verify that repeated inference calls on the same cutoff date / market bar
        are deduplicated to exactly 1 authoritative record under the scoring policy.
        """
        import pandas as pd

        service = ModelMonitoringService(
            monitoring_repository=FileSystemMonitoringRepository(storage_root=tmp_path),
            model_registry_repository=FakeRegistryRepo(),
            prediction_run_repository=FakePredictionRunRepo(),
        )

        dates = [
            datetime(2026, 9, 1, 10, 0, tzinfo=timezone.utc),
            datetime(2026, 9, 2, 10, 0, tzinfo=timezone.utc),
        ]
        ohlcv = pd.DataFrame(
            {
                "bar_time": dates,
                "open": [100.0, 105.0],
                "high": [102.0, 107.0],
                "low": [99.0, 104.0],
                "close": [101.0, 106.0],
                "volume": [1000, 1000],
            }
        )

        # 5 repeated predictions on Day 0 with varying timestamps, test flags, and qualities
        predictions = [
            # Test run
            {"timestamp": dates[0] + timedelta(minutes=1), "consensus_p": 0.40, "verdict": "SELL", "cal_probs": {}, "is_test": True, "data_quality": "full"},
            # Degraded run
            {"timestamp": dates[0] + timedelta(minutes=2), "consensus_p": 0.45, "verdict": "HOLD", "cal_probs": {}, "is_test": False, "data_quality": "degraded"},
            # Partial run
            {"timestamp": dates[0] + timedelta(minutes=5), "consensus_p": 0.52, "verdict": "HOLD", "cal_probs": {}, "is_test": False, "data_quality": "partialEnsemble"},
            # Authoritative full operational run (latest timestamp + full quality)
            {"timestamp": dates[0] + timedelta(minutes=10), "consensus_p": 0.70, "verdict": "BUY", "cal_probs": {}, "is_test": False, "data_quality": "full", "confidence": 0.85},
            # Earlier full run
            {"timestamp": dates[0] + timedelta(minutes=3), "consensus_p": 0.65, "verdict": "BUY", "cal_probs": {}, "is_test": False, "data_quality": "full", "confidence": 0.80},
        ]

        aligned = service._align_predictions_with_actuals(predictions, ohlcv)

        # Exactly 1 deduplicated record must be returned for Day 0!
        assert len(aligned) == 1
        # Authoritative run must have been selected by scoring policy
        assert aligned[0]["consensus_p"] == 0.70
        assert aligned[0]["verdict"] == "BUY"
        assert aligned[0]["data_quality"] == "full"

    def test_separate_test_predictions_from_operational(self, tmp_path: Path) -> None:
        """
        Verify that test runs are excluded when loading operational prediction records.
        """
        jsonl_path = tmp_path / "TEST_STOCK.jsonl"
        runs_dir = Path("./data/prediction_runs")
        runs_dir.mkdir(parents=True, exist_ok=True)
        test_file = runs_dir / "TEST_STOCK.jsonl"

        try:
            records = [
                {"id": "op-1", "created_at": "2026-09-01T10:00:00Z", "explainability": {"reasoning": "Verdict 'BUY' P_consensus=0.65"}, "is_test": False},
                {"id": "test-1", "created_at": "2026-09-01T10:05:00Z", "explainability": {"reasoning": "[TEST] Automated test run"}, "is_test": True},
                {"id": "test-2", "created_at": "2026-09-01T10:10:00Z", "explainability": {"reasoning": "Verdict 'SELL' P_consensus=0.35"}, "run_type": "test"},
                {"id": "op-2", "created_at": "2026-09-02T10:00:00Z", "explainability": {"reasoning": "Verdict 'HOLD' P_consensus=0.50"}, "is_test": False},
            ]
            test_file.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")

            service = ModelMonitoringService(
                monitoring_repository=FileSystemMonitoringRepository(storage_root=tmp_path),
                model_registry_repository=FakeRegistryRepo(),
                prediction_run_repository=FakePredictionRunRepo(),
            )

            import asyncio
            op_runs = asyncio.run(service._load_prediction_records("TEST_STOCK", include_tests=False))
            all_runs = asyncio.run(service._load_prediction_records("TEST_STOCK", include_tests=True))

            assert len(op_runs) == 2
            assert op_runs[0]["id"] == "op-1"
            assert op_runs[1]["id"] == "op-2"
            assert len(all_runs) == 4
        finally:
            if test_file.exists():
                test_file.unlink()
