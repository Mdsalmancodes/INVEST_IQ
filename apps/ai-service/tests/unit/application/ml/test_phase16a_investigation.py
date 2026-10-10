"""
Unit tests for Phase 16A Research Utilities & Invariants.

INVEST IQ PREDICTIVE INTELLIGENCE PLATFORM
STATUS: RESEARCH / AUDIT ONLY
"""

import math
import numpy as np
import pytest

from src.application.ml.phase16a_investigation import (
    compute_ece,
    compute_reliability_curve,
    compute_binary_entropy,
    compute_sharpness_metrics,
    compute_discrimination_metrics,
    compute_calibration_metrics,
    compute_compression_metrics,
    compute_theoretical_platt_bounds,
    fit_and_evaluate_alternative_calibrators,
    compute_forecast_classifier_consistency,
)


class TestSharpnessAndEntropy:
    def test_binary_entropy_neutral(self):
        # At p=0.5, Shannon binary entropy must be exactly 1.0 bit
        p = np.array([0.5, 0.5, 0.5])
        h = compute_binary_entropy(p)
        assert pytest.approx(h, abs=1e-5) == 1.0

    def test_binary_entropy_certainty(self):
        # At p close to 0 or 1, entropy approaches 0 bits
        p = np.array([0.0001, 0.9999])
        h = compute_binary_entropy(p)
        assert h < 0.01

    def test_sharpness_metrics_calculation(self):
        probs = np.array([0.30, 0.45, 0.50, 0.52, 0.70])
        sharp = compute_sharpness_metrics(probs)
        assert sharp["min"] == 0.30
        assert sharp["max"] == 0.70
        assert pytest.approx(sharp["range"], abs=1e-4) == 0.40
        assert sharp["frac_above_60"] == 0.20  # 0.70 only
        assert sharp["frac_below_40"] == 0.20  # 0.30 only
        assert sharp["frac_inside_45_55"] == 0.60  # 0.45, 0.50, 0.52


class TestPlattTheoreticalBounds:
    def test_reliance_rf_bounds_unreachable(self):
        # RELIANCE RF: w=0.3807, b=-0.3650
        bounds = compute_theoretical_platt_bounds(w=0.3807, b=-0.3650)
        assert bounds["min_possible_cal_p"] > 0.40
        assert bounds["max_possible_cal_p"] < 0.51
        assert bounds["is_0_60_reachable"] is False
        assert bounds["is_0_40_reachable"] is False

    def test_bounds_with_high_slope(self):
        # High slope allows reaching 0.60 and 0.40
        bounds = compute_theoretical_platt_bounds(w=2.5, b=-1.25)
        assert bounds["is_0_60_reachable"] is True
        assert bounds["is_0_40_reachable"] is True


class TestCompressionMetrics:
    def test_compression_ratio(self):
        raw_probs = np.array([0.1, 0.3, 0.5, 0.7, 0.9])
        cal_probs = np.array([0.48, 0.49, 0.50, 0.51, 0.52])
        comp = compute_compression_metrics(raw_probs, cal_probs)
        assert comp["raw_std"] > comp["calibrated_std"]
        assert comp["compression_ratio"] < 0.10
        assert comp["cal_frac_inside_band"] == 1.0


class TestCalibrationAndDiscrimination:
    def test_perfect_calibration_ece(self):
        probs = np.array([0.0, 0.0, 1.0, 1.0])
        labels = np.array([0, 0, 1, 1])
        cal = compute_calibration_metrics(probs, labels)
        assert pytest.approx(cal["ece"], abs=1e-4) == 0.0
        assert pytest.approx(cal["brier_score"], abs=1e-4) == 0.0

    def test_discrimination_metrics(self):
        probs = np.array([0.2, 0.3, 0.8, 0.9])
        labels = np.array([0, 0, 1, 1])
        disc = compute_discrimination_metrics(probs, labels)
        assert disc["directional_accuracy"] == 1.0
        assert disc["roc_auc"] == 1.0


class TestAlternativeCalibratorsCausalSeparation:
    def test_causal_evaluation_split(self):
        np.random.seed(42)
        n_train = 180
        n_eval = 58
        train_p = np.random.uniform(0.3, 0.7, n_train)
        train_y = (train_p + np.random.normal(0, 0.2, n_train) > 0.5).astype(int)
        eval_p = np.random.uniform(0.3, 0.7, n_eval)
        eval_y = (eval_p + np.random.normal(0, 0.2, n_eval) > 0.5).astype(int)

        results = fit_and_evaluate_alternative_calibrators(
            train_cal_probs=train_p,
            train_targets=train_y,
            eval_raw_probs=eval_p,
            eval_targets=eval_y,
        )
        assert results["sufficient_data_flag"] is True
        assert "platt" in results
        assert "isotonic" in results
        assert "temperature_scaling" in results
        assert results["platt"]["calibration"]["brier_score"] is not None


class TestForecastClassifierConsistency:
    def test_consistency_agreement(self):
        records = [
            {
                "consensus_p": 0.47,
                "cal_probs": {
                    "lstm": 0.48,
                    "arima": 0.47,
                    "random_forest": 0.46,
                    "xgboost": 0.46,
                },
            }
            for _ in range(10)
        ]
        cons = compute_forecast_classifier_consistency(records)
        assert cons["status"] == "EVALUATED"
        assert cons["sign_agreement_fraction"] == 1.0  # all < 0.50
        assert cons["disagreement_fraction"] == 0.0
