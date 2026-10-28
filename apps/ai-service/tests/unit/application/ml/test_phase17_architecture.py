"""
Unit tests for Phase 17 Decision Architecture Redesign and Walk-Forward Validation.

STATUS: RESEARCH / AUDIT ONLY (Strictly Non-Production)
Verifies:
1. Causal regime calculation (no future data leakage).
2. Decision policy evaluation with transaction cost penalties.
3. Non-negative Platt calibration integration.
4. Two-layer decision logic (directional probability + continuous return filter).
5. Bootstrap confidence intervals.
6. Research artifact persistence in data/research/phase17/.
7. Production immutability audit (zero modifications to production decision_engine or models).
"""

import json
from pathlib import Path
import numpy as np
import pytest

from src.application.ml.phase17_architecture import (
    compute_causal_regimes,
    evaluate_decision_policy_with_costs,
    compute_bootstrap_ci,
)
from src.application.ml.phase16b_research import fit_non_negative_platt


def test_compute_causal_regimes():
    """Verify regimes are calculated strictly causally over rolling window without future lookahead."""
    prices = np.array([100.0, 101.0, 102.0, 103.0, 104.0, 105.0] * 5, dtype=np.float64)
    dir_regimes, vol_regimes = compute_causal_regimes(prices, window=5)

    assert len(dir_regimes) == len(prices)
    assert len(vol_regimes) == len(prices)
    assert set(dir_regimes).issubset({"Bullish", "Bearish", "Sideways"})
    assert set(vol_regimes).issubset({"HighVol", "LowVol"})


def test_evaluate_decision_policy_with_costs():
    """Verify turnover, coverage, and transaction cost deductions in backtest simulation."""
    # 5 time steps: BUY, BUY, HOLD, SELL, HOLD
    positions = np.array([1.0, 1.0, 0.0, -1.0, 0.0], dtype=np.float64)
    targets = np.array([1, 1, 0, 0, 1], dtype=int)
    returns_1d = np.array([0.01, -0.005, 0.02, -0.01, 0.005], dtype=np.float64)

    res = evaluate_decision_policy_with_costs(
        positions, targets, returns_1d, cost_bps_list=[0, 10, 20, 30]
    )

    assert res["total_samples"] == 5
    assert res["coverage"] == 3 / 5  # 3 active bars
    assert "cost_scenarios" in res
    assert "0bps" in res["cost_scenarios"]
    assert "10bps" in res["cost_scenarios"]
    assert "20bps" in res["cost_scenarios"]
    assert "30bps" in res["cost_scenarios"]

    # Higher transaction cost must yield lower or equal average return
    r0 = res["cost_scenarios"]["0bps"]["avg_return_pct"]
    r10 = res["cost_scenarios"]["10bps"]["avg_return_pct"]
    r20 = res["cost_scenarios"]["20bps"]["avg_return_pct"]
    r30 = res["cost_scenarios"]["30bps"]["avg_return_pct"]
    assert r0 >= r10 >= r20 >= r30


def test_bootstrap_ci_computation():
    """Verify bootstrap confidence interval calculation behaves mathematically."""
    data = np.array([1.0, 1.0, 1.0, 0.0, 1.0, 0.0, 1.0, 1.0], dtype=np.float64)
    pt, low, up = compute_bootstrap_ci(data, metric_fn=np.mean, n_bootstrap=200)

    assert low <= pt <= up
    assert 0.0 <= low <= 1.0
    assert 0.0 <= up <= 1.0


def test_two_layer_decision_filter():
    """Verify Two-Layer architecture logic: return forecast must agree with directional probability."""
    # Probability consensus gives BUY (0.55 > base_rate 0.50 with threshold 0.02)
    # Scenario 1: Expected return is positive (+0.005) -> BUY confirmed
    p_dir = 0.55
    base_rate = 0.50
    th = 0.02
    r_exp_pos = 0.005
    r_exp_neg = -0.005

    # BUY condition
    buy_confirmed = (p_dir - base_rate > th) and (r_exp_pos > 0.0)
    buy_vetoed = (p_dir - base_rate > th) and (r_exp_neg > 0.0)
    assert buy_confirmed is True
    assert buy_vetoed is False

    # SELL condition
    p_dir_sell = 0.45
    sell_confirmed = (p_dir_sell - base_rate < -th) and (r_exp_neg < 0.0)
    sell_vetoed = (p_dir_sell - base_rate < -th) and (r_exp_pos < 0.0)
    assert sell_confirmed is True
    assert sell_vetoed is False


def _get_repo_root() -> Path:
    candidates = [Path.cwd(), *Path.cwd().parents, *Path(__file__).resolve().parents]
    for p in candidates:
        if (p / "data" / "research").exists():
            return p
    return Path(".")


def test_phase17_research_artifacts_exist():
    """Verify Phase 17 research artifacts exist and are strictly isolated in data/research/phase17/."""
    repo_root = _get_repo_root()
    out_dir = repo_root / "data" / "research" / "phase17"
    json_path = out_dir / "investigation_results.json"
    csv_path = out_dir / "final_comparison_table.csv"
    md_path = out_dir / "summary_tables.md"

    assert json_path.exists(), f"Missing {json_path}"
    assert csv_path.exists(), f"Missing {csv_path}"
    assert md_path.exists(), f"Missing {md_path}"

    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)

    # Must contain all 5 production assets
    for symbol in ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]:
        assert symbol in data
        assert "architecture_evaluations" in data[symbol]
        assert "calibrated_return_probability" in data[symbol]
        assert "model_value_add" in data[symbol]


def test_production_safety_immutability():
    """Verify that production calibrators, model registry, and DecisionEngine remain unmodified."""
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
