import pandas as pd

for s in ['reliance.ns', 'tcs.ns', 'infy.ns', 'hdfcbank.ns', 'icicibank.ns']:
    df = pd.read_csv(f'data/{s}_ohlcv.csv')
    print(f"{s:15} rows={len(df):4} start={df['bar_time'].iloc[0]} end={df['bar_time'].iloc[-1]}")
