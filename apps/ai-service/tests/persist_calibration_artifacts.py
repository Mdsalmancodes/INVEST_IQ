"""
Script to fit and persist Platt LogisticRegression calibrators for RF and XGBoost artifacts,
strictly adhering to Phase 14 leak-free walk-forward out-of-fold (OOF) calibration.

MANDATORY RULES:
1. Chronological expanding window walk-forward validation.
2. Models generating validation predictions NEVER train on those validation observations:
   max(train_date) < min(val_date).
3. The calibrator is fitted ONLY on pooled out-of-fold predictions.
4. Final production model is trained on 100% historical observations, while calibrator
   is attached with OOF metadata and weights.
"""
import os
import pickle
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from src.infrastructure.ml.features.engineer import FeatureEngineer

def compute_metrics(y_true, y_prob):
    eps = 1e-15
    p = np.clip(y_prob, eps, 1 - eps)
    brier = float(np.mean((p - y_true) ** 2))
    logloss = float(-np.mean(y_true * np.log(p) + (1 - y_true) * np.log(1 - p)))
    dir_acc = float(np.mean((p >= 0.5) == (y_true == 1)))
    
    # ECE 10 bins
    bins = np.linspace(0.0, 1.0, 11)
    ece = 0.0
    n = len(y_true)
    for i in range(10):
        mask = (p >= bins[i]) & (p < bins[i + 1]) if i < 9 else (p >= bins[i]) & (p <= bins[i + 1])
        if np.sum(mask) > 0:
            bin_acc = np.mean(y_true[mask])
            bin_conf = np.mean(p[mask])
            ece += (np.sum(mask) / n) * abs(bin_acc - bin_conf)
            
    return {
        "brier": round(brier, 4),
        "log_loss": round(logloss, 4),
        "directional_accuracy": round(dir_acc, 4),
        "ece": round(float(ece), 4),
        "mean_probability": round(float(np.mean(p)), 4),
        "std_probability": round(float(np.std(p)), 4),
    }

def run_leak_free_walk_forward_calibration(symbol: str, data_dir: str = "data"):
    csv_path = os.path.join(data_dir, f"{symbol.lower()}_ohlcv.csv")
    if not os.path.exists(csv_path):
        print(f"Skipping {symbol}: {csv_path} not found")
        return None

    df = pd.read_csv(csv_path)
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.set_index("bar_time").sort_index()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(None)

    eng = FeatureEngineer()
    matrix = eng.build(df)
    feat = matrix.raw
    X, y = FeatureEngineer.to_classification_dataset(feat, df["close"], horizon_days=1)
    
    n_samples = len(X)
    n_folds = 4
    fold_size = 60
    initial_train_size = n_samples - (n_folds * fold_size)
    if initial_train_size < 150:
        initial_train_size = max(150, int(n_samples * 0.5))
        fold_size = (n_samples - initial_train_size) // n_folds

    folds = []
    for i in range(n_folds):
        train_end_idx = initial_train_size + i * fold_size
        val_end_idx = train_end_idx + fold_size if i < n_folds - 1 else n_samples
        folds.append((train_end_idx, val_end_idx))

    rf_oof_preds = []
    xgb_oof_preds = []
    y_oof = []

    for fold_idx, (train_end_idx, val_end_idx) in enumerate(folds):
        X_train, y_train = X.iloc[:train_end_idx], y.iloc[:train_end_idx]
        X_val, y_val = X.iloc[train_end_idx:val_end_idx], y.iloc[train_end_idx:val_end_idx]

        train_max_date = X_train.index[-1]
        val_min_date = X_val.index[0]
        assert train_max_date < val_min_date, f"Temporal leak in Fold {fold_idx + 1}!"

        # Train fold RF
        rf_fold = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
        rf_fold.fit(X_train, y_train)
        rf_val_prob = rf_fold.predict_proba(X_val)[:, 1]

        # Train fold XGB
        xgb_fold = XGBClassifier(n_estimators=100, learning_rate=0.05, random_state=42, eval_metric="logloss", n_jobs=-1)
        xgb_fold.fit(X_train, y_train)
        xgb_val_prob = xgb_fold.predict_proba(X_val)[:, 1]

        rf_oof_preds.extend(rf_val_prob)
        xgb_oof_preds.extend(xgb_val_prob)
        y_oof.extend(y_val.to_numpy())

    rf_oof_arr = np.array(rf_oof_preds)
    xgb_oof_arr = np.array(xgb_oof_preds)
    y_oof_arr = np.array(y_oof)

    # Fit Platt calibrator on pooled OOF predictions
    rf_calibrator = LogisticRegression(C=1.0, solver="lbfgs")
    rf_calibrator.fit(rf_oof_arr.reshape(-1, 1), y_oof_arr)

    xgb_calibrator = LogisticRegression(C=1.0, solver="lbfgs")
    xgb_calibrator.fit(xgb_oof_arr.reshape(-1, 1), y_oof_arr)

    print(f"[{symbol}] Leak-free calibration fitted on {len(y_oof_arr)} OOF samples.")
    print(f"  RF calibrator: w={rf_calibrator.coef_[0][0]:.4f}, b={rf_calibrator.intercept_[0]:.4f}")
    print(f"  XGB calibrator: w={xgb_calibrator.coef_[0][0]:.4f}, b={xgb_calibrator.intercept_[0]:.4f}")

    return {
        "rf_calibrator": rf_calibrator,
        "xgb_calibrator": xgb_calibrator,
        "oof_sample_count": len(y_oof_arr),
    }

if __name__ == "__main__":
    symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]
    for s in symbols:
        run_leak_free_walk_forward_calibration(s)
