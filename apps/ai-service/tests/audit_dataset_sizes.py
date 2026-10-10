import os
import pandas as pd
from src.infrastructure.ml.features.engineer import FeatureEngineer

for sym in ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]:
    csv_path = f"data/{sym.lower()}_ohlcv.csv"
    if not os.path.exists(csv_path):
        print(f"Missing {csv_path}")
        continue
    df = pd.read_csv(csv_path)
    df["bar_time"] = pd.to_datetime(df["bar_time"])
    df = df.set_index("bar_time").sort_index()
    if df.index.tz is not None:
        df.index = df.index.tz_convert(None)
    
    eng = FeatureEngineer()
    feat = eng.build(df).raw
    X, y = FeatureEngineer.to_classification_dataset(feat, df["close"], horizon_days=1)
    print(f"{sym:15} | raw_ohlcv={len(df):4} | supervised_X={len(X):4} | start={X.index[0].date()} | end={X.index[-1].date()} | y_dist={y.value_counts().to_dict()}")
