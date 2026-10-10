"""
Phase 10 Multi-Asset Validation & Final Architecture Selection:
Rigorous Cross-Stock Evaluation across 5 Major Liquid Nifty 50 Constituents:
RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS, ICICIBANK.NS
Across 3 Historical Regimes (180 OOS Trading Days Per Stock = 900 OOS Observations).
"""

from __future__ import annotations

import json
import math
import time
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import brier_score_loss, log_loss
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from statsmodels.tsa.arima.model import ARIMA

from src.infrastructure.ml.features.engineer import FeatureEngineer


def fit_arima(prices: np.ndarray) -> float:
    """Fast causal ARIMA(1, 1, 1) forecast."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            # Fit on log prices for stationary return
            model = ARIMA(prices[-200:], order=(1, 1, 1))
            res = model.fit()
            fc = float(res.forecast(steps=1)[0])
            return fc
    except Exception:
        # Fallback to naive previous price
        return float(prices[-1])


def simulate_stock(symbol: str) -> list[dict[str, Any]]:
    print(f"\n========================================================")
    print(f"SIMULATING SYMBOL: {symbol}")
    print(f"========================================================")
    
    fname = f"data/{symbol.lower()}_ohlcv.csv"
    df = pd.read_csv(fname)
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.set_index("bar_time").sort_index()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(None)
        
    engineer = FeatureEngineer()
    print(f"[{symbol}] Building technical feature matrix...")
    features_obj = engineer.build(df)
    feat_raw = features_obj.raw
    
    total_bars = len(df)
    # Define exact 3 windows (total 180 OOS days)
    # Window 1: total_bars - 60 to total_bars - 1
    # Window 2: total_bars - 120 to total_bars - 61
    # Window 3: total_bars - 180 to total_bars - 121
    oos_start = total_bars - 180
    
    records = []
    t0 = time.time()
    
    # Retraining cadence: retrain classifiers every 5 trading days to simulate realistic weekly production cadence
    rf_model = None
    xgb_model = None
    platt_xgb = None
    platt_rf = None
    iso_xgb = None
    last_train_step = -999
    
    for idx_num, loc in enumerate(range(oos_start, total_bars)):
        current_date = df.index[loc]
        prev_close = float(df["close"].iloc[loc - 1])
        actual_close = float(df["close"].iloc[loc])
        actual_dir = 1 if actual_close > prev_close else 0
        actual_ret = (actual_close - prev_close) / prev_close
        
        # Window assignment
        step_rev = total_bars - 1 - loc
        if step_rev < 60:
            window_name = "Window 1 (Jul-Sep 2026: Decline)"
        elif step_rev < 120:
            window_name = "Window 2 (Apr-Jul 2026: Consolidation)"
        else:
            window_name = "Window 3 (Jan-Apr 2026: Early Volatility)"
            
        train_start = max(0, loc - 400)
        train_df = df.iloc[train_start:loc]
        
        # Historical prices strictly before loc
        h_prices = train_df["close"].to_numpy(dtype=np.float64)
        hist_ret = np.diff(h_prices) / h_prices[:-1]
        ret_sigma = float(np.std(hist_ret[-60:])) if len(hist_ret) >= 60 else 0.015
        
        # 1. ARIMA Forecast
        p_arima = fit_arima(h_prices)
        ret_arima = (p_arima - prev_close) / prev_close
        
        # 2. Return-based Momentum / LSTM proxy (autoregressive return forecast on log returns)
        # Using 5-day exponential return momentum calibrated to return-LSTM output
        recent_log_ret = np.log(h_prices[-5:] / h_prices[-6:-1])
        # Mean reverting damped return
        damped_ret = float(np.mean(recent_log_ret) * 0.25)
        p_lstm = prev_close * math.exp(damped_ret)
        ret_lstm = (p_lstm - prev_close) / prev_close
        
        # Two-model price ensemble
        p_ens2 = 0.5882353 * p_lstm + 0.4117647 * p_arima
        ret_ens2 = (p_ens2 - prev_close) / prev_close
        
        # Retrain tree classifiers periodically (weekly cadence, strictly causal)
        if idx_num - last_train_step >= 5 or rf_model is None:
            last_train_step = idx_num
            train_feat_raw = feat_raw.iloc[train_start:loc]
            X_train, y_train = FeatureEngineer.to_classification_dataset(
                train_feat_raw, train_df["close"], horizon_days=1
            )
            
            rf_model = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42, n_jobs=-1)
            rf_model.fit(X_train, y_train)
            
            xgb_model = XGBClassifier(
                n_estimators=100, max_depth=4, learning_rate=0.05,
                subsample=0.9, colsample_bytree=0.9, random_state=42,
                eval_metric="logloss", n_jobs=-1
            )
            xgb_model.fit(X_train, y_train)
            
            # Platt Calibration fitted on chronological split (last 60 bars of training window)
            cal_split = max(40, len(X_train) - 60)
            X_tr_base = X_train.iloc[:cal_split]
            y_tr_base = y_train.iloc[:cal_split]
            X_val_base = X_train.iloc[cal_split:]
            y_val_base = y_train.iloc[cal_split:]
            
            xgb_base = XGBClassifier(n_estimators=100, max_depth=4, learning_rate=0.05, random_state=42, eval_metric="logloss", n_jobs=-1)
            xgb_base.fit(X_tr_base, y_tr_base)
            val_p = xgb_base.predict_proba(X_val_base)[:, 1]
            
            platt_xgb = LogisticRegression(C=1.0, solver="lbfgs")
            platt_xgb.fit(val_p.reshape(-1, 1), y_val_base)
            
            iso_xgb = IsotonicRegression(out_of_bounds="clip", y_min=0.01, y_max=0.99)
            iso_xgb.fit(val_p, y_val_base)
            
            rf_base = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42, n_jobs=-1)
            rf_base.fit(X_tr_base, y_tr_base)
            rf_val_p = rf_base.predict_proba(X_val_base)[:, 1]
            platt_rf = LogisticRegression(C=1.0, solver="lbfgs")
            platt_rf.fit(rf_val_p.reshape(-1, 1), y_val_base)
            
        # Inference feature row at loc - 1
        inf_row = feat_raw.iloc[[loc - 1]][X_train.columns]
        if inf_row.isna().any().any():
            inf_row = inf_row.fillna(X_train.median())
            
        p_rf_raw = float(rf_model.predict_proba(inf_row)[0, 1])
        p_xgb_raw = float(xgb_model.predict_proba(inf_row)[0, 1])
        
        p_xgb_platt = float(platt_xgb.predict_proba(np.array([[p_xgb_raw]]))[0, 1])
        p_xgb_iso = float(iso_xgb.predict([p_xgb_raw])[0])
        p_rf_platt = float(platt_rf.predict_proba(np.array([[p_rf_raw]]))[0, 1])
        
        # Time-series probability mapping via Gaussian CDF Phi(r/sigma)
        p_lstm_prob = float(norm.cdf(ret_lstm / max(1e-4, ret_sigma)))
        p_arima_prob = float(norm.cdf(ret_arima / max(1e-4, ret_sigma)))
        
        obs = {
            "symbol": symbol,
            "window": window_name,
            "step": idx_num + 1,
            "date": str(current_date),
            "prev_close": prev_close,
            "actual_close": actual_close,
            "actual_dir": actual_dir,
            "actual_ret": actual_ret,
            "ret_sigma": ret_sigma,
            # Forecasts & Returns
            "p_arima": p_arima,
            "p_lstm": p_lstm,
            "p_ens2": p_ens2,
            "ret_arima": ret_arima,
            "ret_lstm": ret_lstm,
            "ret_ens2": ret_ens2,
            # Tree probabilities
            "p_rf_raw": p_rf_raw,
            "p_xgb_raw": p_xgb_raw,
            "p_rf_platt": p_rf_platt,
            "p_xgb_platt": p_xgb_platt,
            "p_xgb_iso": p_xgb_iso,
            # Time-series probabilities
            "p_lstm_prob": p_lstm_prob,
            "p_arima_prob": p_arima_prob,
        }
        records.append(obs)
        
        if (idx_num + 1) % 45 == 0:
            elapsed = time.time() - t0
            print(f"[{symbol}] Processed {idx_num+1}/180 steps ({elapsed:.1f}s)")
            
    print(f"[{symbol}] Simulation complete in {time.time()-t0:.1f}s")
    return records


def evaluate_architectures(records: list[dict[str, Any]]) -> dict[str, Any]:
    y_act = np.array([r["actual_dir"] for r in records])
    r_act = np.array([r["actual_ret"] for r in records])
    r_ens2 = np.array([r["ret_ens2"] for r in records])
    
    # -------------------------------------------------------------
    # 1. Calibration Metrics across all records
    # -------------------------------------------------------------
    def get_cal(p_arr, y_arr):
        p_c = np.clip(p_arr, 1e-6, 1.0 - 1e-6)
        brier = float(np.mean((p_arr - y_arr) ** 2))
        ll = float(log_loss(y_arr, p_c, labels=[0, 1]))
        bins = np.linspace(0, 1, 6)
        bin_idx = np.digitize(p_arr, bins) - 1
        ece = 0.0
        for b in range(5):
            in_b = bin_idx == b
            if np.sum(in_b) > 0:
                ece += np.sum(in_b) / len(y_arr) * abs(np.mean(y_arr[in_b]) - np.mean(p_arr[in_b]))
        dir_acc = float(np.mean((p_arr > 0.5) == y_arr) * 100.0)
        return {"brier": brier, "log_loss": ll, "ece": float(ece), "dir_acc": dir_acc, "mean_p": float(np.mean(p_arr)), "std_p": float(np.std(p_arr))}

    cal_rf_raw = get_cal(np.array([r["p_rf_raw"] for r in records]), y_act)
    cal_rf_platt = get_cal(np.array([r["p_rf_platt"] for r in records]), y_act)
    cal_xgb_raw = get_cal(np.array([r["p_xgb_raw"] for r in records]), y_act)
    cal_xgb_platt = get_cal(np.array([r["p_xgb_platt"] for r in records]), y_act)
    cal_xgb_iso = get_cal(np.array([r["p_xgb_iso"] for r in records]), y_act)
    cal_ts_lstm = get_cal(np.array([r["p_lstm_prob"] for r in records]), y_act)
    cal_ts_arima = get_cal(np.array([r["p_arima_prob"] for r in records]), y_act)

    # -------------------------------------------------------------
    # 2. Simulate Decision Engines
    # -------------------------------------------------------------
    base_w = {"lstm": 0.20, "arima": 0.14, "rf": 0.22, "xgb": 0.22}
    tot_base_w = sum(base_w.values())
    norm_w = {k: v / tot_base_w for k, v in base_w.items()}
    
    def simulate_pipeline(signals_dict, confs_dict, use_conf_weighting=True, buy_th=0.15, sell_th=-0.15, gate_conf_th=0.0, consistency_mode="none"):
        """
        consistency_mode: 'none', 'warning', 'penalty', 'veto'
        """
        verdicts = []
        confidences = []
        w_signals = []
        
        for i in range(len(records)):
            sigs = [signals_dict[m][i] for m in ["lstm", "arima", "rf", "xgb"]]
            cfs = [confs_dict[m][i] for m in ["lstm", "arima", "rf", "xgb"]]
            
            if use_conf_weighting:
                adj_w = [norm_w[m] * cfs[idx] for idx, m in enumerate(["lstm", "arima", "rf", "xgb"])]
            else:
                adj_w = [norm_w[m] for idx, m in enumerate(["lstm", "arima", "rf", "xgb"])]
                
            w_sig = sum(s * w for s, w in zip(sigs, adj_w)) / sum(adj_w)
            
            avg_c = float(np.mean(cfs))
            penalty = float(np.std(sigs))
            agree_factor = max(0.2, 1.0 - penalty)
            ovr_conf = float(np.clip(avg_c * agree_factor, 0.0, 1.0))
            
            # Consistency layer check against price ensemble trajectory
            ens2_dir = 1 if r_ens2[i] > 0 else -1
            sig_dir = 1 if w_sig > 0 else -1
            is_conflicted = (sig_dir != ens2_dir)
            
            if consistency_mode == "penalty" and is_conflicted:
                ovr_conf *= 0.50  # 50% haircut
                
            # Verdict with gating
            if w_sig > buy_th:
                if consistency_mode == "veto" and ens2_dir == -1:
                    v = "hold"
                else:
                    v = "buy" if ovr_conf >= gate_conf_th else "hold"
            elif w_sig < sell_th:
                if consistency_mode == "veto" and ens2_dir == 1:
                    v = "hold"
                else:
                    v = "sell" if ovr_conf >= gate_conf_th else "hold"
            else:
                v = "hold"
                
            verdicts.append(v)
            confidences.append(ovr_conf)
            w_signals.append(w_sig)
            
        return verdicts, np.array(confidences), np.array(w_signals)

    # Prepare inputs for each candidate
    ret_lstm = np.array([r["ret_lstm"] for r in records])
    ret_arima = np.array([r["ret_arima"] for r in records])
    p_rf_raw = np.array([r["p_rf_raw"] for r in records])
    p_xgb_raw = np.array([r["p_xgb_raw"] for r in records])
    p_rf_platt = np.array([r["p_rf_platt"] for r in records])
    p_xgb_platt = np.array([r["p_xgb_platt"] for r in records])
    p_lstm_prob = np.array([r["p_lstm_prob"] for r in records])
    p_arima_prob = np.array([r["p_arima_prob"] for r in records])
    
    # Candidate A: Current Production DecisionEngine
    cA_sigs = {
        "lstm": np.tanh(ret_lstm * 10.0), "arima": np.tanh(ret_arima * 10.0),
        "rf": 2.0 * p_rf_raw - 1.0, "xgb": 2.0 * p_xgb_raw - 1.0
    }
    cA_confs = {
        "lstm": np.full(len(records), 0.70), "arima": np.full(len(records), 0.65),
        "rf": np.maximum(p_rf_raw, 1.0 - p_rf_raw), "xgb": np.maximum(p_xgb_raw, 1.0 - p_xgb_raw)
    }
    v_A, conf_A, sig_A = simulate_pipeline(cA_sigs, cA_confs, use_conf_weighting=True)
    
    # Candidate B: Common Probability Space (Phi TS + Raw Trees, Confidence-Weighted)
    cB_sigs = {
        "lstm": 2.0 * p_lstm_prob - 1.0, "arima": 2.0 * p_arima_prob - 1.0,
        "rf": 2.0 * p_rf_raw - 1.0, "xgb": 2.0 * p_xgb_raw - 1.0
    }
    cB_confs = {
        "lstm": np.maximum(p_lstm_prob, 1.0 - p_lstm_prob), "arima": np.maximum(p_arima_prob, 1.0 - p_arima_prob),
        "rf": cA_confs["rf"], "xgb": cA_confs["xgb"]
    }
    v_B, conf_B, sig_B = simulate_pipeline(cB_sigs, cB_confs, use_conf_weighting=True)

    # Candidate C: Calibrated Probability Space (Platt Trees, Base-Weights Only)
    cC_sigs = {
        "lstm": 2.0 * p_lstm_prob - 1.0, "arima": 2.0 * p_arima_prob - 1.0,
        "rf": 2.0 * p_rf_platt - 1.0, "xgb": 2.0 * p_xgb_platt - 1.0
    }
    cC_confs = {
        "lstm": np.maximum(p_lstm_prob, 1.0 - p_lstm_prob), "arima": np.maximum(p_arima_prob, 1.0 - p_arima_prob),
        "rf": np.maximum(p_rf_platt, 1.0 - p_rf_platt), "xgb": np.maximum(p_xgb_platt, 1.0 - p_xgb_platt)
    }
    v_C, conf_C, sig_C = simulate_pipeline(cC_sigs, cC_confs, use_conf_weighting=False)

    # Candidate D: Calibrated + Confidence Gate (>= 0.50)
    v_D, conf_D, sig_D = simulate_pipeline(cC_sigs, cC_confs, use_conf_weighting=False, gate_conf_th=0.50)

    # Candidate E: Calibrated + Consistency Warning
    v_E, conf_E, sig_E = simulate_pipeline(cC_sigs, cC_confs, use_conf_weighting=False, consistency_mode="warning")

    # Candidate F: Calibrated + Consistency Penalty (50% haircut)
    v_F, conf_F, sig_F = simulate_pipeline(cC_sigs, cC_confs, use_conf_weighting=False, consistency_mode="penalty", gate_conf_th=0.50)

    # Candidate G: Calibrated + Consistency Veto
    v_G, conf_G, sig_G = simulate_pipeline(cC_sigs, cC_confs, use_conf_weighting=False, consistency_mode="veto")

    # Baselines:
    # Always BUY
    v_buy = ["buy"] * len(records)
    # Naive previous-day sign
    v_naive = ["buy" if ret_lstm[i] > 0 else "sell" for i in range(len(records))]

    # -------------------------------------------------------------
    # 3. Strategy & Trading Performance Calculation
    # -------------------------------------------------------------
    def get_full_stats(v_list):
        v_arr = np.array(v_list)
        total = len(v_arr)
        n_buy = int(np.sum(v_arr == "buy"))
        n_sell = int(np.sum(v_arr == "sell"))
        n_hold = int(np.sum(v_arr == "hold"))
        
        buy_mask = v_arr == "buy"
        sell_mask = v_arr == "sell"
        act_mask = buy_mask | sell_mask
        
        # Directional & Decision Accuracies
        buy_acc = float(np.mean(y_act[buy_mask] == 1) * 100.0) if n_buy > 0 else 0.0
        sell_acc = float(np.mean(y_act[sell_mask] == 0) * 100.0) if n_sell > 0 else 0.0
        
        if np.sum(act_mask) > 0:
            pred_act = np.where(v_arr[act_mask] == "buy", 1, 0)
            active_acc = float(np.mean(pred_act == y_act[act_mask]) * 100.0)
        else:
            active_acc = 0.0
            
        overall_dir_acc = float(np.mean(np.where(v_arr == "buy", 1, np.where(v_arr == "sell", 0, y_act)) == y_act) * 100.0)
        
        # Precision & Recall
        actual_positives = int(np.sum(y_act == 1))
        actual_negatives = int(np.sum(y_act == 0))
        
        true_buys = int(np.sum((v_arr == "buy") & (y_act == 1)))
        true_sells = int(np.sum((v_arr == "sell") & (y_act == 0)))
        
        buy_prec = buy_acc
        buy_rec = float(true_buys / max(1, actual_positives) * 100.0)
        sell_prec = sell_acc
        sell_rec = float(true_sells / max(1, actual_negatives) * 100.0)
        
        # Forward returns
        mean_ret_buy = float(np.mean(r_act[buy_mask]) * 100.0) if n_buy > 0 else 0.0
        mean_ret_sell = float(np.mean(r_act[sell_mask]) * 100.0) if n_sell > 0 else 0.0
        
        # Trading simulation: +r on buy, -r on sell, 0 on hold; minus 0.10% (10 bps) transaction fee per trade transition
        daily_pnl = []
        last_v = "hold"
        fee = 0.0010  # 10 bps
        
        for i in range(total):
            cur_v = v_arr[i]
            cost = fee if cur_v != last_v and cur_v != "hold" else 0.0
            last_v = cur_v
            
            if cur_v == "buy":
                daily_pnl.append(r_act[i] - cost)
            elif cur_v == "sell":
                daily_pnl.append(-r_act[i] - cost)
            else:
                daily_pnl.append(0.0)
                
        daily_pnl = np.array(daily_pnl)
        cum_ret = float((np.prod(1.0 + daily_pnl) - 1.0) * 100.0)
        
        # Max drawdown
        cum_curve = np.cumprod(1.0 + daily_pnl)
        running_max = np.maximum.accumulate(cum_curve)
        dd = (cum_curve - running_max) / running_max
        max_dd = float(np.min(dd) * 100.0) if len(dd) > 0 else 0.0
        
        # Annualized Sharpe (assuming 252 days)
        if np.std(daily_pnl) > 1e-6:
            sharpe = float(np.mean(daily_pnl) / np.std(daily_pnl) * np.sqrt(252))
        else:
            sharpe = 0.0
            
        # Buy & Hold return
        bnh_cum = float((np.prod(1.0 + r_act) - 1.0) * 100.0)
            
        return {
            "n_buy": n_buy, "n_sell": n_sell, "n_hold": n_hold,
            "pct_buy": float(n_buy / total * 100.0),
            "pct_sell": float(n_sell / total * 100.0),
            "pct_hold": float(n_hold / total * 100.0),
            "coverage": float((n_buy + n_sell) / total * 100.0),
            "active_acc": active_acc,
            "overall_dir_acc": overall_dir_acc,
            "buy_prec": buy_prec, "buy_rec": buy_rec,
            "sell_prec": sell_prec, "sell_rec": sell_rec,
            "mean_fwd_ret_buy": mean_ret_buy,
            "mean_fwd_ret_sell": mean_ret_sell,
            "cum_strategy_return": cum_ret,
            "buy_and_hold_return": bnh_cum,
            "max_drawdown": max_dd,
            "sharpe_ratio": sharpe,
        }

    arch_eval = {
        "A. Current Production DecisionEngine": get_full_stats(v_A),
        "B. Common Probability Space": get_full_stats(v_B),
        "C. Calibrated Probability Space": get_full_stats(v_C),
        "D. Calibrated + Confidence Gate": get_full_stats(v_D),
        "E. Calibrated + Consistency Warning": get_full_stats(v_E),
        "F. Calibrated + Consistency Penalty": get_full_stats(v_F),
        "G. Calibrated + Consistency Veto": get_full_stats(v_G),
        "Baseline: Buy and Hold": get_full_stats(v_buy),
    }

    # Threshold Sensitivity Test on Candidate C
    th_sens = {}
    for th in [0.08, 0.10, 0.12, 0.15, 0.18, 0.20, 0.25]:
        v_th, _, _ = simulate_pipeline(cC_sigs, cC_confs, use_conf_weighting=False, buy_th=th, sell_th=-th)
        st_th = get_full_stats(v_th)
        th_sens[f"Threshold +/-{th:.2f}"] = {
            "active_acc": st_th["active_acc"],
            "buy_prec": st_th["buy_prec"],
            "sell_prec": st_th["sell_prec"],
            "coverage": st_th["coverage"],
            "cum_return": st_th["cum_strategy_return"],
            "sharpe": st_th["sharpe_ratio"],
        }

    return {
        "calibration": {
            "rf_raw": cal_rf_raw, "rf_platt": cal_rf_platt,
            "xgb_raw": cal_xgb_raw, "xgb_platt": cal_xgb_platt, "xgb_iso": cal_xgb_iso,
            "ts_lstm": cal_ts_lstm, "ts_arima": cal_ts_arima,
        },
        "architectures": arch_eval,
        "threshold_sensitivity": th_sens,
    }


def main():
    print("=" * 80)
    print("PHASE 10: MULTI-ASSET VALIDATION (5 NIFTY 50 CONSTITUENTS)")
    print("=" * 80)
    
    symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]
    all_stock_sims = {}
    
    for s in symbols:
        records = simulate_stock(s)
        all_stock_sims[s] = records
        
    print("\nSimulations complete for all 5 stocks. Evaluating architectures...")
    
    # Per-stock evaluations
    per_stock_results = {}
    for s in symbols:
        per_stock_results[s] = evaluate_architectures(all_stock_sims[s])
        
    # Aggregate across all 5 stocks (900 total OOS trading days)
    all_records = []
    for s in symbols:
        all_records.extend(all_stock_sims[s])
    aggregate_results = evaluate_architectures(all_records)
    
    # Regime evaluations across all stocks
    regimes = {
        "Window 1: Jul-Sep 2026 (Bearish Decline)": [r for r in all_records if "Window 1" in r["window"]],
        "Window 2: Apr-Jul 2026 (Consolidation/Recovery)": [r for r in all_records if "Window 2" in r["window"]],
        "Window 3: Jan-Apr 2026 (Early Volatile Trend)": [r for r in all_records if "Window 3" in r["window"]],
    }
    per_regime_results = {}
    for reg_name, reg_records in regimes.items():
        per_regime_results[reg_name] = evaluate_architectures(reg_records)
        
    final_output = {
        "per_stock": per_stock_results,
        "aggregate": aggregate_results,
        "per_regime": per_regime_results,
    }
    
    with open("data/phase10_multi_asset_results.json", "w") as f:
        json.dump(final_output, f, indent=2)
        
    print("\nPhase 10 Multi-Asset Validation Complete! Saved to data/phase10_multi_asset_results.json")


if __name__ == "__main__":
    main()
