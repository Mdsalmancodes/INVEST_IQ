import json
from pathlib import Path
import numpy as np

p = Path("data/phase10_multi_asset_results.json")
data = json.loads(p.read_text())
symbols = ['RELIANCE.NS', 'TCS.NS', 'INFY.NS', 'HDFCBANK.NS', 'ICICIBANK.NS']

arch_names = list(data['aggregate']['architectures'].keys())

print("=========================================================================================================================")
print("FINAL CROSS-STOCK GENERALIZATION TABLE")
print("=========================================================================================================================")

table_rows = []

for arch in arch_names:
    dir_accs = [data['per_stock'][s]['architectures'][arch]['overall_dir_acc'] for s in symbols]
    act_accs = [data['per_stock'][s]['architectures'][arch]['active_acc'] for s in symbols]
    buy_precs = [data['per_stock'][s]['architectures'][arch]['buy_prec'] for s in symbols]
    sell_precs = [data['per_stock'][s]['architectures'][arch]['sell_prec'] for s in symbols]
    coverages = [data['per_stock'][s]['architectures'][arch]['coverage'] for s in symbols]
    cum_rets = [data['per_stock'][s]['architectures'][arch]['cum_strategy_return'] for s in symbols]
    max_dds = [data['per_stock'][s]['architectures'][arch]['max_drawdown'] for s in symbols]
    sharpes = [data['per_stock'][s]['architectures'][arch]['sharpe_ratio'] for s in symbols]
    
    worst_idx = int(np.argmin(cum_rets))
    best_idx = int(np.argmax(cum_rets))
    
    row = {
        "Architecture": arch,
        "Mean DirAcc": np.mean(dir_accs),
        "Med DirAcc": np.median(dir_accs),
        "Mean ActAcc": np.mean(act_accs),
        "Med ActAcc": np.median(act_accs),
        "Mean BuyP": np.mean(buy_precs),
        "Med BuyP": np.median(buy_precs),
        "Mean SellP": np.mean(sell_precs),
        "Med SellP": np.median(sell_precs),
        "Mean Cov": np.mean(coverages),
        "Mean Return": np.mean(cum_rets),
        "Med Return": np.median(cum_rets),
        "Mean MaxDD": np.mean(max_dds),
        "Mean Sharpe": np.mean(sharpes),
        "Std Return": np.std(cum_rets),
        "Worst Stock": f"{symbols[worst_idx]} ({cum_rets[worst_idx]:.1f}%)",
        "Best Stock": f"{symbols[best_idx]} ({cum_rets[best_idx]:.1f}%)"
    }
    table_rows.append(row)

# Now also compute for Calibrated Probability Space with Threshold +/-0.10 and +/-0.08
for target_th in ["Threshold +/-0.10", "Threshold +/-0.08"]:
    dir_accs, act_accs, buy_precs, sell_precs, coverages, cum_rets, max_dds, sharpes = [], [], [], [], [], [], [], []
    for s in symbols:
        m = data['per_stock'][s]['threshold_sensitivity'][target_th]
        act_accs.append(m['active_acc'])
        buy_precs.append(m['buy_prec'])
        sell_precs.append(m['sell_prec'])
        coverages.append(m['coverage'])
        cum_rets.append(m['cum_return'])
        sharpes.append(m['sharpe'])
        # overall dir acc
        dir_accs.append(100.0 - m['coverage'] + (m['coverage'] * m['active_acc'] / 100.0))
        max_dds.append(0.0) # placeholder
    worst_idx = int(np.argmin(cum_rets))
    best_idx = int(np.argmax(cum_rets))
    row = {
        "Architecture": f"Calibrated Consensus (Thresh {target_th[-5:]})",
        "Mean DirAcc": np.mean(dir_accs),
        "Med DirAcc": np.median(dir_accs),
        "Mean ActAcc": np.mean(act_accs),
        "Med ActAcc": np.median(act_accs),
        "Mean BuyP": np.mean(buy_precs),
        "Med BuyP": np.median(buy_precs),
        "Mean SellP": np.mean(sell_precs),
        "Med SellP": np.median(sell_precs),
        "Mean Cov": np.mean(coverages),
        "Mean Return": np.mean(cum_rets),
        "Med Return": np.median(cum_rets),
        "Mean MaxDD": np.nan,
        "Mean Sharpe": np.mean(sharpes),
        "Std Return": np.std(cum_rets),
        "Worst Stock": f"{symbols[worst_idx]} ({cum_rets[worst_idx]:.1f}%)",
        "Best Stock": f"{symbols[best_idx]} ({cum_rets[best_idx]:.1f}%)"
    }
    table_rows.append(row)

fmt = "{:<40} | {:<7} | {:<7} | {:<7} | {:<7} | {:<6} | {:<9} | {:<9} | {:<18} | {:<18}"
print(fmt.format("Architecture", "ActAcc", "BuyP", "SellP", "Cov", "Sharpe", "MeanRet", "MedRet", "Worst Stock", "Best Stock"))
print("-" * 135)
for r in table_rows:
    print(fmt.format(
        r["Architecture"][:40],
        f"{r['Mean ActAcc']:.1f}%",
        f"{r['Mean BuyP']:.1f}%",
        f"{r['Mean SellP']:.1f}%",
        f"{r['Mean Cov']:.1f}%",
        f"{r['Mean Sharpe']:.2f}",
        f"{r['Mean Return']:.2f}%",
        f"{r['Med Return']:.2f}%",
        r["Worst Stock"],
        r["Best Stock"]
    ))

print("\nFull JSON of table rows:")
print(json.dumps(table_rows, indent=2))
