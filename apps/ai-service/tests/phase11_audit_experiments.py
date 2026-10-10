"""
Phase 11 Comprehensive Mathematical & Implementation Audit Script
Runs all offline audit experiments without modifying production code.
"""

from __future__ import annotations

import json
import math
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.special import expit, logit
from scipy.stats import norm
from sklearn.calibration import _sigmoid_calibration
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from statsmodels.tsa.arima.model import ARIMA

from src.infrastructure.ml.features.engineer import FeatureEngineer


def fit_arima_forecast(prices: np.ndarray) -> float:
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model = ARIMA(prices[-200:], order=(1, 1, 1))
            res = model.fit()
            return float(res.forecast(steps=1)[0])
    except Exception:
        return float(prices[-1])


def run_audit_experiments():
    symbols = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]
    
    print("=" * 80)
    print("PHASE 11 AUDIT: RUNNING EXPERIMENTAL VERIFICATIONS")
    print("=" * 80)
    
    audit_data = {}
    
    for symbol in symbols:
        print(f"\n[Audit] Simulating & analyzing {symbol}...")
        df = pd.read_csv(f"data/{symbol.lower()}_ohlcv.csv")
        df["bar_time"] = pd.to_datetime(df["bar_time"])
        df = df.set_index("bar_time").sort_index()
        if df.index.tz is not None:
            df.index = df.index.tz_convert(None)
            
        engineer = FeatureEngineer()
        features_obj = engineer.build(df)
        feat_raw = features_obj.raw
        
        total_bars = len(df)
        oos_start = total_bars - 180
        
        records = []
        
        rf_base = None
        xgb_base = None
        platt_sklearn_rf = None
        platt_sklearn_xgb = None
        platt_margin_xgb = None
        platt_logit_rf = None
        
        last_train_step = -999
        
        # Track historical forecast errors for residual volatility
        arima_residuals = []
        lstm_residuals = []
        
        for idx_num, loc in enumerate(range(oos_start, total_bars)):
            prev_close = float(df["close"].iloc[loc - 1])
            actual_close = float(df["close"].iloc[loc])
            actual_dir = 1 if actual_close > prev_close else 0
            actual_ret = (actual_close - prev_close) / prev_close
            
            train_start = max(0, loc - 400)
            train_df = df.iloc[train_start:loc]
            h_prices = train_df["close"].to_numpy(dtype=np.float64)
            hist_ret = np.diff(h_prices) / h_prices[:-1]
            
            # Return volatility (rolling 20-day and 60-day)
            sigma_ret_20 = float(np.std(hist_ret[-20:])) if len(hist_ret) >= 20 else 0.015
            sigma_ret_60 = float(np.std(hist_ret[-60:])) if len(hist_ret) >= 60 else 0.015
            
            # Forecasts
            p_arima = fit_arima_forecast(h_prices)
            ret_arima = (p_arima - prev_close) / prev_close
            
            recent_log_ret = np.log(h_prices[-5:] / h_prices[-6:-1])
            damped_ret = float(np.mean(recent_log_ret) * 0.25)
            p_lstm = prev_close * math.exp(damped_ret)
            ret_lstm = (p_lstm - prev_close) / prev_close
            
            # Update running residuals
            arima_err = actual_ret - ret_arima
            lstm_err = actual_ret - ret_lstm
            arima_residuals.append(arima_err)
            lstm_residuals.append(lstm_err)
            
            # Residual volatility (causal: prior to this step)
            if len(arima_residuals) >= 21:
                sigma_resid_arima = float(np.std(arima_residuals[-21:-1]))
                sigma_resid_lstm = float(np.std(lstm_residuals[-21:-1]))
            else:
                sigma_resid_arima = sigma_ret_20
                sigma_resid_lstm = sigma_ret_20
                
            # Retrain tree classifiers periodically (weekly cadence, strictly causal)
            if idx_num - last_train_step >= 5 or rf_base is None:
                last_train_step = idx_num
                train_feat_raw = feat_raw.iloc[train_start:loc]
                X_train, y_train = FeatureEngineer.to_classification_dataset(
                    train_feat_raw, train_df["close"], horizon_days=1
                )
                
                cal_split = max(40, len(X_train) - 60)
                X_tr_base = X_train.iloc[:cal_split]
                y_tr_base = y_train.iloc[:cal_split]
                X_val_base = X_train.iloc[cal_split:]
                y_val_base = y_train.iloc[cal_split:]
                
                # Fit base models on X_tr_base
                rf_base = RandomForestClassifier(n_estimators=100, max_depth=5, random_state=42, n_jobs=-1)
                rf_base.fit(X_tr_base, y_tr_base)
                
                xgb_base = XGBClassifier(
                    n_estimators=100, max_depth=4, learning_rate=0.05,
                    subsample=0.9, colsample_bytree=0.9, random_state=42,
                    eval_metric="logloss", n_jobs=-1
                )
                xgb_base.fit(X_tr_base, y_tr_base)
                
                # Val outputs
                val_rf_prob = rf_base.predict_proba(X_val_base)[:, 1]
                val_xgb_prob = xgb_base.predict_proba(X_val_base)[:, 1]
                val_xgb_margin = xgb_base.predict(X_val_base, output_margin=True)
                
                # 1. Phase 10 Method: LogisticRegression(C=1.0) on p_raw
                platt_lr_rf = LogisticRegression(C=1.0, solver="lbfgs")
                platt_lr_rf.fit(val_rf_prob.reshape(-1, 1), y_val_base)
                
                platt_lr_xgb = LogisticRegression(C=1.0, solver="lbfgs")
                platt_lr_xgb.fit(val_xgb_prob.reshape(-1, 1), y_val_base)
                
                # 2. Sklearn Platt Calibration (Platt 1999 exact Bayesian smoothing on p_raw)
                a_rf, b_rf = _sigmoid_calibration(val_rf_prob, y_val_base.to_numpy())
                a_xgb, b_xgb = _sigmoid_calibration(val_xgb_prob, y_val_base.to_numpy())
                
                # 3. Platt on Raw Margin for XGBoost: sigmoid(a * f(x) + b)
                a_margin, b_margin = _sigmoid_calibration(val_xgb_margin, y_val_base.to_numpy())
                
                # 4. Platt on Logit for RF: logit(p) with clipping to [0.001, 0.999]
                val_rf_clipped = np.clip(val_rf_prob, 0.001, 0.999)
                val_rf_logit = logit(val_rf_clipped)
                a_logit_rf, b_logit_rf = _sigmoid_calibration(val_rf_logit, y_val_base.to_numpy())
                
            inf_row = feat_raw.iloc[[loc - 1]][X_train.columns]
            if inf_row.isna().any().any():
                inf_row = inf_row.fillna(X_train.median())
                
            rf_p_raw = float(rf_base.predict_proba(inf_row)[0, 1])
            xgb_p_raw = float(xgb_base.predict_proba(inf_row)[0, 1])
            xgb_margin_raw = float(xgb_base.predict(inf_row, output_margin=True)[0])
            
            # Platt implementations
            p_rf_platt_lr = float(platt_lr_rf.predict_proba(np.array([[rf_p_raw]]))[0, 1])
            p_xgb_platt_lr = float(platt_lr_xgb.predict_proba(np.array([[xgb_p_raw]]))[0, 1])
            
            p_rf_platt_exact = float(expit(-(a_rf * rf_p_raw + b_rf)))
            p_xgb_platt_exact = float(expit(-(a_xgb * xgb_p_raw + b_xgb)))
            
            p_xgb_platt_margin = float(expit(-(a_margin * xgb_margin_raw + b_margin)))
            
            rf_logit_raw = float(logit(np.clip(rf_p_raw, 0.001, 0.999)))
            p_rf_platt_logit = float(expit(-(a_logit_rf * rf_logit_raw + b_logit_rf)))
            
            # Part B: Time-series transformations
            # Using return volatility
            p_lstm_ret_vol = float(norm.cdf(ret_lstm / max(1e-4, sigma_ret_20)))
            p_arima_ret_vol = float(norm.cdf(ret_arima / max(1e-4, sigma_ret_20)))
            # Using residual volatility
            p_lstm_res_vol = float(norm.cdf(ret_lstm / max(1e-4, sigma_resid_lstm)))
            p_arima_res_vol = float(norm.cdf(ret_arima / max(1e-4, sigma_resid_arima)))
            
            records.append({
                "loc": loc,
                "date": str(df.index[loc]),
                "actual_dir": actual_dir,
                "actual_ret": actual_ret,
                # RF variations
                "rf_raw": rf_p_raw,
                "rf_platt_lr": p_rf_platt_lr,
                "rf_platt_exact": p_rf_platt_exact,
                "rf_platt_logit": p_rf_platt_logit,
                # XGBoost variations
                "xgb_raw": xgb_p_raw,
                "xgb_margin_raw": xgb_margin_raw,
                "xgb_platt_lr": p_xgb_platt_lr,
                "xgb_platt_exact": p_xgb_platt_exact,
                "xgb_platt_margin": p_xgb_platt_margin,
                # TS variations
                "p_lstm_ret_vol": p_lstm_ret_vol,
                "p_arima_ret_vol": p_arima_ret_vol,
                "p_lstm_res_vol": p_lstm_res_vol,
                "p_arima_res_vol": p_arima_res_vol,
                "sigma_ret_20": sigma_ret_20,
                "sigma_resid_lstm": sigma_resid_lstm,
                "sigma_resid_arima": sigma_resid_arima,
                "ret_lstm": ret_lstm,
                "ret_arima": ret_arima,
            })
            
        audit_data[symbol] = records
        
    # Analyze and save
    out_path = Path("data/phase11_audit_results.json")
    
    # Summary metrics computation
    metrics_summary = {}
    
    for sym in symbols:
        recs = audit_data[sym]
        y_true = np.array([r["actual_dir"] for r in recs])
        
        sym_res = {}
        for key in [
            "rf_raw", "rf_platt_lr", "rf_platt_exact", "rf_platt_logit",
            "xgb_raw", "xgb_platt_lr", "xgb_platt_exact", "xgb_platt_margin",
            "p_lstm_ret_vol", "p_arima_ret_vol", "p_lstm_res_vol", "p_arima_res_vol"
        ]:
            probs = np.array([r[key] for r in recs])
            brier = float(brier_score_loss(y_true, probs))
            ll = float(log_loss(y_true, np.clip(probs, 1e-6, 1 - 1e-6)))
            
            # ECE
            bins = np.linspace(0, 1, 11)
            bin_idx = np.digitize(probs, bins) - 1
            ece = 0.0
            for i in range(10):
                mask = bin_idx == i
                if np.sum(mask) > 0:
                    bin_acc = np.mean(y_true[mask])
                    bin_conf = np.mean(probs[mask])
                    ece += np.sum(mask) / len(probs) * abs(bin_acc - bin_conf)
                    
            sym_res[key] = {
                "brier": brier,
                "log_loss": ll,
                "ece": float(ece),
                "mean_p": float(np.mean(probs)),
                "std_p": float(np.std(probs)),
            }
        metrics_summary[sym] = sym_res
        
    out_path.write_text(json.dumps({
        "metrics": metrics_summary,
        "raw_records_count": {s: len(audit_data[s]) for s in symbols}
    }, indent=2))
    
    print("\nPhase 11 Audit Data saved successfully to data/phase11_audit_results.json")

if __name__ == "__main__":
    run_audit_experiments()
