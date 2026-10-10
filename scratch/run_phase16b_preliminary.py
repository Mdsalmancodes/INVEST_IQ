"""
Phase 16B Preliminary Analysis Script.
Investigate negative slopes, fold-by-fold stability, non-negative Platt, and base rates.
"""

import math
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, accuracy_score, brier_score_loss, log_loss
from scipy.optimize import minimize

from src.infrastructure.ml.features.engineer import FeatureEngineer

SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]

def fit_non_negative_platt(p_raw: np.ndarray, y: np.ndarray):
    """
    Fit logistic regression P = 1 / (1 + exp(-(w * p + b))) subject to w >= 0.
    """
    p_raw = np.asarray(p_raw, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    
    # Loss: negative log-likelihood with L2 regularization (C=1.0)
    def nll(params):
        w, b = params
        z = np.clip(w * p_raw + b, -30.0, 30.0)
        p_cal = 1.0 / (1.0 + np.exp(-z))
        eps = 1e-12
        p_cal = np.clip(p_cal, eps, 1.0 - eps)
        loss = -np.sum(y * np.log(p_cal) + (1.0 - y) * np.log(1.0 - p_cal))
        reg = 0.5 * (w ** 2)  # C=1.0
        return loss + reg

    res = minimize(nll, x0=[0.5, 0.0], bounds=[(0.0, None), (None, None)], method="L-BFGS-B")
    w_opt, b_opt = float(res.x[0]), float(res.x[1])
    return w_opt, b_opt

print("=" * 80)
print("PHASE 16B PRELIMINARY AUDIT")
print("=" * 80)

for symbol in SYMBOLS:
    csv_path = f"data/{symbol.lower()}_ohlcv.csv"
    df = pd.read_csv(csv_path)
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.set_index("bar_time").sort_index()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(None)

    eng = FeatureEngineer()
    feat = eng.build(df).raw
    X, y = FeatureEngineer.to_classification_dataset(feat, df["close"], horizon_days=1)
    N = len(X)
    fold_splits = [(240, 300), (300, 360), (360, 420), (420, N)]
    
    uncond_base_rate = float(np.mean(y))
    print(f"\nAsset: {symbol} (Total Bars: {N}, Unconditional Up-Day Base Rate: {uncond_base_rate:.4f})")
    
    for mod_name, clf_class, kwargs in [
        ("RF", RandomForestClassifier, dict(n_estimators=300, max_depth=8, min_samples_leaf=2, random_state=42, n_jobs=-1, class_weight="balanced_subsample")),
        ("XGB", XGBClassifier, dict(n_estimators=100, max_depth=6, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8, eval_metric="logloss", random_state=42, n_jobs=-1)),
    ]:
        print(f"  --- Model: {mod_name} ---")
        fold_probs = []
        fold_targets = []
        
        for f_idx, (v_start, v_end) in enumerate(fold_splits, start=1):
            X_tr, y_tr = X.iloc[:v_start], y.iloc[:v_start]
            X_va, y_va = X.iloc[v_start:v_end], y.iloc[v_start:v_end]
            
            model = clf_class(**kwargs)
            model.fit(X_tr, y_tr)
            p_va = model.predict_proba(X_va)[:, 1]
            
            y_va_np = y_va.to_numpy()
            fold_probs.append(p_va)
            fold_targets.append(y_va_np)
            
            auc_f = roc_auc_score(y_va_np, p_va) if len(np.unique(y_va_np)) > 1 else None
            acc_f = accuracy_score(y_va_np, (p_va >= 0.5).astype(int))
            
            # Single fold slope
            lr = LogisticRegression(C=1.0, solver="lbfgs")
            lr.fit(p_va.reshape(-1, 1), y_va_np)
            w_f = float(lr.coef_[0][0])
            b_f = float(lr.intercept_[0])
            
            auc_str = f"{auc_f:.4f}" if auc_f is not None else "N/A"
            print(f"    Fold {f_idx} (N={len(p_va)}): Raw AUC={auc_str}, Acc={acc_f:.4f}, Fit Slope w={w_f:+.4f}, b={b_f:+.4f}, BaseRate={np.mean(y_va_np):.4f}")
            
        # Pooled Folds 1-3
        p_13 = np.concatenate(fold_probs[:3])
        y_13 = np.concatenate(fold_targets[:3])
        p_4 = fold_probs[3]
        y_4 = fold_targets[3]
        
        # Unconstrained Platt on Folds 1-3
        lr_unconstrained = LogisticRegression(C=1.0, solver="lbfgs")
        lr_unconstrained.fit(p_13.reshape(-1, 1), y_13)
        w_unc = float(lr_unconstrained.coef_[0][0])
        b_unc = float(lr_unconstrained.intercept_[0])
        
        # Non-negative Platt on Folds 1-3
        w_nn, b_nn = fit_non_negative_platt(p_13, y_13)
        
        # Holdout Fold 4 evaluation
        p_eval_unc = lr_unconstrained.predict_proba(p_4.reshape(-1, 1))[:, 1]
        p_eval_nn = 1.0 / (1.0 + np.exp(-(w_nn * p_4 + b_nn)))
        p_eval_baserate = np.full_like(p_4, np.mean(y_13))
        
        brier_unc = brier_score_loss(y_4, p_eval_unc)
        brier_nn = brier_score_loss(y_4, p_eval_nn)
        brier_br = brier_score_loss(y_4, p_eval_baserate)
        
        auc_unc = roc_auc_score(y_4, p_eval_unc) if len(np.unique(y_4)) > 1 else None
        auc_nn = roc_auc_score(y_4, p_eval_nn) if len(np.unique(y_4)) > 1 else None
        
        print(f"    --> Folds 1-3 Unconstrained Platt: w={w_unc:+.4f}, b={b_unc:+.4f} | Holdout Brier={brier_unc:.4f}, AUC={auc_unc:.4f}")
        print(f"    --> Folds 1-3 Non-Negative Platt:  w={w_nn:+.4f}, b={b_nn:+.4f} | Holdout Brier={brier_nn:.4f}, AUC={auc_nn:.4f}")
        print(f"    --> Base-Rate Constant (p={np.mean(y_13):.4f}):                  | Holdout Brier={brier_br:.4f}")
