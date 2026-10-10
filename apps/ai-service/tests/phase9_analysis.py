"""
Phase 9 Forensic Analysis & Experimental Benchmarking:
Comprehensive comparison across Candidates 1-5, Weighting options,
Calibration, Confidence Gating, Consistency Layers, and XGBoost Stress Testing.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.metrics import brier_score_loss, log_loss


def calc_metrics(act_ret: np.ndarray, pred_ret: np.ndarray) -> dict[str, float]:
    mask = ~np.isnan(act_ret) & ~np.isnan(pred_ret)
    act = act_ret[mask]
    pr = pred_ret[mask]
    n = len(act)
    if n == 0:
        return {}
    
    err = (pr - act) * 100.0  # percentage points
    mae = float(np.mean(np.abs(err)))
    rmse = float(np.sqrt(np.mean(err ** 2)))
    mape = float(np.mean(np.abs(err / (np.abs(act * 100.0) + 1e-4))))
    dir_acc = float(np.mean(np.sign(pr) == np.sign(act)) * 100.0)
    mean_bias = float(np.mean(pr * 100.0))
    med_ret = float(np.median(pr * 100.0))
    std_ret = float(np.std(pr * 100.0))
    extreme_pct = float(np.mean(np.abs(pr * 100.0) > 5.0) * 100.0)
    
    return {
        "n": n,
        "mae": mae,
        "rmse": rmse,
        "mape": mape,
        "dir_acc": dir_acc,
        "mean_bias": mean_bias,
        "med_ret": med_ret,
        "std_ret": std_ret,
        "extreme_pct": extreme_pct,
    }


def calc_decision_stats(verdicts: list[str], actual_dirs: list[int]) -> dict[str, Any]:
    acts = np.array(actual_dirs)
    v_arr = np.array(verdicts)
    
    total = len(v_arr)
    n_buy = int(np.sum(v_arr == "buy"))
    n_sell = int(np.sum(v_arr == "sell"))
    n_hold = int(np.sum(v_arr == "hold"))
    
    buy_acc = float(np.mean(acts[v_arr == "buy"] == 1) * 100.0) if n_buy > 0 else 0.0
    sell_acc = float(np.mean(acts[v_arr == "sell"] == 0) * 100.0) if n_sell > 0 else 0.0
    hold_acc = float(np.mean(np.abs(acts[v_arr == "hold"] - 0.5) <= 0.5) * 100.0) if n_hold > 0 else 0.0
    
    # Overall directional accuracy of non-hold decisions
    active_mask = (v_arr == "buy") | (v_arr == "sell")
    if np.sum(active_mask) > 0:
        pred_active_dir = np.where(v_arr[active_mask] == "buy", 1, 0)
        active_acc = float(np.mean(pred_active_dir == acts[active_mask]) * 100.0)
    else:
        active_acc = 0.0
        
    return {
        "total": total,
        "n_buy": n_buy,
        "n_sell": n_sell,
        "n_hold": n_hold,
        "pct_buy": float(n_buy / total * 100.0),
        "pct_sell": float(n_sell / total * 100.0),
        "pct_hold": float(n_hold / total * 100.0),
        "buy_acc": buy_acc,
        "sell_acc": sell_acc,
        "active_acc": active_acc,
    }


def evaluate_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    # -------------------------------------------------------------
    # 1. Models & Baseline Arrays
    # -------------------------------------------------------------
    actual_returns = np.array([r["actual_return"] for r in records])
    actual_dirs = [r["actual_direction"] for r in records]
    
    # Baseline return-level predictions
    ret_naive = np.zeros_like(actual_returns)
    ret_arima = np.array([r["ret_arima"] for r in records])
    ret_lstm = np.array([r["ret_lstm"] for r in records])
    ret_ens2 = np.array([r["ret_ens2"] for r in records])
    
    # Tree probabilities
    rf_probs_raw = np.array([r["rf_prob"] for r in records])
    xgb_probs_raw = np.array([r["xgb_prob"] for r in records])
    rf_probs_cal = np.array([r["rf_prob_platt"] for r in records])
    xgb_probs_cal = np.array([r["xgb_prob_platt"] for r in records])
    
    ret_sigmas = np.array([r["ret_sigma"] for r in records])
    
    # -------------------------------------------------------------
    # PART B: Probability Calibration Metrics
    # -------------------------------------------------------------
    def get_cal_metrics(p: np.ndarray, y: np.ndarray):
        brier = float(np.mean((p - y) ** 2))
        p_c = np.clip(p, 1e-6, 1.0 - 1e-6)
        ll = float(log_loss(y, p_c, labels=[0, 1]))
        bins = np.linspace(0, 1, 6)
        bin_idx = np.digitize(p, bins) - 1
        ece = 0.0
        for b in range(5):
            in_b = bin_idx == b
            if np.sum(in_b) > 0:
                ece += np.sum(in_b) / len(y) * abs(np.mean(y[in_b]) - np.mean(p[in_b]))
        dir_acc = float(np.mean((p > 0.5) == y) * 100.0)
        return {
            "brier": brier,
            "log_loss": ll,
            "ece": float(ece),
            "dir_acc": dir_acc,
            "mean_p": float(np.mean(p)),
            "std_p": float(np.std(p)),
            "pct_extreme": float(np.mean((p > 0.9) | (p < 0.1)) * 100.0),
        }
    
    y_act = np.array(actual_dirs)
    cal_rf_raw = get_cal_metrics(rf_probs_raw, y_act)
    cal_rf_cal = get_cal_metrics(rf_probs_cal, y_act)
    cal_xgb_raw = get_cal_metrics(xgb_probs_raw, y_act)
    cal_xgb_cal = get_cal_metrics(xgb_probs_cal, y_act)
    
    # -------------------------------------------------------------
    # PART C & D & E: Candidate Architectures Simulation
    # -------------------------------------------------------------
    base_w = {"lstm": 0.20, "arima": 0.14, "rf": 0.22, "xgb": 0.22}
    tot_base_w = sum(base_w.values())  # 0.78
    norm_w = {k: v / tot_base_w for k, v in base_w.items()}
    
    sim_results = {}
    
    # Helper to run DecisionEngine voting logic
    def run_ensemble(signals_dict, confs_dict, use_conf_weighting=True, buy_th=0.15, sell_th=-0.15, gate_conf_th=0.0):
        weighted_signals = []
        confidences = []
        verdicts = []
        
        for i in range(len(records)):
            sigs = [signals_dict[m][i] for m in ["lstm", "arima", "rf", "xgb"]]
            cfs = [confs_dict[m][i] for m in ["lstm", "arima", "rf", "xgb"]]
            
            if use_conf_weighting:
                adj_w = [norm_w[m] * cfs[idx] for idx, m in enumerate(["lstm", "arima", "rf", "xgb"])]
            else:
                adj_w = [norm_w[m] for idx, m in enumerate(["lstm", "arima", "rf", "xgb"])]
                
            tot_w = sum(adj_w)
            w_sig = sum(s * w for s, w in zip(sigs, adj_w)) / tot_w
            
            avg_c = float(np.mean(cfs))
            penalty = float(np.std(sigs))
            agree_factor = max(0.2, 1.0 - penalty)
            ovr_conf = float(np.clip(avg_c * agree_factor, 0.0, 1.0))
            
            # Gating logic
            if w_sig > buy_th:
                v = "buy" if ovr_conf >= gate_conf_th else "hold"
            elif w_sig < sell_th:
                v = "sell" if ovr_conf >= gate_conf_th else "hold"
            else:
                v = "hold"
                
            weighted_signals.append(w_sig)
            confidences.append(ovr_conf)
            verdicts.append(v)
            
        return np.array(weighted_signals), np.array(confidences), verdicts

    # 1. CANDIDATE 1 (CURRENT SYSTEM: tanh(10r) for TS, 2p-1 for trees, confidence-weighted)
    sig_c1_lstm = np.tanh(ret_lstm * 10.0)
    sig_c1_arima = np.tanh(ret_arima * 10.0)
    sig_c1_rf = 2.0 * rf_probs_raw - 1.0
    sig_c1_xgb = 2.0 * xgb_probs_raw - 1.0
    
    conf_c1_lstm = np.full(len(records), 0.70)
    conf_c1_arima = np.full(len(records), 0.65)
    conf_c1_rf = np.maximum(rf_probs_raw, 1.0 - rf_probs_raw)
    conf_c1_xgb = np.maximum(xgb_probs_raw, 1.0 - xgb_probs_raw)
    
    c1_sigs = {"lstm": sig_c1_lstm, "arima": sig_c1_arima, "rf": sig_c1_rf, "xgb": sig_c1_xgb}
    c1_confs = {"lstm": conf_c1_lstm, "arima": conf_c1_arima, "rf": conf_c1_rf, "xgb": conf_c1_xgb}
    
    w_sig_c1, conf_c1, v_c1 = run_ensemble(c1_sigs, c1_confs, use_conf_weighting=True)
    
    # 2. CANDIDATE 2 (COMMON PROBABILITY SPACE: P(up) via Phi(r/sigma) for TS, 2p-1 for all)
    p_up_lstm = norm.cdf(ret_lstm / ret_sigmas)
    p_up_arima = norm.cdf(ret_arima / ret_sigmas)
    
    sig_c2_lstm = 2.0 * p_up_lstm - 1.0
    sig_c2_arima = 2.0 * p_up_arima - 1.0
    sig_c2_rf = 2.0 * rf_probs_raw - 1.0
    sig_c2_xgb = 2.0 * xgb_probs_raw - 1.0
    
    conf_c2_lstm = np.maximum(p_up_lstm, 1.0 - p_up_lstm)
    conf_c2_arima = np.maximum(p_up_arima, 1.0 - p_up_arima)
    conf_c2_rf = conf_c1_rf
    conf_c2_xgb = conf_c1_xgb
    
    c2_sigs = {"lstm": sig_c2_lstm, "arima": sig_c2_arima, "rf": sig_c2_rf, "xgb": sig_c2_xgb}
    c2_confs = {"lstm": conf_c2_lstm, "arima": conf_c2_arima, "rf": conf_c2_rf, "xgb": conf_c2_xgb}
    w_sig_c2, conf_c2, v_c2 = run_ensemble(c2_sigs, c2_confs, use_conf_weighting=True)

    # 3. CANDIDATE 3 (STANDARDIZED RETURN SPACE: trees mapped to return = (p-0.5)*2*sigma, all standardized)
    ret_rf = (rf_probs_raw - 0.5) * 2.0 * ret_sigmas
    ret_xgb = (xgb_probs_raw - 0.5) * 2.0 * ret_sigmas
    
    sig_c3_lstm = np.tanh(ret_lstm / (ret_sigmas * 2.0))
    sig_c3_arima = np.tanh(ret_arima / (ret_sigmas * 2.0))
    sig_c3_rf = np.tanh(ret_rf / (ret_sigmas * 2.0))
    sig_c3_xgb = np.tanh(ret_xgb / (ret_sigmas * 2.0))
    
    c3_sigs = {"lstm": sig_c3_lstm, "arima": sig_c3_arima, "rf": sig_c3_rf, "xgb": sig_c3_xgb}
    c3_confs = c1_confs
    w_sig_c3, conf_c3, v_c3 = run_ensemble(c3_sigs, c3_confs, use_conf_weighting=True)

    # 4. CANDIDATE 4 (BASE-WEIGHT ONLY AGGREGATION: Candidate 1 without double confidence weighting)
    w_sig_c4, conf_c4, v_c4 = run_ensemble(c1_sigs, c1_confs, use_conf_weighting=False)

    # 5. CANDIDATE 5 (CALIBRATED PROBABILITY SPACE: Platt-calibrated trees, Phi(r/sigma) TS, base-weight aggregation)
    sig_c5_lstm = sig_c2_lstm
    sig_c5_arima = sig_c2_arima
    sig_c5_rf = 2.0 * rf_probs_cal - 1.0
    sig_c5_xgb = 2.0 * xgb_probs_cal - 1.0
    
    conf_c5_lstm = conf_c2_lstm
    conf_c5_arima = conf_c2_arima
    conf_c5_rf = np.maximum(rf_probs_cal, 1.0 - rf_probs_cal)
    conf_c5_xgb = np.maximum(xgb_probs_cal, 1.0 - xgb_probs_cal)
    
    c5_sigs = {"lstm": sig_c5_lstm, "arima": sig_c5_arima, "rf": sig_c5_rf, "xgb": sig_c5_xgb}
    c5_confs = {"lstm": conf_c5_lstm, "arima": conf_c5_arima, "rf": conf_c5_rf, "xgb": conf_c5_xgb}
    w_sig_c5, conf_c5, v_c5 = run_ensemble(c5_sigs, c5_confs, use_conf_weighting=False)

    # 6. CANDIDATE 6 (CALIBRATED PROBABILITY SPACE WITH CONFIDENCE GATING: Candidate 5 + gate if conf < 0.50)
    w_sig_c6, conf_c6, v_c6 = run_ensemble(c5_sigs, c5_confs, use_conf_weighting=False, gate_conf_th=0.50)

    # 7. CANDIDATE 7 (PRICE CONSISTENCY VETO: Candidate 5 + veto BUY if ens2 price forecast < 0, veto SELL if ens2 > 0)
    v_c7 = []
    for i, v in enumerate(v_c5):
        ens2_dir = 1 if ret_ens2[i] > 0 else -1
        if v == "buy" and ens2_dir == -1:
            v_c7.append("hold")  # veto conflicting buy
        elif v == "sell" and ens2_dir == 1:
            v_c7.append("hold")  # veto conflicting sell
        else:
            v_c7.append(v)

    # -------------------------------------------------------------
    # PART G: XGBoost Dominance Stress Test
    # -------------------------------------------------------------
    # Compare Candidate 1 with variants:
    # G1: Raw XGBoost (Candidate 1)
    # G2: XGBoost Excluded (Voting only on LSTM, ARIMA, RF)
    w_no_xgb = {"lstm": 0.20/0.56, "arima": 0.14/0.56, "rf": 0.22/0.56}
    v_no_xgb = []
    for i in range(len(records)):
        sigs = [c1_sigs[m][i] for m in ["lstm", "arima", "rf"]]
        cfs = [c1_confs[m][i] for m in ["lstm", "arima", "rf"]]
        adj_w = [w_no_xgb[m] * cfs[idx] for idx, m in enumerate(["lstm", "arima", "rf"])]
        w_sig = sum(s * w for s, w in zip(sigs, adj_w)) / sum(adj_w)
        v = "buy" if w_sig > 0.15 else ("sell" if w_sig < -0.15 else "hold")
        v_no_xgb.append(v)
        
    # G3: Both Classifiers Excluded (Voting only on LSTM + ARIMA)
    w_ts_only = {"lstm": 0.20/0.34, "arima": 0.14/0.34}
    v_ts_only = []
    for i in range(len(records)):
        sigs = [c1_sigs[m][i] for m in ["lstm", "arima"]]
        cfs = [c1_confs[m][i] for m in ["lstm", "arima"]]
        adj_w = [w_ts_only[m] * cfs[idx] for idx, m in enumerate(["lstm", "arima"])]
        w_sig = sum(s * w for s, w in zip(sigs, adj_w)) / sum(adj_w)
        v = "buy" if w_sig > 0.15 else ("sell" if w_sig < -0.15 else "hold")
        v_ts_only.append(v)

    # Calculate dominance metrics
    # Disagreement where XGB was opposite to all other 3 active models:
    xgb_sole_divergence = 0
    xgb_flips_to_buy = 0
    for i in range(len(records)):
        others_bearish = (c1_sigs["lstm"][i] < 0) and (c1_sigs["arima"][i] < 0) and (c1_sigs["rf"][i] < 0)
        xgb_bullish = c1_sigs["xgb"][i] > 0
        if others_bearish and xgb_bullish:
            xgb_sole_divergence += 1
            if v_c1[i] == "buy":
                xgb_flips_to_buy += 1
                
    xgb_stress = {
        "xgb_sole_divergence_count": xgb_sole_divergence,
        "xgb_sole_divergence_pct": float(xgb_sole_divergence / len(records) * 100.0),
        "xgb_flips_to_buy_count": xgb_flips_to_buy,
        "xgb_flips_to_buy_pct": float(xgb_flips_to_buy / len(records) * 100.0),
        "stats_raw_c1": calc_decision_stats(v_c1, actual_dirs),
        "stats_no_xgb": calc_decision_stats(v_no_xgb, actual_dirs),
        "stats_ts_only": calc_decision_stats(v_ts_only, actual_dirs),
    }

    # Compile all decision stats
    architectures = {
        "1. Naive Baseline": {"metrics": calc_metrics(actual_returns, ret_naive), "decisions": {"dir_acc": 50.0}},
        "2. ARIMA": {"metrics": calc_metrics(actual_returns, ret_arima), "decisions": {"dir_acc": calc_metrics(actual_returns, ret_arima)["dir_acc"]}},
        "3. Return-LSTM": {"metrics": calc_metrics(actual_returns, ret_lstm), "decisions": {"dir_acc": calc_metrics(actual_returns, ret_lstm)["dir_acc"]}},
        "4. Current Price Ensemble (LSTM+ARIMA)": {"metrics": calc_metrics(actual_returns, ret_ens2), "decisions": {"dir_acc": calc_metrics(actual_returns, ret_ens2)["dir_acc"]}},
        "5. Current DecisionEngine (Candidate 1)": {"metrics": calc_metrics(actual_returns, ret_ens2), "decisions": calc_decision_stats(v_c1, actual_dirs)},
        "6. Candidate 2 (Common Probability Space)": {"metrics": calc_metrics(actual_returns, ret_ens2), "decisions": calc_decision_stats(v_c2, actual_dirs)},
        "7. Candidate 3 (Standardized Return Space)": {"metrics": calc_metrics(actual_returns, ret_ens2), "decisions": calc_decision_stats(v_c3, actual_dirs)},
        "8. Candidate 4 (Base-Weight-Only Aggregation)": {"metrics": calc_metrics(actual_returns, ret_ens2), "decisions": calc_decision_stats(v_c4, actual_dirs)},
        "9. Candidate 5 (Calibrated Probability Space)": {"metrics": calc_metrics(actual_returns, ret_ens2), "decisions": calc_decision_stats(v_c5, actual_dirs)},
        "10. Candidate 6 (Calibrated + Conf Gating >= 50%)": {"metrics": calc_metrics(actual_returns, ret_ens2), "decisions": calc_decision_stats(v_c6, actual_dirs)},
        "11. Candidate 7 (Calibrated + Price Consistency Veto)": {"metrics": calc_metrics(actual_returns, ret_ens2), "decisions": calc_decision_stats(v_c7, actual_dirs)},
    }
    
    return {
        "calibration": {
            "rf_raw": cal_rf_raw,
            "rf_cal": cal_rf_cal,
            "xgb_raw": cal_xgb_raw,
            "xgb_cal": cal_xgb_cal,
        },
        "xgb_stress": xgb_stress,
        "architectures": architectures,
    }


def main():
    print("Loading simulation output from data/phase9_raw_simulation.json...")
    with open("data/phase9_raw_simulation.json") as f:
        records = json.load(f)
        
    w1_records = [r for r in records if "Window 1" in r["window"]]
    w2_records = [r for r in records if "Window 2" in r["window"]]
    w3_records = [r for r in records if "Window 3" in r["window"]]
    
    print(f"Loaded: Total={len(records)}, W1={len(w1_records)}, W2={len(w2_records)}, W3={len(w3_records)}")
    
    print("\nRunning Evaluation on Aggregate (180 days)...")
    agg_res = evaluate_records(records)
    
    print("Running Evaluation on Window 1 (Jul-Sep 2026)...")
    w1_res = evaluate_records(w1_records)
    
    print("Running Evaluation on Window 2 (Apr-Jul 2026)...")
    w2_res = evaluate_records(w2_records)
    
    print("Running Evaluation on Window 3 (Jan-Apr 2026)...")
    w3_res = evaluate_records(w3_records)
    
    final_output = {
        "aggregate": agg_res,
        "window1": w1_res,
        "window2": w2_res,
        "window3": w3_res,
    }
    
    with open("data/phase9_final_analysis_results.json", "w") as f:
        json.dump(final_output, f, indent=2)
        
    print("\nFinal results compiled to data/phase9_final_analysis_results.json!")


if __name__ == "__main__":
    main()
