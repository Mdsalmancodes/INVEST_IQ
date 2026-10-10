"""
Phase 18 Data Ingestion & Quality Audit Script.
Downloads genuine 5-year OHLCV bars via yfinance and performs strict quality audit.
Stores data exclusively under data/research/phase18/data/.
"""

import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import yfinance as yf

SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]
DATA_DIR = Path("data/research/phase18/data")
DATA_DIR.mkdir(parents=True, exist_ok=True)
SHADOW_DIR = Path("data/research/phase18/shadow")
SHADOW_DIR.mkdir(parents=True, exist_ok=True)


def download_and_audit():
    print("=" * 80)
    print("PHASE 18 DATA INGESTION & DATA QUALITY AUDIT")
    print("=" * 80)

    audit_report = {}

    for sym in SYMBOLS:
        print(f"\nDownloading genuine 5y OHLCV bars for {sym}...")
        df = yf.download(sym, period="5y", auto_adjust=False, progress=False)
        
        # Flatten MultiIndex columns if returned by yfinance >= 0.2.40
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        
        df.index.name = "bar_time"
        df = df.reset_index()
        df.columns = [c.lower() for c in df.columns]

        # Audit checks
        n_bars = len(df)
        first_date = str(df["bar_time"].min())
        last_date = str(df["bar_time"].max())
        
        # Chronological ordering check
        is_sorted = df["bar_time"].is_monotonic_increasing
        
        # Duplicate dates check
        n_duplicates = int(df["bar_time"].duplicated().sum())
        
        # Missing values check
        n_nulls = int(df[["open", "high", "low", "close", "volume"]].isnull().sum().sum())
        
        # OHLC integrity: High >= Low, High >= Open, High >= Close, Low <= Open, Low <= Close
        high_ge_low = bool((df["high"] >= df["low"]).all())
        high_ge_open = bool((df["high"] >= df["open"]).all())
        high_ge_close = bool((df["high"] >= df["close"]).all())
        low_le_open = bool((df["low"] <= df["open"]).all())
        low_le_close = bool((df["low"] <= df["close"]).all())
        volume_non_neg = bool((df["volume"] >= 0).all())
        
        ohlcv_valid = (
            high_ge_low and high_ge_open and high_ge_close and
            low_le_open and low_le_close and volume_non_neg and
            n_nulls == 0 and n_duplicates == 0 and is_sorted
        )

        csv_file = DATA_DIR / f"{sym.lower()}_1240_bars.csv"
        df.to_csv(csv_file, index=False)
        print(f"-> Successfully saved {n_bars} bars to {csv_file}")
        print(f"   Date range: {first_date[:10]} to {last_date[:10]}")
        print(f"   Integrity valid: {ohlcv_valid} (Duplicates: {n_duplicates}, Nulls: {n_nulls})")

        audit_report[sym] = {
            "symbol": sym,
            "file_path": str(csv_file),
            "number_of_bars": n_bars,
            "first_date": first_date[:10],
            "last_date": last_date[:10],
            "chronological_ordering_verified": bool(is_sorted),
            "duplicate_dates_count": n_duplicates,
            "missing_values_count": n_nulls,
            "high_ge_low": high_ge_low,
            "high_ge_open": high_ge_open,
            "high_ge_close": high_ge_close,
            "low_le_open": low_le_open,
            "low_le_close": low_le_close,
            "volume_non_negative": volume_non_neg,
            "adjusted_status": "both close (unadjusted) and adj close (split/dividend adjusted) available",
            "timezone": "Asia/Kolkata (IST), naive trading day dates",
            "corporate_actions": "Handled via Yahoo Finance split and dividend adjustment columns",
            "ohlcv_integrity_passed": ohlcv_valid,
        }

    audit_json_path = Path("data/research/phase18/data_quality_audit.json")
    with open(audit_json_path, "w", encoding="utf-8") as f:
        json.dump(audit_report, f, indent=2)
    print(f"\nAudit report persisted to {audit_json_path}")
    print("=" * 80)


if __name__ == "__main__":
    download_and_audit()
