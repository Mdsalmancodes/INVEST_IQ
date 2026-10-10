import math
import numpy as np
import pandas as pd
import json
from src.infrastructure.ml.models.lstm_model import LstmModel
from src.infrastructure.ml.models.arima_model import ArimaModel

with open("data/phase14_remediation_summary.json") as f:
    p14 = json.load(f)

for symbol in ["RELIANCE.NS"]:
    csv_path = f"data/{symbol.lower()}_ohlcv.csv"
    df = pd.read_csv(csv_path)
    prices = df["close"].to_numpy(dtype=np.float64)
    
    lstm_path = p14[symbol]["artifact_paths"]["lstm"]
    arima_path = p14[symbol]["artifact_paths"]["arima"]
    
    print(f"Loading LSTM from {lstm_path}...")
    lstm = LstmModel.load(lstm_path)
    print(f"Loading ARIMA from {arima_path}...")
    arima = ArimaModel.load(arima_path)
    
    print(f"Testing 1-step forecast at bar 420...")
    hist_420 = prices[:420]
    curr_price = prices[419]
    actual_next = prices[420]
    actual_ret = (actual_next - curr_price) / curr_price
    
    pred_lstm = lstm.predict_next(hist_420, steps_ahead=1)[0]
    lstm_ret = (pred_lstm - curr_price) / curr_price
    
    pred_arima = arima.predict_next(steps_ahead=1)[0]
    arima_ret = (pred_arima - curr_price) / curr_price
    
    print(f"Current price: {curr_price:.2f}, Actual next: {actual_next:.2f} (ret: {actual_ret:+.4f})")
    print(f"LSTM pred: {pred_lstm:.2f} (ret: {lstm_ret:+.4f})")
    print(f"ARIMA pred: {pred_arima:.2f} (ret: {arima_ret:+.4f})")
