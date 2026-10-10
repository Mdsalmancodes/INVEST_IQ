"""
Phase 14 — Production Remediation & Artifact Generation Script.
Invest IQ Calibrated Probability Consensus System.

This script:
1. Implements strict walk-forward Out-Of-Fold (OOF) calibration for Random Forest and XGBoost.
2. Verifies max(train_date) < min(val_date) across every single fold with zero leakage.
3. Fits LogisticRegression(C=1.0, solver='lbfgs') strictly on pooled out-of-fold predictions.
4. Fits final production RF and XGB models on full historical data.
5. Trains fresh Return-LSTM (target_type='log_return') and ARIMA models on real prices through 2026-09-30.
6. Version-saves all refreshed artifacts and updates the model registry safely.
"""

import os
import json
import math
import pickle
import time
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, accuracy_score

from src.domain.ml.entities import ModelVersion
from src.infrastructure.ml.model_registry.file_system_model_registry_repository import FileSystemModelRegistryRepository
from src.infrastructure.ml.features.engineer import FeatureEngineer
from src.infrastructure.ml.models.lstm_model import LstmModel
from src.infrastructure.ml.models.arima_model import ArimaModel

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

async def remediate_all_assets():
    repo = FileSystemModelRegistryRepository(storage_root="data/model_registry")
    timestamp_tag = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    
    summary_results = {}

    for symbol in SYMBOLS:
        print(f"\n{'='*75}")
        print(f"REMEDIATING ASSET: {symbol}")
        print(f"{'='*75}")
        
        csv_path = f"data/{symbol.lower()}_ohlcv.csv"
        df = pd.read_csv(csv_path)
        df["bar_time"] = pd.to_datetime(df["bar_time"])
        df = df.set_index("bar_time").sort_index()
        if df.index.tz is not None:
            df.index = df.index.tz_convert(None)

        close_prices = df["close"].to_numpy(dtype=np.float64)
        latest_market_time = df.index[-1].to_pydatetime()
        first_market_time = df.index[0].to_pydatetime()

        # -------------------------------------------------------------
        # 1. TECHNICAL INDICATORS & CLASSIFICATION DATASET
        # -------------------------------------------------------------
        eng = FeatureEngineer()
        feat = eng.build(df).raw
        X, y = FeatureEngineer.to_classification_dataset(feat, df["close"], horizon_days=1)
        feature_names = tuple(str(c) for c in X.columns)
        N = len(X)

        # -------------------------------------------------------------
        # 2. CHRONOLOGICAL EXPANDING FOLDS (PART C & E)
        # -------------------------------------------------------------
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

        for fold_idx, (val_start, val_end) in enumerate(fold_splits, start=1):
            X_train_f = X.iloc[:val_start]
            y_train_f = y.iloc[:val_start]
            X_val_f = X.iloc[val_start:val_end]
            y_val_f = y.iloc[val_start:val_end]

            train_start_dt = str(X_train_f.index[0].date())
            train_end_dt = str(X_train_f.index[-1].date())
            val_start_dt = str(X_val_f.index[0].date())
            val_end_dt = str(X_val_f.index[-1].date())

            # Temporal separation invariant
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
                raise RuntimeError(f"TEMPORAL LEAKAGE in {symbol} Fold {fold_idx}!")

            # Fit base models on fold training data ONLY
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
                oof_rf_probs.extend(p_rf)
                oof_xgb_probs.extend(p_xgb)
                oof_targets.extend(y_val_f.to_numpy())
            else:
                holdout_rf_probs.extend(p_rf)
                holdout_xgb_probs.extend(p_xgb)
                holdout_targets.extend(y_val_f.to_numpy())

        # Measure Holdout (Fold 4: Jul-Sep 2026) using Calibrator fitted strictly on Folds 1-3
        cal_eval_rf = LogisticRegression(C=1.0, solver="lbfgs")
        cal_eval_rf.fit(np.asarray(oof_rf_probs).reshape(-1, 1), np.asarray(oof_targets))
        
        cal_eval_xgb = LogisticRegression(C=1.0, solver="lbfgs")
        cal_eval_xgb.fit(np.asarray(oof_xgb_probs).reshape(-1, 1), np.asarray(oof_targets))

        holdout_rf_cal = cal_eval_rf.predict_proba(np.asarray(holdout_rf_probs).reshape(-1, 1))[:, 1]
        holdout_xgb_cal = cal_eval_xgb.predict_proba(np.asarray(holdout_xgb_probs).reshape(-1, 1))[:, 1]

        h_rf_raw_metrics = {
            "brier": float(brier_score_loss(holdout_targets, holdout_rf_probs)),
            "log_loss": float(log_loss(holdout_targets, holdout_rf_probs)),
            "ece": compute_ece(np.asarray(holdout_rf_probs), np.asarray(holdout_targets)),
            "acc": float(accuracy_score(holdout_targets, (np.asarray(holdout_rf_probs) >= 0.5).astype(int))),
            "mean_p": float(np.mean(holdout_rf_probs)),
            "std_p": float(np.std(holdout_rf_probs)),
        }
        h_rf_cal_metrics = {
            "brier": float(brier_score_loss(holdout_targets, holdout_rf_cal)),
            "log_loss": float(log_loss(holdout_targets, holdout_rf_cal)),
            "ece": compute_ece(holdout_rf_cal, np.asarray(holdout_targets)),
            "acc": float(accuracy_score(holdout_targets, (holdout_rf_cal >= 0.5).astype(int))),
            "mean_p": float(np.mean(holdout_rf_cal)),
            "std_p": float(np.std(holdout_rf_cal)),
        }
        h_xgb_raw_metrics = {
            "brier": float(brier_score_loss(holdout_targets, holdout_xgb_probs)),
            "log_loss": float(log_loss(holdout_targets, holdout_xgb_probs)),
            "ece": compute_ece(np.asarray(holdout_xgb_probs), np.asarray(holdout_targets)),
            "acc": float(accuracy_score(holdout_targets, (np.asarray(holdout_xgb_probs) >= 0.5).astype(int))),
            "mean_p": float(np.mean(holdout_xgb_probs)),
            "std_p": float(np.std(holdout_xgb_probs)),
        }
        h_xgb_cal_metrics = {
            "brier": float(brier_score_loss(holdout_targets, holdout_xgb_cal)),
            "log_loss": float(log_loss(holdout_targets, holdout_xgb_cal)),
            "ece": compute_ece(holdout_xgb_cal, np.asarray(holdout_targets)),
            "acc": float(accuracy_score(holdout_targets, (holdout_xgb_cal >= 0.5).astype(int))),
            "mean_p": float(np.mean(holdout_xgb_cal)),
            "std_p": float(np.std(holdout_xgb_cal)),
        }

        # -------------------------------------------------------------
        # 3. FIT FINAL PRODUCTION CALIBRATORS ON ALL GENUINE OOF PREDICTIONS
        # -------------------------------------------------------------
        full_oof_rf = np.asarray(oof_rf_probs + holdout_rf_probs, dtype=np.float64)
        full_oof_xgb = np.asarray(oof_xgb_probs + holdout_xgb_probs, dtype=np.float64)
        full_oof_y = np.asarray(oof_targets + holdout_targets, dtype=int)

        calibrator_rf_prod = LogisticRegression(C=1.0, solver="lbfgs")
        calibrator_rf_prod.fit(full_oof_rf.reshape(-1, 1), full_oof_y)

        calibrator_xgb_prod = LogisticRegression(C=1.0, solver="lbfgs")
        calibrator_xgb_prod.fit(full_oof_xgb.reshape(-1, 1), full_oof_y)

        # -------------------------------------------------------------
        # 4. FIT FINAL PRODUCTION MODELS ON 100% OF DATA (PART D)
        # -------------------------------------------------------------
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

        # -------------------------------------------------------------
        # 5. PERSIST RF & XGB ARTIFACTS AND REGISTER
        # -------------------------------------------------------------
        # RF Artifact
        rf_dir = f"data/models/random_forest/{symbol}"
        os.makedirs(rf_dir, exist_ok=True)
        rf_path = f"{rf_dir}/{timestamp_tag}.pkl"

        rf_payload = {
            "artifact_type": "invest-iq-random-forest-model",
            "artifact_version": 1,
            "model": final_rf,
            "feature_names": feature_names,
            "configuration": {
                "n_estimators": 300,
                "max_depth": 8,
                "min_samples_leaf": 2,
                "random_state": 42,
                "validation_ratio": 0.20,
            },
            "calibrator": calibrator_rf_prod,
            "calibration_metadata": {
                "method": "platt_logistic_regression",
                "version": 2,
                "C": 1.0,
                "solver": "lbfgs",
                "w": float(calibrator_rf_prod.coef_[0][0]),
                "b": float(calibrator_rf_prod.intercept_[0]),
                "classes": [0, 1],
                "oof_sample_count": len(full_oof_y),
                "target_definition": "1 if future close > current close else 0",
                "folds": fold_audit,
                "training_date_range": [str(X.index[0].date()), str(X.index[-1].date())],
                "calibration_date_range": [str(X.iloc[240].name.date()), str(X.iloc[-1].name.date())],
                "generation_timestamp": datetime.now(timezone.utc).isoformat(),
            }
        }
        with open(rf_path, "wb") as fp:
            pickle.dump(rf_payload, fp, protocol=pickle.HIGHEST_PROTOCOL)

        rf_mv = ModelVersion.create(
            family="random_forest",
            symbol=symbol,
            version_tag=timestamp_tag,
            training_data_range_start=first_market_time,
            training_data_range_end=latest_market_time,
            validation_metrics=h_rf_cal_metrics,
            artifact_location=rf_path,
        )
        await repo.save(rf_mv)
        print(f"  Saved & Registered RF: {rf_path} (Active ID: {rf_mv.id.value})")

        # XGB Artifact
        xgb_dir = f"data/models/xgboost/{symbol}"
        os.makedirs(xgb_dir, exist_ok=True)
        xgb_path = f"{xgb_dir}/{timestamp_tag}.pkl"

        xgb_payload = {
            "artifact_type": "invest-iq-xgboost-model",
            "artifact_version": 1,
            "model": final_xgb,
            "feature_names": feature_names,
            "configuration": {
                "n_estimators": 100,
                "max_depth": 6,
                "learning_rate": 0.05,
                "subsample": 0.8,
                "colsample_bytree": 0.8,
                "eval_metric": "logloss",
                "random_state": 42,
            },
            "calibrator": calibrator_xgb_prod,
            "calibration_metadata": {
                "method": "platt_logistic_regression",
                "version": 2,
                "C": 1.0,
                "solver": "lbfgs",
                "w": float(calibrator_xgb_prod.coef_[0][0]),
                "b": float(calibrator_xgb_prod.intercept_[0]),
                "classes": [0, 1],
                "oof_sample_count": len(full_oof_y),
                "target_definition": "1 if future close > current close else 0",
                "folds": fold_audit,
                "training_date_range": [str(X.index[0].date()), str(X.index[-1].date())],
                "calibration_date_range": [str(X.iloc[240].name.date()), str(X.iloc[-1].name.date())],
                "generation_timestamp": datetime.now(timezone.utc).isoformat(),
            }
        }
        with open(xgb_path, "wb") as fp:
            pickle.dump(xgb_payload, fp, protocol=pickle.HIGHEST_PROTOCOL)

        xgb_mv = ModelVersion.create(
            family="xgboost",
            symbol=symbol,
            version_tag=timestamp_tag,
            training_data_range_start=first_market_time,
            training_data_range_end=latest_market_time,
            validation_metrics=h_xgb_cal_metrics,
            artifact_location=xgb_path,
        )
        await repo.save(xgb_mv)
        print(f"  Saved & Registered XGB: {xgb_path} (Active ID: {xgb_mv.id.value})")

        # -------------------------------------------------------------
        # 6. TRAIN & REGISTER FRESH ARIMA MODEL
        # -------------------------------------------------------------
        arima = ArimaModel()
        res_arima = arima.train(close_prices)
        arima_dir = f"data/models/arima/{symbol}"
        os.makedirs(arima_dir, exist_ok=True)
        arima_path = f"{arima_dir}/{timestamp_tag}.pkl"
        arima.save(arima_path)

        arima_mv = ModelVersion.create(
            family="arima",
            symbol=symbol,
            version_tag=timestamp_tag,
            training_data_range_start=first_market_time,
            training_data_range_end=latest_market_time,
            validation_metrics=res_arima.metrics.as_dict(),
            artifact_location=arima_path,
        )
        await repo.save(arima_mv)
        print(f"  Saved & Registered ARIMA: {arima_path} (Active ID: {arima_mv.id.value})")

        # -------------------------------------------------------------
        # 7. TRAIN & REGISTER FRESH RETURN-LSTM MODEL
        # -------------------------------------------------------------
        lstm = LstmModel()
        res_lstm = lstm.train(close_prices, epochs=35, patience=6)
        lstm_dir = f"data/models/lstm/{symbol}"
        os.makedirs(lstm_dir, exist_ok=True)
        lstm_path = f"{lstm_dir}/{timestamp_tag}.pt"
        lstm.save(lstm_path)

        lstm_mv = ModelVersion.create(
            family="lstm",
            symbol=symbol,
            version_tag=timestamp_tag,
            training_data_range_start=first_market_time,
            training_data_range_end=latest_market_time,
            validation_metrics=res_lstm.metrics.as_dict(),
            artifact_location=lstm_path,
        )
        await repo.save(lstm_mv)
        print(f"  Saved & Registered LSTM: {lstm_path} (Active ID: {lstm_mv.id.value})")

        summary_results[symbol] = {
            "fold_audit": fold_audit,
            "holdout_rf_raw": h_rf_raw_metrics,
            "holdout_rf_cal": h_rf_cal_metrics,
            "holdout_xgb_raw": h_xgb_raw_metrics,
            "holdout_xgb_cal": h_xgb_cal_metrics,
            "rf_calibrator": {"w": float(calibrator_rf_prod.coef_[0][0]), "b": float(calibrator_rf_prod.intercept_[0])},
            "xgb_calibrator": {"w": float(calibrator_xgb_prod.coef_[0][0]), "b": float(calibrator_xgb_prod.intercept_[0])},
            "arima_metrics": res_arima.metrics.as_dict(),
            "lstm_metrics": res_lstm.metrics.as_dict(),
            "lstm_target_type": lstm.target_type,
            "artifact_paths": {
                "rf": rf_path,
                "xgb": xgb_path,
                "arima": arima_path,
                "lstm": lstm_path,
            }
        }

    # Save summary report to JSON
    with open("data/phase14_remediation_summary.json", "w") as fp:
        json.dump(summary_results, fp, indent=2)
    print("\n✅ All 5 assets remediated, trained, calibrated, and registered successfully.")
    print("Summary written to data/phase14_remediation_summary.json")

if __name__ == "__main__":
    import asyncio
    asyncio.run(remediate_all_assets())
