import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, accuracy_score
import json

from src.infrastructure.ml.features.engineer import FeatureEngineer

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

with open("data/phase14_remediation_summary.json") as f:
    summary = json.load(f)

for symbol in ["RELIANCE.NS", "TCS.NS"]:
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
    
    oof_rf, oof_xgb, oof_y = [], [], []
    holdout_rf, holdout_xgb, holdout_y = [], [], []

    for fold_idx, (val_start, val_end) in enumerate(fold_splits, start=1):
        X_train_f, y_train_f = X.iloc[:val_start], y.iloc[:val_start]
        X_val_f, y_val_f = X.iloc[val_start:val_end], y.iloc[val_start:val_end]

        rf_f = RandomForestClassifier(
            n_estimators=300, max_depth=8, min_samples_leaf=2,
            random_state=42, n_jobs=-1, class_weight="balanced_subsample"
        )
        rf_f.fit(X_train_f, y_train_f)
        p_rf = rf_f.predict_proba(X_val_f)[:, 1]

        xgb_f = XGBClassifier(
            n_estimators=100, max_depth=6, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8, eval_metric="logloss",
            random_state=42, n_jobs=-1
        )
        xgb_f.fit(X_train_f, y_train_f)
        p_xgb = xgb_f.predict_proba(X_val_f)[:, 1]

        if fold_idx < 4:
            oof_rf.extend(p_rf)
            oof_xgb.extend(p_xgb)
            oof_y.extend(y_val_f.to_numpy())
        else:
            holdout_rf.extend(p_rf)
            holdout_xgb.extend(p_xgb)
            holdout_y.extend(y_val_f.to_numpy())

    cal_eval_rf = LogisticRegression(C=1.0, solver="lbfgs")
    cal_eval_rf.fit(np.asarray(oof_rf).reshape(-1, 1), np.asarray(oof_y))
    h_rf_cal = cal_eval_rf.predict_proba(np.asarray(holdout_rf).reshape(-1, 1))[:, 1]

    expected_mean = summary[symbol]["holdout_rf_cal"]["mean_p"]
    computed_mean = float(np.mean(h_rf_cal))
    print(f"{symbol}: expected holdout RF cal mean={expected_mean:.6f}, computed={computed_mean:.6f}, diff={abs(expected_mean - computed_mean):.2e}")
