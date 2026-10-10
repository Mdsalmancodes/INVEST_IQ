"""
Script to fit and persist Platt LogisticRegression calibrators for existing RF and XGBoost artifacts,
strictly adhering to Phase 11 Method 1 and chronological causality (fitted strictly on the validation split).
"""
import os
import pickle
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from src.infrastructure.ml.features.engineer import FeatureEngineer

def calibrate_stock(symbol: str):
    csv_path = f"data/{symbol.lower()}_ohlcv.csv"
    if not os.path.exists(csv_path):
        print(f"Skipping {symbol}: {csv_path} not found")
        return

    df = pd.read_csv(csv_path)
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.set_index("bar_time").sort_index()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(None)

    eng = FeatureEngineer()
    feat = eng.build(df).raw
    X, y = FeatureEngineer.to_classification_dataset(feat, df["close"], horizon_days=1)
    split = int(len(X) * 0.8)
    X_val = X.iloc[split:]
    y_val = y.iloc[split:]

    val_start = str(X_val.index[0])
    val_end = str(X_val.index[-1])

    # 1. Random Forest
    rf_dir = f"data/models/random_forest/{symbol}"
    if os.path.exists(rf_dir):
        for f in os.listdir(rf_dir):
            if f.endswith(".pkl"):
                path = os.path.join(rf_dir, f)
                with open(path, "rb") as fp:
                    payload = pickle.load(fp)
                model = payload["model"]
                cols = payload.get("feature_names", list(X.columns))
                val_features = X_val[list(cols)]
                val_p = model.predict_proba(val_features)[:, 1]

                lr = LogisticRegression(C=1.0, solver="lbfgs")
                lr.fit(val_p.reshape(-1, 1), y_val.to_numpy())
                w = float(lr.coef_[0][0])
                b = float(lr.intercept_[0])

                payload["calibrator"] = lr
                payload["calibration_metadata"] = {
                    "method": "platt_logistic_regression",
                    "version": 1,
                    "C": 1.0,
                    "solver": "lbfgs",
                    "w": w,
                    "b": b,
                    "validation_ratio": 0.20,
                    "training_rows": split,
                    "validation_rows": len(X_val),
                    "feature_names": list(cols),
                    "calibration_date_range": [val_start, val_end],
                }
                with open(path, "wb") as fp:
                    pickle.dump(payload, fp, protocol=pickle.HIGHEST_PROTOCOL)
                print(f"Calibrated RF for {symbol}: w={w:.4f}, b={b:.4f} -> {path}")

    # 2. XGBoost
    xgb_dir = f"data/models/xgboost/{symbol}"
    if os.path.exists(xgb_dir):
        for f in os.listdir(xgb_dir):
            if f.endswith(".pkl"):
                path = os.path.join(xgb_dir, f)
                with open(path, "rb") as fp:
                    payload = pickle.load(fp)
                model = payload["model"]
                cols = payload.get("feature_names", list(X.columns))
                val_features = X_val[list(cols)]
                val_p = model.predict_proba(val_features)[:, 1]

                lr = LogisticRegression(C=1.0, solver="lbfgs")
                lr.fit(val_p.reshape(-1, 1), y_val.to_numpy())
                w = float(lr.coef_[0][0])
                b = float(lr.intercept_[0])

                payload["calibrator"] = lr
                payload["calibration_metadata"] = {
                    "method": "platt_logistic_regression",
                    "version": 1,
                    "C": 1.0,
                    "solver": "lbfgs",
                    "w": w,
                    "b": b,
                    "validation_ratio": 0.20,
                    "training_rows": split,
                    "validation_rows": len(X_val),
                    "feature_names": list(cols),
                    "calibration_date_range": [val_start, val_end],
                }
                with open(path, "wb") as fp:
                    pickle.dump(payload, fp, protocol=pickle.HIGHEST_PROTOCOL)
                print(f"Calibrated XGB for {symbol}: w={w:.4f}, b={b:.4f} -> {path}")

if __name__ == "__main__":
    symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]
    for s in symbols:
        calibrate_stock(s)
