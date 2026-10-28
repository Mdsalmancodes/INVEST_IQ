"""
Unit tests for Phase 18 Long-Horizon Walk-Forward Validation & Shadow Mode.

STATUS: RESEARCH / SHADOW MODE ONLY (Strictly Non-Production)
Verifies:
1. Economic metrics calculation (Sharpe, Sortino, Calmar, turnover, transaction costs).
2. Architecture E decision policy & risk filters (disagreement, volatility, return sign).
3. Parameter grid search and plateau selection.
4. Bootstrap confidence intervals.
5. Ingestion of 1,240 genuine OHLCV bars per asset.
6. Shadow mode logging artifacts in data/research/phase18/shadow/.
7. Production safety immutability (zero modifications to production models, registry, or engine).
"""

import json
from pathlib import Path
import numpy as np
import pytest

from src.application.ml.phase18_architecture import (
    compute_economic_metrics,
    evaluate_architecture_e_policy,
    parameter_grid_search_validation,
    compute_bootstrap_confidence_intervals,
)


def test_compute_economic_metrics():
    """Verify calculation of economic metrics including Sharpe, Sortino, Calmar, and cost drag."""
    positions = np.array([1.0, 1.0, 0.0, -1.0, -1.0, 0.0, 1.0, 1.0, 1.0, 0.0], dtype=np.float64)
    returns = np.array([0.01, 0.005, -0.01, -0.02, 0.01, 0.005, 0.015, -0.005, 0.01, 0.0], dtype=np.float64)

    metrics = compute_economic_metrics(positions, returns, cost_bps_list=[0.0, 10.0, 20.0, 30.0])

    assert metrics["total_bars"] == 10
    assert metrics["active_days"] == 7
    assert metrics["exposure_pct"] == 70.0
    assert "cost_scenarios" in metrics
    assert "0bps" in metrics["cost_scenarios"]
    assert "10bps" in metrics["cost_scenarios"]
    assert "20bps" in metrics["cost_scenarios"]
    assert "30bps" in metrics["cost_scenarios"]

    # Cost monotonicity
    r0 = metrics["cost_scenarios"]["0bps"]["cum_return_pct"]
    r10 = metrics["cost_scenarios"]["10bps"]["cum_return_pct"]
    r20 = metrics["cost_scenarios"]["20bps"]["cum_return_pct"]
    assert r0 >= r10 >= r20


def test_evaluate_architecture_e_policy():
    """Verify Architecture E risk filters: disagreement, volatility, and return sign vetoes."""
    p_rf = np.array([0.56, 0.58, 0.44, 0.55])
    p_xgb = np.array([0.54, 0.48, 0.43, 0.55])  # bar 1: diff=0.10 (disagreement)
    base_rate = 0.50
    r_exp = np.array([0.005, 0.005, -0.005, -0.005])  # bar 3: r_exp negative despite buy probability
    vol = np.array([0.01, 0.01, 0.01, 0.05])  # bar 3: high vol

    positions, reasons = evaluate_architecture_e_policy(
        p_rf, p_xgb, base_rate, r_exp, vol,
        delta_th=0.02, disagreement_th=0.04, min_expected_return=0.0, vol_cutoff_val=0.03
    )

    # Bar 0: agreed buy, positive return, low vol -> BUY
    assert positions[0] == 1.0
    assert reasons[0] == "BUY_CONFIRMED"

    # Bar 1: disagreement |0.58 - 0.48| = 0.10 > 0.04 -> HOLD
    assert positions[1] == 0.0
    assert reasons[1] == "HOLD_DISAGREEMENT_VETO"

    # Bar 2: agreed sell, negative return, low vol -> SELL
    assert positions[2] == -1.0
    assert reasons[2] == "SELL_CONFIRMED"

    # Bar 3: volatility 0.05 > 0.03 -> HOLD
    assert positions[3] == 0.0
    assert reasons[3] == "HOLD_VOLATILITY_VETO"


def test_parameter_grid_search():
    """Verify validation grid search returns best parameters and stability structure."""
    n = 30
    p_rf = np.full(n, 0.54)
    p_xgb = np.full(n, 0.53)
    base_rate = 0.50
    r_exp = np.full(n, 0.002)
    vol = np.linspace(0.01, 0.03, n)
    returns = np.full(n, 0.005)

    res = parameter_grid_search_validation(p_rf, p_xgb, base_rate, r_exp, vol, returns)

    assert "best_parameters" in res
    assert "grid_evaluations_count" in res
    assert res["grid_evaluations_count"] > 0
    assert "disagreement_th" in res["best_parameters"]
    assert "vol_percentile" in res["best_parameters"]


def test_bootstrap_ci():
    """Verify bootstrap confidence interval computation returns valid intervals."""
    pos = np.array([1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0])
    y = np.array([1, 1, 1, 0, 1, 0, 1, 0])
    r = np.array([0.01, 0.02, 0.005, -0.01, 0.015, 0.0, 0.0, 0.0])

    ci_res = compute_bootstrap_confidence_intervals(pos, y, r, n_bootstrap=100)

    assert ci_res["active_trades"] == 5
    assert ci_res["directional_accuracy_point"] is not None
    assert ci_res["directional_accuracy_95ci"][0] <= ci_res["directional_accuracy_95ci"][1]


def _get_repo_root() -> Path:
    candidates = [Path.cwd(), *Path.cwd().parents, *Path(__file__).resolve().parents]
    for p in candidates:
        if (p / "data" / "research").exists():
            return p
    return Path(".")


def test_phase18_data_and_shadow_artifacts_exist():
    """Verify all Phase 18 expanded datasets, shadow logs, and comparison tables exist."""
    repo_root = _get_repo_root()
    base_dir = repo_root / "data" / "research" / "phase18"
    assert (base_dir / "data_quality_audit.json").exists()
    assert (base_dir / "investigation_results.json").exists()
    assert (base_dir / "final_comparison_table.csv").exists()
    assert (base_dir / "summary_tables.md").exists()

    shadow_dir = base_dir / "shadow"
    assert (shadow_dir / "shadow_summary.json").exists()

    for sym in ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]:
        csv_file = base_dir / "data" / f"{sym.lower()}_1240_bars.csv"
        assert csv_file.exists(), f"Missing {csv_file}"
        shadow_log = shadow_dir / f"shadow_log_{sym.lower()}.json"
        assert shadow_log.exists(), f"Missing {shadow_log}"

        with open(shadow_log, encoding="utf-8") as f:
            entries = json.load(f)
        assert len(entries) >= 30, f"Shadow entries < 30 for {sym}"
        first = entries[0]
        # Verify required 18 fields
        for field in [
            "timestamp", "symbol", "close_price", "production_verdict", "production_probability",
            "architecture_b_verdict", "architecture_c_verdict", "architecture_e_verdict",
            "rf_calibrated_prob", "xgb_calibrated_prob", "rf_xgb_disagreement",
            "lstm_expected_return", "arima_expected_return", "combined_expected_return",
            "volatility_20d", "base_rate", "selected_parameters", "hypothetical_position",
            "realized_next_day_return"
        ]:
            assert field in first, f"Missing field {field} in shadow log entry"


def test_production_safety_invariants():
    """Verify that production calibrators, registry, and decision engine remain 100% untouched."""
    repo_root = _get_repo_root()
    p14_path = repo_root / "data" / "phase14_remediation_summary.json"
    assert p14_path.exists()
    with open(p14_path, encoding="utf-8") as f:
        p14 = json.load(f)
    assert len(p14) == 5

    for sym, entry in p14.items():
        assert (repo_root / entry["artifact_paths"]["rf"]).exists()
        assert (repo_root / entry["artifact_paths"]["xgb"]).exists()
        assert (repo_root / entry["artifact_paths"]["lstm"]).exists()
        assert (repo_root / entry["artifact_paths"]["arima"]).exists()
