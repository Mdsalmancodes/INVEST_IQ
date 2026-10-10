"""
Phase 9 Forensic Audit & Experimental Design:
Signal Calibration, Representation & Decision Engine Evaluation
Across 180 Out-of-Sample Historical Trading Days (3 Regimes)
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

from src.infrastructure.ml.features.engineer import FeatureEngineer


def calc_classification_metrics(actual: np.ndarray, pred_probs: np.ndarray) -> dict[str, float]:
    """Calculate Brier score, log loss, and ECE for binary probabilities."""
    mask = ~np.isnan(actual) & ~np.isnan(pred_probs)
    act = actual[mask].astype(int)
    pr = np.clip(pred_probs[mask], 1e-6, 1.0 - 1e-6)
    
    if len(act) == 0:
        return {}
    
    brier = float(np.mean((pr - act) ** 2))
    ll = float(log_loss(act, pr, labels=[0, 1]))
    
    # Expected Calibration Error (5 equal bins)
    bins = np.linspace(0, 1, 6)
    bin_indices = np.digitize(pr, bins) - 1
    ece = 0.0
    for b in range(5):
        in_bin = bin_indices == b
        if np.sum(in_bin) > 0:
            bin_acc = np.mean(act[in_bin])
            bin_conf = np.mean(pr[in_bin])
            ece += np.sum(in_bin) / len(act) * abs(bin_acc - bin_conf)
            
    # Directional accuracy when thresholded at 0.5
    pred_dir = (pr > 0.5).astype(int)
    acc = float(np.mean(pred_dir == act) * 100.0)
    
    return {
        "brier": brier,
        "log_loss": ll,
        "ece": float(ece),
        "accuracy": acc,
        "mean_p": float(np.mean(pr)),
        "std_p": float(np.std(pr)),
    }


def main():
    print("=" * 80)
    print("PHASE 9: SIGNAL CALIBRATION & DECISION ENGINE EXPERIMENTAL EVALUATION")
    print("=" * 80)
    
    # 1. Load data
    df = pd.read_csv("data/reliance_ohlcv.csv")
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.set_index("bar_time").sort_index()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(None)
        
    with open("data/phase6_multi_window_results.json") as f:
        phase6_results = json.load(f)
        
    engineer = FeatureEngineer()
    
    # Build complete feature matrix once on entire dataset (indicators strictly causal)
    print("Building feature matrix for entire history...")
    features_obj = engineer.build(df)
    feat_raw = features_obj.raw
    
    # We will iterate across all 3 windows and 180 points
    # For each point, compute RF and XGBoost predictions using ONLY historical data before that date
    all_eval_records = []
    
    print("\n--- Running Walk-Forward Classification & Signal Generation (180 Steps) ---")
    t0 = time.time()
    
    total_steps = sum(len(phase6_results[k]) for k in phase6_results)
    current_step = 0
    
    for window_name, window_records in phase6_results.items():
        print(f"\nProcessing {window_name} ({len(window_records)} steps)...")
        
        for r in window_records:
            current_step += 1
            test_date_str = r["date"]
            test_date = pd.to_datetime(test_date_str).tz_localize(None) if pd.to_datetime(test_date_str).tzinfo else pd.to_datetime(test_date_str)
            
            # Historical slice up to test_date (strictly before test_date)
            # Find integer loc of test_date in df
            loc = df.index.get_loc(test_date)
            prev_close = float(df["close"].iloc[loc - 1])
            actual_close = float(df["close"].iloc[loc])
            actual_direction = 1 if actual_close > prev_close else 0
            actual_return = (actual_close - prev_close) / prev_close
            
            # Training window: 400 bars ending at loc - 1
            train_start = max(0, loc - 400)
            train_end = loc  # exclusive of loc
            
            train_df = df.iloc[train_start:train_end]
            train_feat_raw = feat_raw.iloc[train_start:train_end]
            
            # Build classification training dataset
            X_train, y_train = FeatureEngineer.to_classification_dataset(
                train_feat_raw, train_df["close"], horizon_days=1
            )
            
            # Feature row for inference at t - 1 (predicting t)
            # Ensure we use feature names from X_train
            inference_row = feat_raw.iloc[[loc - 1]][X_train.columns]
            
            # Fill any NaNs in inference row with training column medians
            if inference_row.isna().any().any():
                inference_row = inference_row.fillna(X_train.median())
                
            # Train RF
            rf = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42, n_jobs=-1)
            rf.fit(X_train, y_train)
            rf_prob = float(rf.predict_proba(inference_row)[0, 1])
            
            # Train XGBoost
            xgb = XGBClassifier(
                n_estimators=100, max_depth=4, learning_rate=0.05,
                subsample=0.9, colsample_bytree=0.9, random_state=42,
                eval_metric="logloss", n_jobs=-1
            )
            xgb.fit(X_train, y_train)
            xgb_prob = float(xgb.predict_proba(inference_row)[0, 1])
            
            # Fit chronological Platt Scaling (logistic calibration) on out-of-fold or training CV
            # We use 3-fold chronological split on X_train to get training probs, then fit sigmoid
            # Fast approximation: fit on X_train decision function / log-odds
            # To avoid overfit: train calibration on last 100 rows of training set using model trained on earlier rows
            cal_split = max(50, len(X_train) - 60)
            X_tr_base = X_train.iloc[:cal_split]
            y_tr_base = y_train.iloc[:cal_split]
            X_val_base = X_train.iloc[cal_split:]
            y_val_base = y_train.iloc[cal_split:]
            
            xgb_base = XGBClassifier(n_estimators=100, max_depth=4, learning_rate=0.05, random_state=42, eval_metric="logloss", n_jobs=-1)
            xgb_base.fit(X_tr_base, y_tr_base)
            val_probs = xgb_base.predict_proba(X_val_base)[:, 1]
            
            # Platt scaler on validation probabilities
            platt = LogisticRegression(C=1.0, solver="lbfgs")
            platt.fit(val_probs.reshape(-1, 1), y_val_base)
            xgb_prob_cal_platt = float(platt.predict_proba(np.array([[xgb_prob]]))[0, 1])
            
            # Isotonic on validation
            iso = IsotonicRegression(out_of_bounds="clip", y_min=0.01, y_max=0.99)
            iso.fit(val_probs, y_val_base)
            xgb_prob_cal_iso = float(iso.predict([xgb_prob])[0])
            
            # RF calibration
            rf_base = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42, n_jobs=-1)
            rf_base.fit(X_tr_base, y_tr_base)
            rf_val_probs = rf_base.predict_proba(X_val_base)[:, 1]
            platt_rf = LogisticRegression(C=1.0, solver="lbfgs")
            platt_rf.fit(rf_val_probs.reshape(-1, 1), y_val_base)
            rf_prob_cal_platt = float(platt_rf.predict_proba(np.array([[rf_prob]]))[0, 1])
            
            # Historical return statistics on training set (for Gaussian return mapping)
            hist_daily_returns = (train_df["close"].pct_change().dropna()).to_numpy()
            ret_sigma = float(np.std(hist_daily_returns)) if len(hist_daily_returns) > 10 else 0.015
            
            # Forecast values from Phase 6 cache
            p_arima = r["arima_1d"]
            p_lstm = r["lstm_1d"]
            p_ens2 = r["ens2_renorm_1d"]
            
            ret_arima = (p_arima - prev_close) / prev_close
            ret_lstm = (p_lstm - prev_close) / prev_close
            ret_ens2 = (p_ens2 - prev_close) / prev_close
            
            # Store full observation
            obs = {
                "window": window_name,
                "step": r["step"],
                "date": str(test_date),
                "prev_close": prev_close,
                "actual_close": actual_close,
                "actual_direction": actual_direction,
                "actual_return": actual_return,
                "ret_sigma": ret_sigma,
                # Forecasts
                "p_arima": p_arima,
                "p_lstm": p_lstm,
                "p_ens2": p_ens2,
                "ret_arima": ret_arima,
                "ret_lstm": ret_lstm,
                "ret_ens2": ret_ens2,
                # Raw tree probabilities
                "rf_prob": rf_prob,
                "xgb_prob": xgb_prob,
                # Calibrated tree probabilities
                "xgb_prob_platt": xgb_prob_cal_platt,
                "xgb_prob_iso": xgb_prob_cal_iso,
                "rf_prob_platt": rf_prob_cal_platt,
            }
            all_eval_records.append(obs)
            
            if current_step % 20 == 0 or current_step == total_steps:
                elapsed = time.time() - t0
                print(f"Completed {current_step}/{total_steps} steps ({elapsed:.1f}s)")
                
    # Save raw simulation output
    with open("data/phase9_raw_simulation.json", "w") as f:
        json.dump(all_eval_records, f, indent=2)
        
    print(f"\nAll 180 steps simulated and saved to data/phase9_raw_simulation.json!")


if __name__ == "__main__":
    main()
