"""
Script to execute Phase 15 Live Drift, Calibration & Model Health Monitoring
across all five real production assets:
- RELIANCE.NS
- TCS.NS
- INFY.NS
- HDFCBANK.NS
- ICICIBANK.NS

Evaluates prediction-time metrics, outcome-dependent metrics (strictly causal),
freshness, probability collapse/compression, and alert statuses.
"""

import asyncio
import json
import sys
from pathlib import Path

# Add apps/ai-service to path
ai_service_path = Path("apps/ai-service").resolve()
if str(ai_service_path) not in sys.path:
    sys.path.insert(0, str(ai_service_path))

from src.config import Settings
from src.infrastructure.persistence.model_registry_repository import FileSystemModelRegistryRepository
from src.infrastructure.persistence.prediction_run_repository import FileSystemPredictionRunRepository
from src.infrastructure.persistence.monitoring_repository import FileSystemMonitoringRepository, _report_to_dict
from src.application.ml.model_monitoring_service import ModelMonitoringService

ASSETS = [
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS",
]


async def run_live_monitoring():
    print("=" * 80)
    print("INVEST IQ — PHASE 15 LIVE DRIFT, CALIBRATION & HEALTH MONITORING")
    print("=" * 80)

    settings = Settings(
        redis_cache_url="redis://localhost:6379/0",
        redis_broker_url="redis://localhost:6379/1",
        ml_model_registry_storage_path="./data/model_registry",
        ml_prediction_run_storage_path="./data/prediction_runs",
        ml_monitoring_storage_path="./data/monitoring",
        ml_max_model_staleness_days=7,
    )


    monitoring_repo = FileSystemMonitoringRepository(settings.monitoring_storage_path)
    registry_repo = FileSystemModelRegistryRepository(settings.ml_model_registry_storage_path)
    prediction_repo = FileSystemPredictionRunRepository(settings.ml_prediction_run_storage_path)

    service = ModelMonitoringService(
        monitoring_repository=monitoring_repo,
        model_registry_repository=registry_repo,
        prediction_run_repository=prediction_repo,
        settings=settings,
        reference_data_path="./data/phase14_remediation_summary.json",
    )

    results = {}

    for sym in ASSETS:
        print(f"\nEvaluating Symbol: {sym} ...")
        try:
            report = await service.evaluate_symbol(sym)
            report_dict = _report_to_dict(report)
            results[sym] = report_dict

            print(f"  Overall Health: {report.overall_health}")
            print(f"  Latest Market Bar: {report.latest_market_bar}")
            print(f"  Market Data Age: {report.freshness.market_data_age_days} days (Status: {report.freshness.freshness_status})")
            print(f"  Current Consensus P: {report.current_consensus_probability}")
            print(f"  Current Verdict: {report.current_verdict}")
            print(f"  Active Model Ages: {report.freshness.model_age_days}")
            print(f"  Alerts Count: {len(report.alerts)}")
            for a in report.alerts:
                print(f"    - [{a.severity}] {a.component}: {a.message}")

            # Probability distributions & compression check
            print("  Probability Distributions:")
            for p in report.probability_distributions:
                collapse_str = " [COLLAPSED]" if p.is_collapsed else ""
                sat_str = " [SATURATED]" if p.is_saturated else ""
                mean_str = f"{p.mean:.4f}" if p.mean is not None else "N/A"
                std_str = f"{p.std:.5f}" if p.std is not None else "N/A"
                print(f"    * {p.model_family}: N={p.sample_count}, Mean={mean_str}, Std={std_str}, Status={p.status}{collapse_str}{sat_str}")

            # Calibration status
            print("  Calibration Metrics (Rolling Windows):")
            for c in report.calibration:
                if c.status == "INSUFFICIENT_DATA":
                    print(f"    * {c.model_family} W={c.window}: INSUFFICIENT_DATA (N={c.sample_count})")
                else:
                    print(f"    * {c.model_family} W={c.window}: ECE={c.ece:.4f}, Brier={c.brier_score:.4f}, LogLoss={c.log_loss:.4f} (N={c.sample_count}, Status={c.status})")

            # Drift metrics
            print("  Distribution Drift:")
            for d in report.distribution_drift:
                if d.status == "INSUFFICIENT_DATA":
                    print(f"    * {d.model_family} {d.metric_type}: INSUFFICIENT_DATA")
                else:
                    pval_str = f", p-val={d.p_value:.4f}" if d.p_value is not None else ""
                    print(f"    * {d.model_family} {d.metric_type}: Stat={d.statistic:.4f}{pval_str} (Status={d.status})")

            # Decision distribution
            print("  Decision Distribution:")
            for dec in report.decision_distribution:
                if dec.status == "INSUFFICIENT_DATA":
                    print(f"    * W={dec.window}: INSUFFICIENT_DATA (N={dec.total_count})")
                else:
                    print(f"    * W={dec.window}: HOLD={dec.hold_pct:.1%}, BUY={dec.buy_pct:.1%}, SELL={dec.sell_pct:.1%} (N={dec.total_count}, Status={dec.status})")

            # Predictive performance
            print("  Predictive Performance (Outcome-Dependent):")
            for perf in report.predictive_performance:
                if perf.status == "INSUFFICIENT_DATA":
                    print(f"    * W={perf.window}: INSUFFICIENT_DATA (N={perf.sample_count})")
                else:
                    print(f"    * W={perf.window}: DirAcc={perf.directional_accuracy:.1%}, RealizedRet={perf.avg_realized_return:.4%}, MAE={perf.prediction_error_mae:.2f} (Status={perf.status})")

        except Exception as e:
            print(f"  ERROR evaluating {sym}: {e}")
            import traceback
            traceback.print_exc()
            results[sym] = {"error": str(e)}

    # Save full summary
    out_path = Path("./data/phase15_monitoring_results.json")
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nAll monitoring reports persisted to {out_path} and ./data/monitoring/")


if __name__ == "__main__":
    asyncio.run(run_live_monitoring())
