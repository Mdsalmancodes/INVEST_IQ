import json
from pathlib import Path
import numpy as np

p = Path("data/phase10_multi_asset_results.json")
data = json.loads(p.read_text())

# Let's inspect per_stock threshold sensitivity if available or calculate it
symbols = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 'ICICIBANK.NS']
print("Threshold Sensitivity across individual stocks:")
for sym in symbols:
    print(f"\n--- {sym} ---")
    st_th = data['per_stock'][sym].get('threshold_sensitivity', {})
    for th, m in st_th.items():
        print(f"  {th:<20} | Cov: {m['coverage']:>5.1f}% | ActAcc: {m['active_acc']:>5.1f}% | BuyP: {m['buy_prec']:>5.1f}% | SellP: {m['sell_prec']:>5.1f}% | Ret: {m['cum_return']:>7.2f}% | Sharpe: {m['sharpe']:>5.2f}")
