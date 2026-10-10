"""
Phase 16A — Calibration Sharpness, Discrimination & Drift Research Utilities.

INVEST IQ PREDICTIVE INTELLIGENCE PLATFORM
STATUS: RESEARCH / AUDIT ONLY (Strictly Read-Only with Respect to Production)
"""

import math
from typing import Any
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import (
    brier_score_loss,
    log_loss,
    accuracy_score,
    roc_auc_score,
    precision_recall_curve,
    auc,
    balanced_accuracy_score,
)

from src.infrastructure.ml.features.engineer import FeatureEngineer


def compute_ece(probs: np.ndarray, labels: np.ndarray, n_bins: int = 10) -> float:
    """Expected Calibration Error with uniform binning."""
    probs = np.asarray(probs, dtype=np.float64)
    labels = np.asarray(labels, dtype=np.float64)
    bin_boundaries = np.linspace(0, 1, n_bins + 1)
    ece = 0.0
    total_samples = len(probs)
    if total_samples == 0:
        return 0.0
    for i in range(n_bins):
        bin_lower = bin_boundaries[i]
        bin_upper = bin_boundaries[i + 1]
        in_bin = (
            (probs >= bin_lower) & (probs < bin_upper)
            if i < n_bins - 1
            else (probs >= bin_lower) & (probs <= bin_upper)
        )
        n_in_bin = np.sum(in_bin)
        if n_in_bin > 0:
            bin_acc = np.mean(labels[in_bin])
            bin_conf = np.mean(probs[in_bin])
            ece += (n_in_bin / total_samples) * abs(bin_acc - bin_conf)
    return float(ece)


def compute_reliability_curve(
    probs: np.ndarray, labels: np.ndarray, n_bins: int = 5
) -> list[dict[str, Any]]:
    """Compute calibration curve bins with count, mean prediction, and empirical accuracy."""
    probs = np.asarray(probs, dtype=np.float64)
    labels = np.asarray(labels, dtype=np.float64)
    bin_boundaries = np.linspace(0, 1, n_bins + 1)
    bins = []
    total_samples = len(probs)
    for i in range(n_bins):
        b_low = float(bin_boundaries[i])
        b_high = float(bin_boundaries[i + 1])
        in_bin = (
            (probs >= b_low) & (probs < b_high)
            if i < n_bins - 1
            else (probs >= b_low) & (probs <= b_high)
        )
        count = int(np.sum(in_bin))
        if count > 0:
            mean_pred = float(np.mean(probs[in_bin]))
            emp_acc = float(np.mean(labels[in_bin]))
        else:
            mean_pred = None
            emp_acc = None
        bins.append(
            {
                "bin_idx": i + 1,
                "range": [round(b_low, 2), round(b_high, 2)],
                "count": count,
                "fraction": round(count / total_samples, 4) if total_samples > 0 else 0.0,
                "mean_pred": round(mean_pred, 4) if mean_pred is not None else None,
                "emp_acc": round(emp_acc, 4) if emp_acc is not None else None,
            }
        )
    return bins


def compute_binary_entropy(probs: np.ndarray) -> float:
    """Average Shannon binary entropy in bits: -p log2(p) - (1-p) log2(1-p)."""
    p = np.clip(np.asarray(probs, dtype=np.float64), 1e-12, 1.0 - 1e-12)
    h = -p * np.log2(p) - (1.0 - p) * np.log2(1.0 - p)
    return float(np.mean(h))


def compute_sharpness_metrics(probs: np.ndarray) -> dict[str, float]:
    """Calculate probability sharpness and distribution concentration."""
    p = np.asarray(probs, dtype=np.float64)
    n = len(p)
    if n == 0:
        return {
            "std": 0.0,
            "min": 0.0,
            "max": 0.0,
            "range": 0.0,
            "entropy": 0.0,
            "frac_above_60": 0.0,
            "frac_below_40": 0.0,
            "frac_inside_45_55": 0.0,
        }
    p_std = float(np.std(p))
    p_min = float(np.min(p))
    p_max = float(np.max(p))
    return {
        "std": round(p_std, 6),
        "min": round(p_min, 6),
        "max": round(p_max, 6),
        "range": round(p_max - p_min, 6),
        "entropy": round(compute_binary_entropy(p), 6),
        "frac_above_60": round(float(np.mean(p > 0.60)), 4),
        "frac_below_40": round(float(np.mean(p < 0.40)), 4),
        "frac_inside_45_55": round(float(np.mean((p >= 0.45) & (p <= 0.55))), 4),
    }


def compute_discrimination_metrics(probs: np.ndarray, labels: np.ndarray) -> dict[str, Any]:
    """Compute ROC-AUC, PR-AUC, Directional Accuracy, and Balanced Accuracy."""
    p = np.asarray(probs, dtype=np.float64)
    y = np.asarray(labels, dtype=int)
    n_classes = len(np.unique(y))
    preds_binary = (p >= 0.5).astype(int)

    acc = float(accuracy_score(y, preds_binary))
    bal_acc = float(balanced_accuracy_score(y, preds_binary)) if n_classes > 1 else None

    if n_classes > 1:
        try:
            auc_roc = float(roc_auc_score(y, p))
        except Exception:
            auc_roc = None
        try:
            precision, recall, _ = precision_recall_curve(y, p)
            auc_pr = float(auc(recall, precision))
        except Exception:
            auc_pr = None
    else:
        auc_roc = None
        auc_pr = None

    return {
        "roc_auc": round(auc_roc, 4) if auc_roc is not None else None,
        "pr_auc": round(auc_pr, 4) if auc_pr is not None else None,
        "directional_accuracy": round(acc, 4),
        "balanced_accuracy": round(bal_acc, 4) if bal_acc is not None else None,
    }


def compute_calibration_metrics(probs: np.ndarray, labels: np.ndarray) -> dict[str, Any]:
    """Compute Brier Score, LogLoss, ECE, and reliability curve."""
    p = np.asarray(probs, dtype=np.float64)
    y = np.asarray(labels, dtype=int)
    p_clipped = np.clip(p, 1e-7, 1.0 - 1e-7)

    brier = float(brier_score_loss(y, p))
    ll = float(log_loss(y, p_clipped))
    ece = float(compute_ece(p, y, n_bins=10))
    rel_curve = compute_reliability_curve(p, y, n_bins=5)

    return {
        "brier_score": round(brier, 6),
        "log_loss": round(ll, 6),
        "ece": round(ece, 6),
        "reliability_bins": rel_curve,
    }


def compute_compression_metrics(raw_probs: np.ndarray, cal_probs: np.ndarray) -> dict[str, float]:
    """Compute standard deviation compression ratio and range shrinkage."""
    r_raw = compute_sharpness_metrics(raw_probs)
    r_cal = compute_sharpness_metrics(cal_probs)
    ratio = (r_cal["std"] / r_raw["std"]) if r_raw["std"] > 1e-12 else 0.0
    return {
        "raw_std": r_raw["std"],
        "calibrated_std": r_cal["std"],
        "compression_ratio": round(ratio, 6),
        "raw_range": r_raw["range"],
        "calibrated_range": r_cal["range"],
        "raw_frac_above_60": r_raw["frac_above_60"],
        "cal_frac_above_60": r_cal["frac_above_60"],
        "raw_frac_below_40": r_raw["frac_below_40"],
        "cal_frac_below_40": r_cal["frac_below_40"],
        "raw_frac_inside_band": r_raw["frac_inside_45_55"],
        "cal_frac_inside_band": r_cal["frac_inside_45_55"],
    }


def compute_theoretical_platt_bounds(w: float, b: float) -> dict[str, float]:
    """Calculate theoretical min, max, and span of Platt calibrator given logistic weights."""
    # Since p_raw in [0, 1]:
    # logit(p_raw) = w * p_raw + b
    # Monotonic in w: if w > 0, min at p=0, max at p=1. If w < 0, max at p=0, min at p=1.
    val_at_0 = 1.0 / (1.0 + math.exp(-b))
    val_at_1 = 1.0 / (1.0 + math.exp(-(w + b)))
    p_min = min(val_at_0, val_at_1)
    p_max = max(val_at_0, val_at_1)
    span = p_max - p_min

    # Solve for raw p required to achieve 0.60: w * p + b = ln(0.6/0.4) = 0.405465
    target_60_logit = math.log(0.6 / 0.4)
    if abs(w) > 1e-9:
        p_raw_for_60 = (target_60_logit - b) / w
    else:
        p_raw_for_60 = float("inf")

    # Solve for raw p required to achieve 0.40: w * p + b = ln(0.4/0.6) = -0.405465
    target_40_logit = math.log(0.4 / 0.6)
    if abs(w) > 1e-9:
        p_raw_for_40 = (target_40_logit - b) / w
    else:
        p_raw_for_40 = float("-inf")

    can_reach_60 = 0.0 <= p_raw_for_60 <= 1.0
    can_reach_40 = 0.0 <= p_raw_for_40 <= 1.0

    return {
        "w": round(w, 6),
        "b": round(b, 6),
        "min_possible_cal_p": round(p_min, 6),
        "max_possible_cal_p": round(p_max, 6),
        "theoretical_span": round(span, 6),
        "raw_p_required_for_0_60": round(p_raw_for_60, 4) if abs(p_raw_for_60) < 1e6 else None,
        "is_0_60_reachable": can_reach_60,
        "raw_p_required_for_0_40": round(p_raw_for_40, 4) if abs(p_raw_for_40) < 1e6 else None,
        "is_0_40_reachable": can_reach_40,
    }


def fit_and_evaluate_alternative_calibrators(
    train_cal_probs: np.ndarray,
    train_targets: np.ndarray,
    eval_raw_probs: np.ndarray,
    eval_targets: np.ndarray,
) -> dict[str, Any]:
    """
    Research-only evaluation of candidate calibration methods strictly respecting causal separation.

    Train/Calibrator split: train_cal_probs, train_targets (Folds 1-3, temporal prior)
    Evaluation split: eval_raw_probs, eval_targets (Fold 4, temporal posterior)
    """
    p_train = np.asarray(train_cal_probs, dtype=np.float64)
    y_train = np.asarray(train_targets, dtype=int)
    p_eval = np.asarray(eval_raw_probs, dtype=np.float64)
    y_eval = np.asarray(eval_targets, dtype=int)

    n_train = len(p_train)
    n_eval = len(p_eval)

    # Check data sufficiency for a rigorous 3-way split (train calibrator, select hyperparams, final test)
    # If fewer than 250 samples in calibration pool, warn or flag
    sufficient_data_flag = n_train >= 150 and n_eval >= 50

    results: dict[str, Any] = {
        "sample_sizes": {"train_calibration_n": n_train, "evaluation_holdout_n": n_eval},
        "sufficient_data_flag": sufficient_data_flag,
        "data_sufficiency_status": "SUFFICIENT_FOR_HOLDOUT" if sufficient_data_flag else "INSUFFICIENT_DATA_FOR_UNBIASED_COMPARISON",
    }

    # 1. Platt Calibrator (Current Benchmark)
    platt = LogisticRegression(C=1.0, solver="lbfgs")
    platt.fit(p_train.reshape(-1, 1), y_train)
    p_eval_platt = platt.predict_proba(p_eval.reshape(-1, 1))[:, 1]
    results["platt"] = {
        "w": float(platt.coef_[0][0]),
        "b": float(platt.intercept_[0]),
        "calibration": compute_calibration_metrics(p_eval_platt, y_eval),
        "discrimination": compute_discrimination_metrics(p_eval_platt, y_eval),
        "sharpness": compute_sharpness_metrics(p_eval_platt),
    }

    # 2. Isotonic Regression (Non-parametric alternative)
    try:
        iso = IsotonicRegression(out_of_bounds="clip", y_min=0.01, y_max=0.99)
        iso.fit(p_train, y_train)
        p_eval_iso = iso.predict(p_eval)
        results["isotonic"] = {
            "calibration": compute_calibration_metrics(p_eval_iso, y_eval),
            "discrimination": compute_discrimination_metrics(p_eval_iso, y_eval),
            "sharpness": compute_sharpness_metrics(p_eval_iso),
            "notes": "Non-parametric piecewise constant step function; risk of zero gradients and step artifacts on small N",
        }
    except Exception as e:
        results["isotonic"] = {"error": str(e)}

    # 3. Temperature / Logit Scaling (Single-parameter alternative)
    try:
        # logit(p) / T: find scalar T > 0 that minimizes NLL on training set
        eps = 1e-6
        p_train_clipped = np.clip(p_train, eps, 1.0 - eps)
        logits_train = np.log(p_train_clipped / (1.0 - p_train_clipped))

        p_eval_clipped = np.clip(p_eval, eps, 1.0 - eps)
        logits_eval = np.log(p_eval_clipped / (1.0 - p_eval_clipped))

        # Solve for scalar beta = 1/T without intercept
        temp_lr = LogisticRegression(fit_intercept=False, C=1.0, solver="lbfgs")
        temp_lr.fit(logits_train.reshape(-1, 1), y_train)
        beta = float(temp_lr.coef_[0][0])
        temp_t = (1.0 / beta) if abs(beta) > 1e-6 else 1.0

        scaled_logits_eval = logits_eval * beta
        p_eval_temp = 1.0 / (1.0 + np.exp(-scaled_logits_eval))

        results["temperature_scaling"] = {
            "temperature_T": round(temp_t, 4),
            "scale_beta": round(beta, 4),
            "calibration": compute_calibration_metrics(p_eval_temp, y_eval),
            "discrimination": compute_discrimination_metrics(p_eval_temp, y_eval),
            "sharpness": compute_sharpness_metrics(p_eval_temp),
            "notes": "Preserves rank ordering exactly (monotonic transform of raw logits); T > 1 softens, T < 1 sharpens",
        }
    except Exception as e:
        results["temperature_scaling"] = {"error": str(e)}

    return results


def compute_forecast_classifier_consistency(
    prediction_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Measure consistency between return-based directional models (LSTM/ARIMA)
    and tree-based classification models (RF/XGB).
    """
    lstm_probs = []
    arima_probs = []
    rf_probs = []
    xgb_probs = []
    consensus_probs = []

    for r in prediction_records:
        cal = r.get("cal_probs", {})
        if (
            "lstm" in cal
            and "arima" in cal
            and "random_forest" in cal
            and "xgboost" in cal
            and r.get("consensus_p") is not None
        ):
            lstm_probs.append(cal["lstm"])
            arima_probs.append(cal["arima"])
            rf_probs.append(cal["random_forest"])
            xgb_probs.append(cal["xgboost"])
            consensus_probs.append(r["consensus_p"])

    n_samples = len(consensus_probs)
    if n_samples < 5:
        return {
            "status": "INSUFFICIENT_DATA",
            "sample_count": n_samples,
            "notes": "Insufficient concurrent prediction runs to compute statistical consistency.",
        }

    lstm_arr = np.asarray(lstm_probs)
    arima_arr = np.asarray(arima_probs)
    rf_arr = np.asarray(rf_probs)
    xgb_arr = np.asarray(xgb_probs)
    cons_arr = np.asarray(consensus_probs)

    # Average return model prob vs average tree model prob
    return_models_p = 0.20 / 0.35 * lstm_arr + 0.15 / 0.35 * arima_arr
    tree_models_p = 0.30 / 0.65 * rf_arr + 0.35 / 0.65 * xgb_arr

    # Correlation
    def _corr(a, b):
        if np.std(a) < 1e-7 or np.std(b) < 1e-7:
            return 0.0
        return float(np.corrcoef(a, b)[0, 1])

    # Sign agreement (relative to 0.50 neutral point)
    sign_return = return_models_p >= 0.50
    sign_tree = tree_models_p >= 0.50
    sign_agreement = float(np.mean(sign_return == sign_tree))

    # Mean absolute difference
    mad = float(np.mean(np.abs(return_models_p - tree_models_p)))

    # Pairwise correlations
    return {
        "status": "EVALUATED",
        "sample_count": n_samples,
        "mean_return_models_p": round(float(np.mean(return_models_p)), 4),
        "mean_tree_models_p": round(float(np.mean(tree_models_p)), 4),
        "return_vs_tree_correlation": round(_corr(return_models_p, tree_models_p), 4),
        "sign_agreement_fraction": round(sign_agreement, 4),
        "disagreement_fraction": round(1.0 - sign_agreement, 4),
        "mean_absolute_difference": round(mad, 4),
        "pairwise_correlations": {
            "lstm_vs_rf": round(_corr(lstm_arr, rf_arr), 4),
            "lstm_vs_xgb": round(_corr(lstm_arr, xgb_arr), 4),
            "arima_vs_rf": round(_corr(arima_arr, rf_arr), 4),
            "arima_vs_xgb": round(_corr(arima_arr, xgb_arr), 4),
            "lstm_vs_arima": round(_corr(lstm_arr, arima_arr), 4),
            "rf_vs_xgb": round(_corr(rf_arr, xgb_arr), 4),
        },
    }

