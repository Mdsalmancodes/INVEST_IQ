"""
Test script to train LstmModel and ArimaModel for all 5 stocks on real historical prices.
Verifies execution time, convergence, and metadata.
"""
import os
import time
import numpy as np
import pandas as pd
from src.infrastructure.ml.models.lstm_model import LstmModel
from src.infrastructure.ml.models.arima_model import ArimaModel

SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]

for s in SYMBOLS:
    csv_path = f"data/{s.lower()}_ohlcv.csv"
    df = pd.read_csv(csv_path)
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.set_index("bar_time").sort_index()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(None)
    
    close_prices = df["close"].to_numpy(dtype=np.float64)
    print(f"\n--- Testing {s} (bars={len(close_prices)}, start={df.index[0].date()}, end={df.index[-1].date()}) ---")
    
    # 1. ARIMA
    t0 = time.time()
    arima = ArimaModel()
    res_arima = arima.train(close_prices)
    t_arima = time.time() - t0
    fc_arima = arima.predict_next(steps_ahead=1)[0]
    print(f"  ARIMA: trained in {t_arima:.2f}s | 1d forecast = {fc_arima:.2f} | metrics = {res_arima.metrics.as_dict()}")
    
    # 2. LSTM (epochs=35, patience=6 for fast reliable convergence)
    t0 = time.time()
    lstm = LstmModel()
    res_lstm = lstm.train(close_prices, epochs=35, patience=6)
    t_lstm = time.time() - t0
    fc_lstm = lstm.predict_next(close_prices, steps_ahead=1)[0]
    print(f"  LSTM: trained in {t_lstm:.2f}s | 1d forecast = {fc_lstm:.2f} | target_type = {lstm.target_type} | metrics = {res_lstm.metrics.as_dict()}")
