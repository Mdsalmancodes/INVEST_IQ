import json
import pandas as pd
import numpy as np

symbols = ['reliance.ns', 'tcs.ns', 'infy.ns', 'hdfcbank.ns', 'icicibank.ns']
all_naive_acc = []
for s in symbols:
    df = pd.read_csv(f"data/{s}_ohlcv.csv")
    df = df.iloc[-180:] # last 180 OOS days
    fwd_ret = df['close'].pct_change().shift(-1).dropna()
    prev_ret = df['close'].pct_change().dropna()
    # align
    common = fwd_ret.index.intersection(prev_ret.index)
    naive_dir = np.sign(prev_ret.loc[common]) == np.sign(fwd_ret.loc[common])
    all_naive_acc.append(naive_dir.mean() * 100.0)

print(f"Naive Previous-Price Direction Accuracy: {np.mean(all_naive_acc):.2f}% (Median: {np.median(all_naive_acc):.2f}%)")
