"""
Phase 14 — Leak-Free Calibration Pipeline & Verification Script
Implements causal walk-forward OOF calibration for RF and XGB across all 5 assets.
Distinguishes:
1. Final production model (trained on full historical data)
2. Out-of-fold predictions from expanding chronological walk-forward folds
3. Calibrator fitted strictly on out-of-fold predictions
4. Holdout evaluation on completely unseen test fold
"""
import os
import math
import pickle
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, accuracy_score

from src.infrastructure.ml.features.engineer import FeatureEngineer

SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]

def compute_ece(probs, labels, n_bins=10):
    bin_boundaries = np.linspace(0, 1, n_bins + 1)
    ece = 0.0
    total_samples = len(probs)
    for i in range(n_bins):
        bin_lower = bin_boundaries[i]
        bin_upper = bin_boundaries[i + 1]
        in_bin = (probs >= bin_lower) & (probs < bin_upper) if i < n_bins - 1 else (probs >= bin_lower) & (probs <= bin_upper)
        n_in_bin = np.sum(in_bin)
        if n_in_bin > 0:
            bin_acc = np.mean(labels[in_bin])
            bin_conf = np.mean(probs[in_bin])
            ece += (n_in_bin / total_samples) * abs(bin_acc - bin_conf)
    return float(ece)

def run_leak_free_pipeline(symbol: str):
    csv_path = f"data/{symbol.lower()}_ohlcv.csv"
    if not os.path.exists(csv_path):
        print(f"File not found: {csv_path}")
        return None

    df = pd.read_csv(csv_path)
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.set_index("bar_time").sort_index()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(None)

    eng = FeatureEngineer()
    feat = eng.build(df).raw
    X, y = FeatureEngineer.to_classification_dataset(feat, df["close"], horizon_days=1)
    feature_names = tuple(str(c) for c in X.columns)
    N = len(X)
    
    # Define expanding chronological folds
    # N ~ 478. Initial train: 240 bars.
    # Fold 1: train [0, 240), val [240, 300)
    # Fold 2: train [0, 300), val [300, 360)
    # Fold 3: train [0, 360), val [360, 420)
    # Fold 4 (Holdout evaluation): train [0, 420), val [420, N)
    fold_splits = [
        (240, 300),
        (300, 360),
        (360, 420),
        (420, N),
    ]

    fold_audit = []
    oof_rf_probs = []
    oof_xgb_probs = []
    oof_targets = []
    
    holdout_rf_probs = []
    holdout_xgb_probs = []
    holdout_targets = []

    print(f"\n=======================================================")
    print(f"SYMBOL: {symbol} (Supervised rows: {N})")
    print(f"=======================================================")
    
    for fold_idx, (val_start, val_end) in enumerate(fold_splits, start=1):
        X_train_f = X.iloc[:val_start]
        y_train_f = y.iloc[:val_start]
        X_val_f = X.iloc[val_start:val_end]
        y_val_f = y.iloc[val_start:val_end]

        train_start_dt = str(X_train_f.index[0].date())
        train_end_dt = str(X_train_f.index[-1].date())
        val_start_dt = str(X_val_f.index[0].date())
        val_end_dt = str(X_val_f.index[-1].date())

        # Strict temporal verification
        is_leakage = X_train_f.index[-1] >= X_val_f.index[0]
        
        fold_audit.append({
            "symbol": symbol,
            "fold": fold_idx,
            "train_start": train_start_dt,
            "train_end": train_end_dt,
            "val_start": val_start_dt,
            "val_end": val_end_dt,
            "train_rows": len(X_train_f),
            "val_rows": len(X_val_f),
            "leakage": "YES" if is_leakage else "NO",
        })
        
        if is_leakage:
            raise RuntimeError(f"TEMPORAL LEAKAGE DETECTED in {symbol} Fold {fold_idx}!")

        # Train fold RF
        rf_f = RandomForestClassifier(
            n_estimators=300, max_depth=8, min_samples_leaf=2,
            random_state=42, n_jobs=-1, class_weight="balanced_subsample"
        )
        rf_f.fit(X_train_f, y_train_f)
        p_rf = rf_f.predict_proba(X_val_f)[:, 1]

        # Train fold XGB
        xgb_f = XGBClassifier(
            n_estimators=100, max_depth=6, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8, eval_metric="logloss",
            random_state=42, n_jobs=-1
        )
        xgb_f.fit(X_train_f, y_train_f)
        p_xgb = xgb_f.predict_proba(X_val_f)[:, 1]

        if fold_idx < 4:
            # Folds 1, 2, 3: Calibration pool
            oof_rf_probs.extend(p_rf)
            oof_xgb_probs.extend(p_xgb)
            oof_targets.extend(y_val_f.to_numpy())
        else:
            # Fold 4: Pure unseen holdout evaluation set
            holdout_rf_probs.extend(p_rf)
            holdout_xgb_probs.extend(p_xgb)
            holdout_targets.extend(y_val_f.to_numpy())

    oof_rf_probs = np.asarray(oof_rf_probs, dtype=np.float64)
    oof_xgb_probs = np.asarray(oof_xgb_probs, dtype=np.float64)
    oof_targets = np.asarray(oof_targets, dtype=int)

    holdout_rf_probs = np.asarray(holdout_rf_probs, dtype=np.float64)
    holdout_xgb_probs = np.asarray(holdout_xgb_probs, dtype=np.float64)
    holdout_targets = np.asarray(holdout_targets, dtype=int)

    # Fit LogisticRegression(C=1.0, solver="lbfgs") on Folds 1-3 (180 OOF observations)
    calibrator_rf_eval = LogisticRegression(C=1.0, solver="lbfgs")
    calibrator_rf_eval.fit(oof_rf_probs.reshape(-1, 1), oof_targets)

    calibrator_xgb_eval = LogisticRegression(C=1.0, solver="lbfgs")
    calibrator_xgb_eval.fit(oof_xgb_probs.reshape(-1, 1), oof_targets)

    # Evaluate on pure unseen Holdout Fold 4 (Jul-Sep 2026)
    rf_holdout_cal = calibrator_rf_eval.predict_proba(holdout_rf_probs.reshape(-1, 1))[:, 1]
    xgb_holdout_cal = calibrator_xgb_eval.predict_proba(holdout_xgb_probs.reshape(-1, 1))[:, 1]

    # Metrics on unseen holdout
    rf_metrics_raw = {
        "brier": float(brier_score_loss(holdout_targets, holdout_rf_probs)),
        "log_loss": float(log_loss(holdout_targets, holdout_rf_probs)),
        "ece": compute_ece(holdout_rf_probs, holdout_targets),
        "acc": float(accuracy_score(holdout_targets, (holdout_rf_probs >= 0.5).astype(int))),
        "mean_p": float(np.mean(holdout_rf_probs)),
        "std_p": float(np.std(holdout_rf_probs)),
    }
    rf_metrics_cal = {
        "brier": float(brier_score_loss(holdout_targets, rf_holdout_cal)),
        "log_loss": float(log_loss(holdout_targets, rf_holdout_cal)),
        "ece": compute_ece(rf_holdout_cal, holdout_targets),
        "acc": float(accuracy_score(holdout_targets, (rf_holdout_cal >= 0.5).astype(int))),
        "mean_p": float(np.mean(rf_holdout_cal)),
        "std_p": float(np.std(rf_holdout_cal)),
    }
    xgb_metrics_raw = {
        "brier": float(brier_score_loss(holdout_targets, holdout_xgb_probs)),
        "log_loss": float(log_loss(holdout_targets, holdout_xgb_probs)),
        "ece": compute_ece(holdout_xgb_probs, holdout_targets),
        "acc": float(accuracy_score(holdout_targets, (holdout_xgb_probs >= 0.5).astype(int))),
        "mean_p": float(np.mean(holdout_xgb_probs)),
        "std_p": float(np.std(holdout_xgb_probs)),
    }
    xgb_metrics_cal = {
        "brier": float(brier_score_loss(holdout_targets, xgb_holdout_cal)),
        "log_loss": float(log_loss(holdout_targets, xgb_holdout_cal)),
        "ece": compute_ece(xgb_holdout_cal, holdout_targets),
        "acc": float(accuracy_score(holdout_targets, (xgb_holdout_cal >= 0.5).astype(int))),
        "mean_p": float(np.mean(xgb_holdout_cal)),
        "std_p": float(np.std(xgb_holdout_cal)),
    }

    # Now fit the full OOF calibrator across all 4 folds (238 OOF observations) for production
    full_oof_rf = np.concatenate([oof_rf_probs, holdout_rf_probs])
    full_oof_xgb = np.concatenate([oof_xgb_probs, holdout_xgb_probs])
    full_oof_y = np.concatenate([oof_targets, holdout_targets])

    calibrator_rf_prod = LogisticRegression(C=1.0, solver="lbfgs")
    calibrator_rf_prod.fit(full_oof_rf.reshape(-1, 1), full_oof_y)

    calibrator_xgb_prod = LogisticRegression(C=1.0, solver="lbfgs")
    calibrator_xgb_prod.fit(full_oof_xgb.reshape(-1, 1), full_oof_y)

    # Train final full-history production models on 100% of data
    final_rf = RandomForestClassifier(
        n_estimators=300, max_depth=8, min_samples_leaf=2,
        random_state=42, n_jobs=-1, class_weight="balanced_subsample"
    )
    final_rf.fit(X, y)

    final_xgb = XGBClassifier(
        n_estimators=100, max_depth=6, learning_rate=0.05,
        subsample=0.8, colsample_bytree=0.8, eval_metric="logloss",
        random_state=42, n_jobs=-1
    )
    final_xgb.fit(X, y)

    print("Fold Audit Table:")
    for fa in fold_audit:
        print(f"  Fold {fa['fold']}: Train {fa['train_start']}->{fa['train_end']} ({fa['train_rows']}) | Val {fa['val_start']}->{fa['val_end']} ({fa['val_rows']}) | Leakage: {fa['leakage']}")

    print("\nHoldout (Unseen Jul-Sep 2026) Results:")
    print(f"  RF Raw   : Brier={rf_metrics_raw['brier']:.4f} LogLoss={rf_metrics_raw['log_loss']:.4f} ECE={rf_metrics_raw['ece']:.4f} Acc={rf_metrics_raw['acc']:.2%}")
    print(f"  RF Calib : Brier={rf_metrics_cal['brier']:.4f} LogLoss={rf_metrics_cal['log_loss']:.4f} ECE={rf_metrics_cal['ece']:.4f} Acc={rf_metrics_cal['acc']:.2%}")
    print(f"  XGB Raw  : Brier={xgb_metrics_raw['brier']:.4f} LogLoss={xgb_metrics_raw['log_loss']:.4f} ECE={xgb_metrics_raw['ece']:.4f} Acc={xgb_metrics_raw['acc']:.2%}")
    print(f"  XGB Calib: Brier={xgb_metrics_cal['brier']:.4f} LogLoss={xgb_metrics_cal['log_loss']:.4f} ECE={xgb_metrics_cal['ece']:.4f} Acc={xgb_metrics_cal['acc']:.2%}")

    print(f"\nFinal Production Calibrators (Fitted on {len(full_oof_y)} 100% Out-of-Fold Observations):")
    print(f"  RF  Calibrator: coef={calibrator_rf_prod.coef_[0][0]:.6f}, intercept={calibrator_rf_prod.intercept_[0]:.6f}")
    print(f"  XGB Calibrator: coef={calibrator_xgb_prod.coef_[0][0]:.6f}, intercept={calibrator_xgb_prod.intercept_[0]:.6f}")

    return {
        "symbol": symbol,
        "fold_audit": fold_audit,
        "rf_metrics_raw": rf_metrics_raw,
        "rf_metrics_cal": rf_metrics_cal,
        "xgb_metrics_raw": xgb_metrics_raw,
        "xgb_metrics_cal": xgb_metrics_cal,
        "rf_cal_prod_coef": float(calibrator_rf_prod.coef_[0][0]),
        "rf_cal_prod_intercept": float(calibrator_rf_prod.intercept_[0]),
        "xgb_cal_prod_coef": float(calibrator_xgb_prod.coef_[0][0]),
        "xgb_cal_prod_intercept": float(calibrator_xgb_prod.intercept_[0]),
        "full_oof_count": len(full_oof_y),
    }

if __name__ == "__main__":
    results = {}
    for s in SYMBOLS:
        results[s] = run_leak_free_pipeline(s)
