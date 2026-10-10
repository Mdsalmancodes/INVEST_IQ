"""
Unit tests for Phase 16B Calibration Constraint & Decision-Band Research Utilities.

INVEST IQ PREDICTIVE INTELLIGENCE PLATFORM
STATUS: RESEARCH / AUDIT ONLY (Strictly Non-Production)
"""

import math
import numpy as np
import pytest

from src.application.ml.phase16b_research import (
    fit_non_negative_platt,
    evaluate_threshold_band,
    compute_empirical_distribution_summary,
)
from src.application.ml.decision_engine import _CONSENSUS_WEIGHTS


class TestNonNegativePlattConstraint:
    def test_clamps_negative_slope_to_zero(self):
        # Synthetic data with inverse relationship: higher p_raw -> lower y
        np.random.seed(42)
        n = 200
        p_raw = np.linspace(0.2, 0.8, n)
        # Negative correlation with target
        y = (p_raw < 0.5).astype(int)

        w_nn, b_nn = fit_non_negative_platt(p_raw, y)
        assert w_nn == 0.0  # Clamped to zero boundary
        # b_nn should match logit of mean(y)
        expected_b = math.log(np.mean(y) / (1.0 - np.mean(y)))
        assert pytest.approx(b_nn, abs=1e-2) == expected_b

    def test_preserves_positive_slope(self):
        # Synthetic data with positive relationship: higher p_raw -> higher y
        np.random.seed(42)
        n = 200
        p_raw = np.linspace(0.2, 0.8, n)
        y = (p_raw > 0.5).astype(int)

        w_nn, b_nn = fit_non_negative_platt(p_raw, y)
        assert w_nn > 0.0

    def test_monotonicity_guarantee(self):
        # Monotonicity test: for any p1 < p2, calibrated P(p1) <= P(p2)
        w, b = 0.5, -0.2
        p1, p2 = 0.3, 0.7
        cal_p1 = 1.0 / (1.0 + math.exp(-(w * p1 + b)))
        cal_p2 = 1.0 / (1.0 + math.exp(-(w * p2 + b)))
        assert cal_p1 <= cal_p2

        # When w = 0, cal_p1 == cal_p2 (flat constant, never inverted)
        w_flat = 0.0
        cal_p1_flat = 1.0 / (1.0 + math.exp(-(w_flat * p1 + b)))
        cal_p2_flat = 1.0 / (1.0 + math.exp(-(w_flat * p2 + b)))
        assert cal_p1_flat == cal_p2_flat


class TestThresholdBandEvaluation:
    def test_threshold_metrics(self):
        probs = np.array([0.55, 0.45, 0.51, 0.49, 0.50])
        targets = np.array([1, 0, 1, 0, 1])
        returns = np.array([0.02, -0.01, 0.005, -0.005, 0.001])

        # Band +/- 0.02 around 0.50:
        # deltas: [+0.05, -0.05, +0.01, -0.01, 0.00]
        # > +0.02 -> BUY (idx 0)
        # < -0.02 -> SELL (idx 1)
        # else -> HOLD (idx 2, 3, 4)
        res = evaluate_threshold_band(
            probabilities=probs,
            targets=targets,
            realized_returns_1d=returns,
            threshold=0.02,
            center_point=0.50,
            cost_per_trade_bps=0.0,
        )
        assert res["total_samples"] == 5
        assert res["buy_count"] == 1
        assert res["sell_count"] == 1
        assert res["hold_count"] == 3
        assert res["coverage"] == 0.40
        assert res["active_accuracy"] == 1.0  # both BUY and SELL were correct!
        assert res["buy_precision"] == 1.0
        assert res["sell_precision"] == 1.0


class TestBaseRateCentering:
    def test_base_rate_centering_delta_zero_when_flat(self):
        base_rate = 0.45
        flat_prob = np.array([0.45, 0.45, 0.45])
        targets = np.array([0, 1, 0])
        returns = np.array([-0.01, 0.01, -0.02])

        # Centered at base_rate: delta = 0.45 - 0.45 = 0.00 -> HOLD always
        res = evaluate_threshold_band(
            probabilities=flat_prob,
            targets=targets,
            realized_returns_1d=returns,
            threshold=0.01,
            center_point=base_rate,
        )
        assert res["coverage"] == 0.0
        assert res["hold_count"] == 3


class TestEmpiricalDistributionSummary:
    def test_empirical_quantiles_without_gaussian_assumptions(self):
        arr = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
        summary = compute_empirical_distribution_summary(arr)
        assert summary["status"] == "VALID"
        assert summary["sample_count"] == 10
        assert pytest.approx(summary["mean"], abs=1e-4) == 0.55
        assert pytest.approx(summary["median"], abs=1e-4) == 0.55
        assert summary["min"] == 0.1
        assert summary["max"] == 1.0
        assert summary["p5"] < summary["p95"]

    def test_insufficient_data_empty_array(self):
        arr = np.array([])
        summary = compute_empirical_distribution_summary(arr)
        assert summary["status"] == "INSUFFICIENT_DATA"


class TestProductionInvariantsPreserved:
    def test_consensus_weights_unchanged(self):
        # Invariant check: production weights must remain exactly [0.20, 0.15, 0.30, 0.35]
        assert _CONSENSUS_WEIGHTS["lstm"] == 0.20
        assert _CONSENSUS_WEIGHTS["arima"] == 0.15
        assert _CONSENSUS_WEIGHTS["random_forest"] == 0.30
        assert _CONSENSUS_WEIGHTS["xgboost"] == 0.35
