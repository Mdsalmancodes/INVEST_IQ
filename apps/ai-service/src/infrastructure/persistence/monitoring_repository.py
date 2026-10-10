"""
FileSystemMonitoringRepository — Persistence layer for Phase 15 Model Health, Drift,
and Calibration Monitoring.

Stores:
1. Latest consolidated monitoring report snapshot per symbol:
   `<storage_root>/<SYMBOL>_latest.json`
2. Append-only, idempotent evaluation records log per symbol:
   `<storage_root>/<SYMBOL>_records.jsonl`

Idempotent: Re-evaluating the exact same timestamp/bar does not corrupt state or create
uncontrolled duplicates.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.domain.ml.monitoring_entities import (
    CalibrationMetric,
    DecisionDistributionMetric,
    DisagreementMetric,
    DriftMetric,
    FreshnessMetric,
    MonitoringAlert,
    MonitoringRecord,
    MonitoringReport,
    PredictivePerformanceMetric,
    ProbabilityDistributionMetric,
)


class FileSystemMonitoringRepository:
    """Filesystem repository for monitoring reports and metrics records."""

    def __init__(self, storage_root: str | Path = "./data/monitoring") -> None:
        self._root = Path(storage_root)

    def _ensure_dir(self) -> None:
        self._root.mkdir(parents=True, exist_ok=True)

    async def save_report(self, report: MonitoringReport) -> None:
        """Persist latest report snapshot and append its decomposed records."""
        self._ensure_dir()
        symbol = report.symbol.upper()

        # 1. Save latest report snapshot as formatted JSON
        report_path = self._root / f"{symbol}_latest.json"
        report_dict = _report_to_dict(report)
        temp_path = self._root / f"{symbol}_latest.tmp"
        temp_path.write_text(json.dumps(report_dict, indent=2), encoding="utf-8")
        temp_path.replace(report_path)

        # 2. Decompose into records and append idempotently
        records = _decompose_report_to_records(report)
        await self.save_records(records)

    async def get_latest_report(self, symbol: str) -> MonitoringReport | None:
        """Load the latest monitoring report snapshot for a symbol."""
        report_path = self._root / f"{symbol.upper()}_latest.json"
        if not report_path.exists():
            return None
        try:
            data = json.loads(report_path.read_text(encoding="utf-8"))
            return _dict_to_report(data)
        except Exception:
            return None

    async def save_records(self, records: list[MonitoringRecord]) -> None:
        """Append records to `<symbol>_records.jsonl`, ensuring idempotency."""
        if not records:
            return
        self._ensure_dir()
        symbol = records[0].symbol.upper()
        records_path = self._root / f"{symbol}_records.jsonl"

        # Read existing keys to prevent duplicates for the same run
        existing_keys: set[str] = set()
        if records_path.exists():
            for line in records_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                try:
                    entry = json.loads(line)
                    k = _record_key(entry)
                    existing_keys.add(k)
                except Exception:
                    continue

        lines_to_append: list[str] = []
        for r in records:
            r_dict = _record_to_dict(r)
            k = _record_key(r_dict)
            if k not in existing_keys:
                existing_keys.add(k)
                lines_to_append.append(json.dumps(r_dict))

        if lines_to_append:
            with records_path.open("a", encoding="utf-8") as f:
                for line in lines_to_append:
                    f.write(line + "\n")

    async def list_records(
        self,
        symbol: str,
        metric_name: str | None = None,
        limit: int = 100,
    ) -> list[MonitoringRecord]:
        """Read historical metric records for a symbol, most-recent first."""
        records_path = self._root / f"{symbol.upper()}_records.jsonl"
        if not records_path.exists():
            return []
        lines = [line for line in records_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        result: list[MonitoringRecord] = []
        for line in reversed(lines):
            try:
                data = json.loads(line)
                if metric_name and data.get("metric_name") != metric_name:
                    continue
                result.append(_dict_to_record(data))
                if len(result) >= limit:
                    break
            except Exception:
                continue
        return result


def _record_key(entry: dict[str, Any]) -> str:
    """Generate unique deduplication key for a record."""
    return f"{entry.get('timestamp')}:{entry.get('symbol')}:{entry.get('model_family')}:{entry.get('metric_name')}:{entry.get('evaluation_window')}"


def _record_to_dict(record: MonitoringRecord) -> dict[str, Any]:
    return {
        "timestamp": record.timestamp.isoformat(),
        "symbol": record.symbol,
        "model_family": record.model_family,
        "metric_name": record.metric_name,
        "metric_value": record.metric_value,
        "reference_value": record.reference_value,
        "threshold": record.threshold,
        "severity": record.severity,
        "sample_count": record.sample_count,
        "evaluation_window": record.evaluation_window,
        "status": record.status,
        "notes": record.notes,
    }


def _dict_to_record(data: dict[str, Any]) -> MonitoringRecord:
    ts = datetime.fromisoformat(data["timestamp"])
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return MonitoringRecord(
        timestamp=ts,
        symbol=data["symbol"],
        model_family=data["model_family"],
        metric_name=data["metric_name"],
        metric_value=data.get("metric_value"),
        reference_value=data.get("reference_value"),
        threshold=data.get("threshold"),
        severity=data["severity"],
        sample_count=data["sample_count"],
        evaluation_window=data["evaluation_window"],
        status=data["status"],
        notes=data.get("notes", ""),
    )


def _report_to_dict(report: MonitoringReport) -> dict[str, Any]:
    return {
        "symbol": report.symbol,
        "timestamp": report.timestamp.isoformat(),
        "overall_health": report.overall_health,
        "latest_market_bar": report.latest_market_bar,
        "current_consensus_probability": report.current_consensus_probability,
        "current_verdict": report.current_verdict,
        "freshness": asdict(report.freshness),
        "calibration": [asdict(c) for c in report.calibration],
        "probability_distributions": [asdict(p) for p in report.probability_distributions],
        "distribution_drift": [asdict(d) for d in report.distribution_drift],
        "decision_distribution": [asdict(d) for d in report.decision_distribution],
        "predictive_performance": [asdict(p) for p in report.predictive_performance],
        "model_disagreement": asdict(report.model_disagreement),
        "alerts": [
            {
                "timestamp": a.timestamp.isoformat(),
                "symbol": a.symbol,
                "component": a.component,
                "metric_name": a.metric_name,
                "metric_value": a.metric_value,
                "threshold": a.threshold,
                "severity": a.severity,
                "message": a.message,
            }
            for a in report.alerts
        ],
    }


def _dict_to_report(data: dict[str, Any]) -> MonitoringReport:
    ts = datetime.fromisoformat(data["timestamp"])
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)

    freshness_dict = data.get("freshness", {})
    freshness = FreshnessMetric(
        market_data_bar_time=freshness_dict.get("market_data_bar_time"),
        market_data_age_days=freshness_dict.get("market_data_age_days"),
        model_age_days=freshness_dict.get("model_age_days", {}),
        freshness_status=freshness_dict.get("freshness_status", "NORMAL"),
        missing_models=tuple(freshness_dict.get("missing_models", ())),
        missing_news_count=freshness_dict.get("missing_news_count", 0),
        max_allowed_staleness_days=freshness_dict.get("max_allowed_staleness_days", 7),
    )

    calibration = tuple(
        CalibrationMetric(
            model_family=c["model_family"],
            window=c["window"],
            brier_score=c.get("brier_score"),
            log_loss=c.get("log_loss"),
            ece=c.get("ece"),
            sample_count=c["sample_count"],
            status=c["status"],
            alert_reasons=tuple(c.get("alert_reasons", ())),
        )
        for c in data.get("calibration", [])
    )

    prob_dists = tuple(
        ProbabilityDistributionMetric(
            model_family=p["model_family"],
            mean=p.get("mean"),
            median=p.get("median"),
            std=p.get("std"),
            min=p.get("min"),
            max=p.get("max"),
            p5=p.get("p5"),
            p95=p.get("p95"),
            sample_count=p["sample_count"],
            is_collapsed=p.get("is_collapsed", False),
            is_saturated=p.get("is_saturated", False),
            status=p.get("status", "NORMAL"),
            notes=tuple(p.get("notes", ())),
        )
        for p in data.get("probability_distributions", [])
    )

    drift = tuple(
        DriftMetric(
            model_family=d["model_family"],
            metric_type=d["metric_type"],
            statistic=d.get("statistic"),
            p_value=d.get("p_value"),
            threshold=d["threshold"],
            status=d["status"],
            reference_window_desc=d["reference_window_desc"],
            notes=tuple(d.get("notes", ())),
        )
        for d in data.get("distribution_drift", [])
    )

    decision_dist = tuple(
        DecisionDistributionMetric(
            window=d["window"],
            buy_count=d["buy_count"],
            sell_count=d["sell_count"],
            hold_count=d["hold_count"],
            total_count=d["total_count"],
            buy_pct=d["buy_pct"],
            sell_pct=d["sell_pct"],
            hold_pct=d["hold_pct"],
            abnormality_flag=d.get("abnormality_flag", False),
            status=d.get("status", "NORMAL"),
            notes=tuple(d.get("notes", ())),
        )
        for d in data.get("decision_distribution", [])
    )

    pred_perf = tuple(
        PredictivePerformanceMetric(
            window=p["window"],
            sample_count=p["sample_count"],
            directional_accuracy=p.get("directional_accuracy"),
            buy_precision=p.get("buy_precision"),
            sell_precision=p.get("sell_precision"),
            avg_realized_return=p.get("avg_realized_return"),
            avg_predicted_return=p.get("avg_predicted_return"),
            prediction_error_mae=p.get("prediction_error_mae"),
            prediction_error_rmse=p.get("prediction_error_rmse"),
            status=p.get("status", "NORMAL"),
            notes=tuple(p.get("notes", ())),
        )
        for p in data.get("predictive_performance", [])
    )

    disag_dict = data.get("model_disagreement", {})
    disagreement = DisagreementMetric(
        mean_pairwise_disagreement=disag_dict.get("mean_pairwise_disagreement"),
        max_disagreement=disag_dict.get("max_disagreement"),
        consensus_distance=disag_dict.get("consensus_distance"),
        divergence_frequency=disag_dict.get("divergence_frequency"),
        sample_count=disag_dict.get("sample_count", 0),
        status=disag_dict.get("status", "NORMAL"),
    )

    alerts = tuple(
        MonitoringAlert(
            timestamp=datetime.fromisoformat(a["timestamp"]),
            symbol=a["symbol"],
            component=a["component"],
            metric_name=a["metric_name"],
            metric_value=a.get("metric_value"),
            threshold=a.get("threshold"),
            severity=a["severity"],
            message=a["message"],
        )
        for a in data.get("alerts", [])
    )

    return MonitoringReport(
        symbol=data["symbol"],
        timestamp=ts,
        overall_health=data["overall_health"],
        latest_market_bar=data.get("latest_market_bar"),
        current_consensus_probability=data.get("current_consensus_probability"),
        current_verdict=data.get("current_verdict"),
        freshness=freshness,
        calibration=calibration,
        probability_distributions=prob_dists,
        distribution_drift=drift,
        decision_distribution=decision_dist,
        predictive_performance=pred_perf,
        model_disagreement=disagreement,
        alerts=alerts,
    )


def _decompose_report_to_records(report: MonitoringReport) -> list[MonitoringRecord]:
    """Decompose a full report into individual MonitoringRecord instances for querying."""
    records: list[MonitoringRecord] = []
    ts = report.timestamp
    sym = report.symbol

    # Calibration records
    for c in report.calibration:
        if c.brier_score is not None:
            records.append(
                MonitoringRecord(
                    timestamp=ts,
                    symbol=sym,
                    model_family=c.model_family,
                    metric_name="brier_score",
                    metric_value=c.brier_score,
                    reference_value=None,
                    threshold=0.28,
                    severity="ALERT" if c.status == "ALERT" else "NORMAL",
                    sample_count=c.sample_count,
                    evaluation_window=c.window,
                    status=c.status,
                )
            )
        if c.ece is not None:
            records.append(
                MonitoringRecord(
                    timestamp=ts,
                    symbol=sym,
                    model_family=c.model_family,
                    metric_name="ece",
                    metric_value=c.ece,
                    reference_value=None,
                    threshold=0.15,
                    severity="ALERT" if c.status == "ALERT" else "NORMAL",
                    sample_count=c.sample_count,
                    evaluation_window=c.window,
                    status=c.status,
                )
            )

    # Drift records
    for d in report.distribution_drift:
        records.append(
            MonitoringRecord(
                timestamp=ts,
                symbol=sym,
                model_family=d.model_family,
                metric_name=f"drift_{d.metric_type.lower()}",
                metric_value=d.statistic,
                reference_value=d.p_value,
                threshold=d.threshold,
                severity="ALERT" if d.status == "ALERT" else ("WARNING" if d.status == "WARNING" else "NORMAL"),
                sample_count=0,
                evaluation_window="reference_vs_current",
                status=d.status,
                notes=d.reference_window_desc,
            )
        )

    # Decision distribution records
    for dec in report.decision_distribution:
        records.append(
            MonitoringRecord(
                timestamp=ts,
                symbol=sym,
                model_family="ensemble",
                metric_name="decision_hold_pct",
                metric_value=dec.hold_pct,
                reference_value=None,
                threshold=0.95,
                severity="WARNING" if dec.status == "WARNING" else "NORMAL",
                sample_count=dec.total_count,
                evaluation_window=dec.window,
                status=dec.status,
            )
        )

    # Performance records
    for perf in report.predictive_performance:
        if perf.directional_accuracy is not None:
            records.append(
                MonitoringRecord(
                    timestamp=ts,
                    symbol=sym,
                    model_family="ensemble",
                    metric_name="directional_accuracy",
                    metric_value=perf.directional_accuracy,
                    reference_value=0.50,
                    threshold=0.45,
                    severity="WARNING" if perf.status == "WARNING" else "NORMAL",
                    sample_count=perf.sample_count,
                    evaluation_window=perf.window,
                    status=perf.status,
                )
            )

    # Freshness
    records.append(
        MonitoringRecord(
            timestamp=ts,
            symbol=sym,
            model_family="system",
            metric_name="market_data_age_days",
            metric_value=report.freshness.market_data_age_days,
            reference_value=0.0,
            threshold=7.0,
            severity="CRITICAL" if report.freshness.freshness_status == "CRITICAL" else "NORMAL",
            sample_count=1,
            evaluation_window="current",
            status=report.freshness.freshness_status,
        )
    )

    return records
