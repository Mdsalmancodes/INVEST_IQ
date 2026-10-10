import json
from pathlib import Path

p = Path("data/phase10_multi_asset_results.json")
data = json.loads(p.read_text())

for sym in ['RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 'ICICIBANK.NS']:
    print(f"\n========================================================")
    print(f"STOCK: {sym}")
    print(f"========================================================")
    for arch, m in data['per_stock'][sym]['architectures'].items():
        print(f"{arch:<38} | Cov: {m['coverage']:>5.1f}% | ActAcc: {m['active_acc']:>5.1f}% | BuyP: {m['buy_prec']:>5.1f}% | SellP: {m['sell_prec']:>5.1f}% | Ret: {m['cum_strategy_return']:>7.2f}% | MaxDD: {m['max_drawdown']:>7.2f}% | Sharpe: {m['sharpe_ratio']:>6.2f}")
