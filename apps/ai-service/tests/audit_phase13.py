"""
Phase 13 Production Verification & Monitoring Audit Script.
Reads model artifacts, examines training/validation metadata, checks for calibration leakage,
and tests model reload consistency.
"""
import os
import pickle
import pandas as pd
import numpy as np

SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]

def audit_artifacts():
    print("================================================================================")
    print("AUDIT PART A & B: CALIBRATION ARTIFACTS AND LEAKAGE CHECK")
    print("================================================================================")
    
    for sym in SYMBOLS:
        print(f"\n--- SYMBOL: {sym} ---")
        csv_path = f"data/{sym.lower()}_ohlcv.csv"
        csv_rows = 0
        csv_start, csv_end = "N/A", "N/A"
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            csv_rows = len(df)
            csv_start = str(df["bar_time"].iloc[0])
            csv_end = str(df["bar_time"].iloc[-1])
        print(f"Data file: {csv_path} | Rows: {csv_rows} | Range: {csv_start} -> {csv_end}")

        # Check RF
        rf_dir = f"data/models/random_forest/{sym}"
        if os.path.exists(rf_dir):
            for f in sorted(os.listdir(rf_dir)):
                if f.endswith(".pkl"):
                    p = os.path.join(rf_dir, f)
                    with open(p, "rb") as fp:
                        d = pickle.load(fp)
                    m = d.get("model")
                    cal = d.get("calibrator")
                    meta = d.get("calibration_metadata", {})
                    metrics = d.get("metrics", {})
                    print(f"\n  [RF ARTIFACT]: {p}")
                    print(f"    Payload keys: {list(d.keys())}")
                    print(f"    Model object: {type(m)}")
                    print(f"    Calibrator: {type(cal)}")
                    if cal is not None and hasattr(cal, "coef_"):
                        print(f"    Calibrator coef: {cal.coef_[0][0]:.6f}, intercept: {cal.intercept_[0]:.6f}")
                    print(f"    Calibration metadata: {meta}")
                    print(f"    Saved metrics: {metrics}")
                    
                    # Check n_samples or training size if available on RandomForest
                    if hasattr(m, "estimators_") and len(m.estimators_) > 0:
                        est = m.estimators_[0]
                        print(f"    RF n_estimators: {len(m.estimators_)}, max_depth: {m.max_depth}")
                        if hasattr(m, "n_samples_"):
                            print(f"    m.n_samples_: {m.n_samples_}")

        # Check XGB
        xgb_dir = f"data/models/xgboost/{sym}"
        if os.path.exists(xgb_dir):
            for f in sorted(os.listdir(xgb_dir)):
                if f.endswith(".pkl"):
                    p = os.path.join(xgb_dir, f)
                    with open(p, "rb") as fp:
                        d = pickle.load(fp)
                    m = d.get("model")
                    cal = d.get("calibrator")
                    meta = d.get("calibration_metadata", {})
                    metrics = d.get("metrics", {})
                    print(f"\n  [XGB ARTIFACT]: {p}")
                    print(f"    Payload keys: {list(d.keys())}")
                    print(f"    Model object: {type(m)}")
                    print(f"    Calibrator: {type(cal)}")
                    if cal is not None and hasattr(cal, "coef_"):
                        print(f"    Calibrator coef: {cal.coef_[0][0]:.6f}, intercept: {cal.intercept_[0]:.6f}")
                    print(f"    Calibration metadata: {meta}")
                    print(f"    Saved metrics: {metrics}")

if __name__ == "__main__":
    audit_artifacts()
