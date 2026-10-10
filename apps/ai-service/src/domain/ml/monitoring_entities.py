"""
Domain entities for Model Drift, Calibration and Model Health Monitoring.

INVEST IQ — Phase 15.

Defines pure domain entities and value objects for:
- Probability calibration tracking (Brier, LogLoss, ECE across rolling windows)
- Probability distribution statistics and collapse/saturation detection
- Distribution drift metrics (PSI, KS statistic and p-value)
- Decision distribution metrics (BUY/SELL/HOLD frequencies and abnormality detection)
- Predictive performance metrics (directional accuracy, BUY/SELL precision, returns, error)
- Model disagreement metrics (pairwise disagreement, consensus distance, divergence frequency)
- System freshness & model availability tracking
- Consolidated health status & alerts
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal


MonitoringSeverity = Literal["NORMAL", "WARNING", "ALERT", "CRITICAL"]
MonitoringStatus = Literal["NORMAL", "WARNING", "ALERT", "CRITICAL", "INSUFFICIENT_DATA"]


@dataclass(frozen=True, slots=True)
class CalibrationMetric:
    """Rolling calibration evaluation for a probabilistic model."""

    model_family: str
    window: int
    brier_score: float | None
    log_loss: float | None
    ece: float | None
    sample_count: int
    status: MonitoringStatus
    alert_reasons: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class ProbabilityDistributionMetric:
    """Statistical summary of model or consensus output probabilities."""

    model_family: str
    mean: float | None
    median: float | None
    std: float | None
    min: float | None
    max: float | None
    p5: float | None
    p95: float | None
    sample_count: int
    is_collapsed: bool = False
    is_saturated: bool = False
    status: MonitoringStatus = "NORMAL"
    notes: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class DriftMetric:
    """Distribution drift comparison against a causally valid reference window."""

    model_family: str
    metric_type: str  # "PSI" or "KS"
    statistic: float | None
    p_value: float | None
    threshold: float
    status: MonitoringStatus
    reference_window_desc: str
    notes: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class DecisionDistributionMetric:
    """Rolling distribution of decision verdicts (BUY, SELL, HOLD)."""

    window: int
    buy_count: int
    sell_count: int
    hold_count: int
    total_count: int
    buy_pct: float
    sell_pct: float
    hold_pct: float
    abnormality_flag: bool = False
    status: MonitoringStatus = "NORMAL"
    notes: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class PredictivePerformanceMetric:
    """Causal out-of-sample predictive performance tracking."""

    window: int
    sample_count: int
    directional_accuracy: float | None
    buy_precision: float | None
    sell_precision: float | None
    avg_realized_return: float | None
    avg_predicted_return: float | None
    prediction_error_mae: float | None
    prediction_error_rmse: float | None
    status: MonitoringStatus = "NORMAL"
    notes: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class DisagreementMetric:
    """Cross-model consensus dispersion and disagreement metrics."""

    mean_pairwise_disagreement: float | None
    max_disagreement: float | None
    consensus_distance: float | None
    divergence_frequency: float | None
    sample_count: int
    status: MonitoringStatus = "NORMAL"


@dataclass(frozen=True, slots=True)
class FreshnessMetric:
    """Data and model freshness gate monitoring."""

    market_data_bar_time: str | None
    market_data_age_days: float | None
    model_age_days: dict[str, float | None]
    freshness_status: MonitoringStatus
    missing_models: tuple[str, ...] = ()
    missing_news_count: int = 0
    max_allowed_staleness_days: int = 7


@dataclass(frozen=True, slots=True)
class MonitoringAlert:
    """Individual monitoring alert or warning item."""

    timestamp: datetime
    symbol: str
    component: str
    metric_name: str
    metric_value: float | str | None
    threshold: float | str | None
    severity: MonitoringSeverity
    message: str


@dataclass(frozen=True, slots=True)
class MonitoringRecord:
    """Individual monitoring metric record for persistence."""

    timestamp: datetime
    symbol: str
    model_family: str
    metric_name: str
    metric_value: float | str | None
    reference_value: float | str | None
    threshold: float | str | None
    severity: MonitoringSeverity
    sample_count: int
    evaluation_window: int | str
    status: MonitoringStatus
    notes: str = ""


@dataclass(frozen=True, slots=True)
class MonitoringReport:
    """Consolidated model health, drift, and calibration monitoring report."""

    symbol: str
    timestamp: datetime
    overall_health: MonitoringSeverity
    latest_market_bar: str | None
    current_consensus_probability: float | None
    current_verdict: str | None
    freshness: FreshnessMetric
    calibration: tuple[CalibrationMetric, ...]
    probability_distributions: tuple[ProbabilityDistributionMetric, ...]
    distribution_drift: tuple[DriftMetric, ...]
    decision_distribution: tuple[DecisionDistributionMetric, ...]
    predictive_performance: tuple[PredictivePerformanceMetric, ...]
    model_disagreement: DisagreementMetric
    alerts: tuple[MonitoringAlert, ...]

