"""
Pure mathematical and statistical metrics calculator for Phase 15.

INVEST IQ — Model Health, Calibration & Drift Subsystem.

Functions implemented:
- Brier Score
- Log Loss (Binary Cross-Entropy)
- Expected Calibration Error (ECE)
- Population Stability Index (PSI)
- Two-Sample Kolmogorov-Smirnov (KS) Drift Test
- Probability Distribution Statistics (mean, median, std, min, max, p5, p95)
- Probability Collapse & Saturation Detection
- Decision Distribution & Abnormality Detection
- Model Disagreement & Dispersion
- Predictive Performance (Causal, strictly outcome-dependent)
"""

from __future__ import annotations

import math
from typing import Any, Sequence

import numpy as np
from scipy import stats


def clean_probabilities_and_labels(
    probabilities: Sequence[float],
    labels: Sequence[float | int],
) -> tuple[np.ndarray, np.ndarray]:
    """Clean and validate probability and label pairs, stripping NaNs and Infs."""
    p_arr = np.asarray(probabilities, dtype=float)
    y_arr = np.asarray(labels, dtype=float)

    if p_arr.size == 0 or y_arr.size == 0 or p_arr.size != y_arr.size:
        return np.array([], dtype=float), np.array([], dtype=float)

    mask = np.isfinite(p_arr) & np.isfinite(y_arr)
    p_clean = p_arr[mask]
    y_clean = y_arr[mask]

    # Labels must be binary (0 or 1)
    label_mask = (y_clean == 0) | (y_clean == 1)
    p_clean = p_clean[label_mask]
    y_clean = y_clean[label_mask]

    # Probabilities must be clamped in [0, 1]
    p_clean = np.clip(p_clean, 0.0, 1.0)
    return p_clean, y_clean


def compute_brier_score(
    probabilities: Sequence[float],
    labels: Sequence[float | int],
) -> float | None:
    """Compute mean squared error between probabilities and binary labels.

    Formula:
        Brier = (1 / N) * sum((p_i - y_i)^2)
    Range: [0.0, 1.0], where 0.0 is perfect accuracy/calibration.
    """
    p, y = clean_probabilities_and_labels(probabilities, labels)
    if p.size == 0:
        return None
    return float(np.mean((p - y) ** 2))


def compute_log_loss(
    probabilities: Sequence[float],
    labels: Sequence[float | int],
    eps: float = 1e-15,
) -> float | None:
    """Compute binary cross-entropy loss.

    Formula:
        LogLoss = - (1 / N) * sum(y_i * ln(p_i) + (1 - y_i) * ln(1 - p_i))
    """
    p, y = clean_probabilities_and_labels(probabilities, labels)
    if p.size == 0:
        return None
    p_clipped = np.clip(p, eps, 1.0 - eps)
    loss = -np.mean(y * np.log(p_clipped) + (1.0 - y) * np.log(1.0 - p_clipped))
    return float(loss)


def compute_ece(
    probabilities: Sequence[float],
    labels: Sequence[float | int],
    n_bins: int = 10,
) -> float | None:
    """Compute Expected Calibration Error (ECE) across equally spaced probability bins.

    Formula:
        ECE = sum_{m=1}^M (|B_m| / N) * |acc(B_m) - conf(B_m)|
    """
    p, y = clean_probabilities_and_labels(probabilities, labels)
    n = p.size
    if n == 0:
        return None

    bin_boundaries = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0

    for i in range(n_bins):
        bin_lower = bin_boundaries[i]
        bin_upper = bin_boundaries[i + 1]

        if i == n_bins - 1:
            in_bin = (p >= bin_lower) & (p <= bin_upper)
        else:
            in_bin = (p >= bin_lower) & (p < bin_upper)

        bin_count = np.sum(in_bin)
        if bin_count > 0:
            bin_acc = float(np.mean(y[in_bin]))
            bin_conf = float(np.mean(p[in_bin]))
            ece += (bin_count / n) * abs(bin_acc - bin_conf)

    return float(ece)


def compute_distribution_statistics(
    probabilities: Sequence[float],
    collapse_std_threshold: float = 0.005,
    saturation_fraction_threshold: float = 0.90,
) -> dict[str, Any]:
    """Compute descriptive statistics and detect probability collapse/saturation."""
    p_arr = np.asarray(probabilities, dtype=float)
    p_clean = p_arr[np.isfinite(p_arr)]

    if p_clean.size == 0:
        return {
            "sample_count": 0,
            "mean": None,
            "median": None,
            "std": None,
            "min": None,
            "max": None,
            "p5": None,
            "p95": None,
            "is_collapsed": False,
            "is_saturated": False,
        }

    p_clean = np.clip(p_clean, 0.0, 1.0)
    mean_val = float(np.mean(p_clean))
    med_val = float(np.median(p_clean))
    std_val = float(np.std(p_clean))
    min_val = float(np.min(p_clean))
    max_val = float(np.max(p_clean))
    p5_val = float(np.percentile(p_clean, 5))
    p95_val = float(np.percentile(p_clean, 95))

    # Collapse detection: std is suspiciously low or span is virtually zero
    is_collapsed = (std_val < collapse_std_threshold) or ((max_val - min_val) < 0.005)

    # Saturation detection: majority of values pinned to extremes
    extreme_count = np.sum((p_clean < 0.02) | (p_clean > 0.98))
    is_saturated = (extreme_count / p_clean.size) >= saturation_fraction_threshold

    return {
        "sample_count": int(p_clean.size),
        "mean": mean_val,
        "median": med_val,
        "std": std_val,
        "min": min_val,
        "max": max_val,
        "p5": p5_val,
        "p95": p95_val,
        "is_collapsed": is_collapsed,
        "is_saturated": is_saturated,
    }


def compute_psi(
    actual: Sequence[float],
    reference: Sequence[float],
    n_bins: int = 10,
    eps: float = 1e-4,
) -> float | None:
    """Compute Population Stability Index (PSI) between actual and reference distributions.

    Formula:
        PSI = sum_{b=1}^K (Actual%_b - Ref%_b) * ln(Actual%_b / Ref%_b)
    """
    act = np.asarray(actual, dtype=float)
    ref = np.asarray(reference, dtype=float)

    act_clean = act[np.isfinite(act)]
    ref_clean = ref[np.isfinite(ref)]

    if act_clean.size == 0 or ref_clean.size == 0:
        return None

    # Use fixed 10 bins over [0, 1] for probabilities
    bins = np.linspace(0.0, 1.0, n_bins + 1)
    act_counts, _ = np.histogram(act_clean, bins=bins)
    ref_counts, _ = np.histogram(ref_clean, bins=bins)

    act_total = act_clean.size
    ref_total = ref_clean.size

    # Smoothed percentages to avoid division by zero or log(0)
    act_pct = (act_counts + eps) / (act_total + n_bins * eps)
    ref_pct = (ref_counts + eps) / (ref_total + n_bins * eps)

    psi_val = np.sum((act_pct - ref_pct) * np.log(act_pct / ref_pct))
    return float(max(0.0, psi_val))


def compute_ks_drift(
    actual: Sequence[float],
    reference: Sequence[float],
) -> tuple[float | None, float | None]:
    """Perform two-sample Kolmogorov-Smirnov test to detect distribution drift.

    Returns:
        (statistic, p_value)
    """
    act = np.asarray(actual, dtype=float)
    ref = np.asarray(reference, dtype=float)

    act_clean = act[np.isfinite(act)]
    ref_clean = ref[np.isfinite(ref)]

    if act_clean.size == 0 or ref_clean.size == 0:
        return None, None

    res = stats.ks_2samp(act_clean, ref_clean)
    return float(res.statistic), float(res.pvalue)


def compute_decision_distribution(
    verdicts: Sequence[str],
) -> dict[str, Any]:
    """Compute rolling decision counts and detect abnormalities."""
    total = len(verdicts)
    if total == 0:
        return {
            "buy_count": 0,
            "sell_count": 0,
            "hold_count": 0,
            "total_count": 0,
            "buy_pct": 0.0,
            "sell_pct": 0.0,
            "hold_pct": 0.0,
            "abnormality_flag": False,
            "notes": ("Empty verdict history",),
        }

    normalized = [str(v).lower().strip() for v in verdicts]
    buy_count = sum(1 for v in normalized if v == "buy")
    sell_count = sum(1 for v in normalized if v == "sell")
    hold_count = sum(1 for v in normalized if v == "hold")

    buy_pct = buy_count / total
    sell_pct = sell_count / total
    hold_pct = hold_count / total

    notes: list[str] = []
    abnormality_flag = False

    # Detect complete absence of BUY/SELL over meaningful sample
    if total >= 20 and (buy_count == 0 and sell_count == 0):
        abnormality_flag = True
        notes.append("Complete absence of BUY/SELL verdicts over window (100% HOLD)")

    # Detect sudden extreme verdict explosion
    if buy_pct > 0.80 and total >= 10:
        abnormality_flag = True
        notes.append(f"Sudden BUY explosion: {buy_pct * 100:.1f}% BUY verdicts")
    elif sell_pct > 0.80 and total >= 10:
        abnormality_flag = True
        notes.append(f"Sudden SELL explosion: {sell_pct * 100:.1f}% SELL verdicts")

    return {
        "buy_count": buy_count,
        "sell_count": sell_count,
        "hold_count": hold_count,
        "total_count": total,
        "buy_pct": float(buy_pct),
        "sell_pct": float(sell_pct),
        "hold_pct": float(hold_pct),
        "abnormality_flag": abnormality_flag,
        "notes": tuple(notes),
    }


def compute_model_disagreement(
    model_probabilities: Sequence[dict[str, float]],
    consensus_probabilities: Sequence[float],
    divergence_flags: Sequence[bool],
) -> dict[str, Any]:
    """Compute consensus dispersion and pairwise disagreement between member models."""
    sample_count = len(model_probabilities)
    if sample_count == 0:
        return {
            "mean_pairwise_disagreement": None,
            "max_disagreement": None,
            "consensus_distance": None,
            "divergence_frequency": None,
            "sample_count": 0,
        }

    pairwise_diffs: list[float] = []
    consensus_diffs: list[float] = []

    for run_models, c_prob in zip(model_probabilities, consensus_probabilities, strict=False):
        valid_probs = [float(v) for v in run_models.values() if np.isfinite(v)]
        if len(valid_probs) >= 2:
            # Pairwise differences
            for i in range(len(valid_probs)):
                for j in range(i + 1, len(valid_probs)):
                    pairwise_diffs.append(abs(valid_probs[i] - valid_probs[j]))
        if np.isfinite(c_prob):
            for p in valid_probs:
                consensus_diffs.append(abs(p - c_prob))

    mean_pairwise = float(np.mean(pairwise_diffs)) if pairwise_diffs else 0.0
    max_pairwise = float(np.max(pairwise_diffs)) if pairwise_diffs else 0.0
    mean_cons_dist = float(np.mean(consensus_diffs)) if consensus_diffs else 0.0

    div_count = sum(1 for d in divergence_flags if bool(d))
    div_freq = float(div_count / sample_count)

    return {
        "mean_pairwise_disagreement": mean_pairwise,
        "max_disagreement": max_pairwise,
        "consensus_distance": mean_cons_dist,
        "divergence_frequency": div_freq,
        "sample_count": sample_count,
    }


def compute_predictive_performance(
    predictions: Sequence[dict[str, Any]],
) -> dict[str, Any]:
    """Compute outcome-dependent predictive performance metrics.

    IMPORTANT:
    Only predictions where the actual outcome price has been recorded are evaluated.
    Never uses future data to influence predictions.
    """
    valid_predictions = [
        p for p in predictions
        if p.get("actual_price") is not None and p.get("current_price") is not None
        and np.isfinite(p["actual_price"]) and np.isfinite(p["current_price"])
        and p["current_price"] > 0
    ]

    sample_count = len(valid_predictions)
    if sample_count == 0:
        return {
            "sample_count": 0,
            "directional_accuracy": None,
            "buy_precision": None,
            "sell_precision": None,
            "avg_realized_return": None,
            "avg_predicted_return": None,
            "prediction_error_mae": None,
            "prediction_error_rmse": None,
        }

    correct_direction = 0
    buy_tp = 0
    buy_total = 0
    sell_tp = 0
    sell_total = 0
    realized_returns: list[float] = []
    predicted_returns: list[float] = []
    price_errors: list[float] = []

    for item in valid_predictions:
        curr = float(item["current_price"])
        act = float(item["actual_price"])
        pred_price = float(item.get("predicted_price", curr))
        verdict = str(item.get("verdict", "hold")).lower().strip()
        delta = float(item.get("delta", 0.0))

        # Realized next-day return
        realized_ret = (act - curr) / curr
        realized_returns.append(realized_ret)

        # Predicted 1-day return
        pred_ret = (pred_price - curr) / curr
        predicted_returns.append(pred_ret)

        price_errors.append(abs(pred_price - act))

        # Directional sign match
        # If delta > 0, model predicted up; if delta < 0, down.
        actual_up = realized_ret > 0
        predicted_up = delta > 0 or pred_ret > 0

        if actual_up == predicted_up:
            correct_direction += 1

        if verdict == "buy":
            buy_total += 1
            if actual_up:
                buy_tp += 1
        elif verdict == "sell":
            sell_total += 1
            if not actual_up:
                sell_tp += 1

    directional_acc = correct_direction / sample_count
    buy_prec = (buy_tp / buy_total) if buy_total > 0 else None
    sell_prec = (sell_tp / sell_total) if sell_total > 0 else None
    avg_real_ret = float(np.mean(realized_returns))
    avg_pred_ret = float(np.mean(predicted_returns))
    mae = float(np.mean(price_errors))
    rmse = float(np.sqrt(np.mean(np.array(price_errors) ** 2)))

    return {
        "sample_count": sample_count,
        "directional_accuracy": float(directional_acc),
        "buy_precision": float(buy_prec) if buy_prec is not None else None,
        "sell_precision": float(sell_prec) if sell_prec is not None else None,
        "avg_realized_return": avg_real_ret,
        "avg_predicted_return": avg_pred_ret,
        "prediction_error_mae": mae,
        "prediction_error_rmse": rmse,
    }


# ============================================================================
# ALIASES AND ADAPTER HELPERS FOR MONITORING SERVICE
# ============================================================================

from dataclasses import dataclass
from src.domain.ml.monitoring_entities import (
    DecisionDistributionMetric,
    DisagreementMetric,
    MonitoringStatus,
)


@dataclass(frozen=True, slots=True)
class ProbabilityStats:
    sample_count: int
    mean: float | None
    median: float | None
    std: float | None
    min: float | None
    max: float | None
    p5: float | None
    p95: float | None
    is_collapsed: bool
    is_saturated: bool


def calculate_probability_statistics(
    probabilities: Sequence[float],
    collapse_std_threshold: float = 0.005,
    saturation_fraction_threshold: float = 0.90,
) -> ProbabilityStats:
    d = compute_distribution_statistics(
        probabilities,
        collapse_std_threshold=collapse_std_threshold,
        saturation_fraction_threshold=saturation_fraction_threshold,
    )
    return ProbabilityStats(**d)


def detect_probability_collapse(
    probabilities: Sequence[float],
    collapse_threshold: float = 0.005,
) -> bool:
    stats_dict = compute_distribution_statistics(
        probabilities,
        collapse_std_threshold=collapse_threshold,
    )
    return bool(stats_dict["is_collapsed"])


def detect_probability_saturation(
    probabilities: Sequence[float],
    saturation_threshold: float = 0.90,
) -> bool:
    stats_dict = compute_distribution_statistics(
        probabilities,
        saturation_fraction_threshold=saturation_threshold,
    )
    return bool(stats_dict["is_saturated"])


def calculate_brier_score(
    y_true: Sequence[float | int],
    y_prob: Sequence[float],
) -> float | None:
    return compute_brier_score(probabilities=y_prob, labels=y_true)


def calculate_log_loss(
    y_true: Sequence[float | int],
    y_prob: Sequence[float],
) -> float | None:
    return compute_log_loss(probabilities=y_prob, labels=y_true)


def calculate_ece(
    y_true: Sequence[float | int],
    y_prob: Sequence[float],
    n_bins: int = 10,
) -> float | None:
    return compute_ece(probabilities=y_prob, labels=y_true, n_bins=n_bins)


def calculate_psi(
    reference: Sequence[float],
    actual: Sequence[float],
    n_bins: int = 10,
) -> float | None:
    return compute_psi(actual=actual, reference=reference, n_bins=n_bins)


def calculate_ks_drift(
    reference: Sequence[float],
    actual: Sequence[float],
) -> tuple[float | None, float | None]:
    return compute_ks_drift(actual=actual, reference=reference)


def calculate_decision_distribution(
    verdicts: Sequence[str],
    window: int = 20,
) -> DecisionDistributionMetric:
    d = compute_decision_distribution(verdicts)
    status: MonitoringStatus = "NORMAL"
    if d["abnormality_flag"]:
        if any("Sudden" in n for n in d["notes"]):
            status = "ALERT"
        else:
            status = "WARNING"

    return DecisionDistributionMetric(
        window=window,
        buy_count=d["buy_count"],
        sell_count=d["sell_count"],
        hold_count=d["hold_count"],
        total_count=d["total_count"],
        buy_pct=d["buy_pct"],
        sell_pct=d["sell_pct"],
        hold_pct=d["hold_pct"],
        abnormality_flag=d["abnormality_flag"],
        status=status,
        notes=d["notes"],
    )


def calculate_directional_accuracy(
    y_true: Sequence[int],
    y_pred: Sequence[int],
) -> float | None:
    if not y_true or len(y_true) != len(y_pred):
        return None
    matches = sum(1 for yt, yp in zip(y_true, y_pred, strict=False) if yt == yp)
    return float(matches / len(y_true))


def calculate_precision_score(
    y_true: Sequence[int],
    verdicts: Sequence[str],
    target_verdict: str = "BUY",
) -> float | None:
    target = target_verdict.upper()
    total_calls = 0
    true_positives = 0
    for yt, v in zip(y_true, verdicts, strict=False):
        if str(v).upper() == target:
            total_calls += 1
            if yt == 1:
                true_positives += 1
    if total_calls == 0:
        return None
    return float(true_positives / total_calls)


def calculate_model_disagreement(
    matrix: Sequence[Sequence[float]],
    consensus_list: Sequence[float],
    divergence_threshold: float = 0.20,
) -> DisagreementMetric:
    if not matrix or len(matrix) == 0:
        return DisagreementMetric(
            mean_pairwise_disagreement=None,
            max_disagreement=None,
            consensus_distance=None,
            divergence_frequency=None,
            sample_count=0,
            status="INSUFFICIENT_DATA",
        )

    pairwise_diffs: list[float] = []
    consensus_diffs: list[float] = []
    div_count = 0

    for row, c_prob in zip(matrix, consensus_list, strict=False):
        row_arr = [float(v) for v in row if np.isfinite(v)]
        if len(row_arr) >= 2:
            row_max_diff = 0.0
            for i in range(len(row_arr)):
                for j in range(i + 1, len(row_arr)):
                    diff = abs(row_arr[i] - row_arr[j])
                    pairwise_diffs.append(diff)
                    if diff > row_max_diff:
                        row_max_diff = diff
            if row_max_diff >= divergence_threshold:
                div_count += 1
        if np.isfinite(c_prob):
            for p in row_arr:
                consensus_diffs.append(abs(p - c_prob))

    mean_pairwise = float(np.mean(pairwise_diffs)) if pairwise_diffs else 0.0
    max_pairwise = float(np.max(pairwise_diffs)) if pairwise_diffs else 0.0
    mean_cons_dist = float(np.mean(consensus_diffs)) if consensus_diffs else 0.0
    div_freq = float(div_count / len(matrix)) if matrix else 0.0

    return DisagreementMetric(
        mean_pairwise_disagreement=round(mean_pairwise, 4),
        max_disagreement=round(max_pairwise, 4),
        consensus_distance=round(mean_cons_dist, 4),
        divergence_frequency=round(div_freq, 4),
        sample_count=len(matrix),
        status="NORMAL",
    )


def evaluate_calibration_status(
    ece: float | None,
    brier: float | None,
    ece_alert_threshold: float = 0.15,
    ece_warning_threshold: float = 0.10,
    brier_alert_threshold: float = 0.28,
    brier_warning_threshold: float = 0.25,
) -> tuple[MonitoringStatus, tuple[str, ...]]:
    reasons: list[str] = []
    status: MonitoringStatus = "NORMAL"

    if ece is not None:
        if ece > ece_alert_threshold:
            status = "ALERT"
            reasons.append(f"ECE ({ece:.4f}) exceeds ALERT threshold {ece_alert_threshold}")
        elif ece > ece_warning_threshold:
            status = "WARNING"
            reasons.append(f"ECE ({ece:.4f}) exceeds WARNING threshold {ece_warning_threshold}")

    if brier is not None:
        if brier > brier_alert_threshold:
            status = "ALERT"
            reasons.append(f"Brier ({brier:.4f}) exceeds ALERT threshold {brier_alert_threshold}")
        elif brier > brier_warning_threshold and status != "ALERT":
            status = "WARNING"
            reasons.append(f"Brier ({brier:.4f}) exceeds WARNING threshold {brier_warning_threshold}")

    return status, tuple(reasons)

