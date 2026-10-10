import json
from pathlib import Path

def main():
    p = Path("data/phase10_multi_asset_results.json")
    data = json.loads(p.read_text())

    print("================================================================================")
    print("CROSS-STOCK SUMMARY BY ARCHITECTURE (AGGREGATE OVER 900 OOS DAYS)")
    print("================================================================================")
    header = f"{'Architecture':<38} | {'Cov%':<6} | {'ActAcc%':<7} | {'BuyP%':<6} | {'SellP%':<6} | {'CumRet%':<8} | {'MaxDD%':<8} | {'Sharpe':<6}"
    print(header)
    print("-" * len(header))
    for arch, m in data["aggregate"]["architectures"].items():
        print(f"{arch:<38} | {m['coverage']:>5.1f}% | {m['active_acc']:>6.1f}% | {m['buy_prec']:>5.1f}% | {m['sell_prec']:>5.1f}% | {m['cum_strategy_return']:>7.2f}% | {m['max_drawdown']:>7.2f}% | {m['sharpe_ratio']:>6.2f}")

    print("\n================================================================================")
    print("PER-STOCK BREAKDOWN BY ARCHITECTURE")
    print("================================================================================")
    for sym, stock_data in data["per_stock"].items():
        print(f"\n--- {sym} (180 OOS days) ---")
        print(f"{'Architecture':<38} | {'Cov%':<6} | {'ActAcc%':<7} | {'BuyP%':<6} | {'SellP%':<6} | {'CumRet%':<8} | {'Sharpe':<6}")
        print("-" * 85)
        for arch, m in stock_data["architectures"].items():
            print(f"{arch:<38} | {m['coverage']:>5.1f}% | {m['active_acc']:>6.1f}% | {m['buy_prec']:>5.1f}% | {m['sell_prec']:>5.1f}% | {m['cum_strategy_return']:>7.2f}% | {m['sharpe_ratio']:>6.2f}")

    print("\n================================================================================")
    print("PER-REGIME BREAKDOWN (ALL 5 STOCKS COMBINED)")
    print("================================================================================")
    for regime, reg_data in data["per_regime"].items():
        print(f"\n--- {regime} (300 observations) ---")
        print(f"{'Architecture':<38} | {'Cov%':<6} | {'ActAcc%':<7} | {'BuyP%':<6} | {'SellP%':<6} | {'CumRet%':<8} | {'Sharpe':<6}")
        print("-" * 85)
        for arch, m in reg_data["architectures"].items():
            print(f"{arch:<38} | {m['coverage']:>5.1f}% | {m['active_acc']:>6.1f}% | {m['buy_prec']:>5.1f}% | {m['sell_prec']:>5.1f}% | {m['cum_strategy_return']:>7.2f}% | {m['sharpe_ratio']:>6.2f}")

    print("\n================================================================================")
    print("CALIBRATION METRICS (900 OOS DAYS ACROSS 5 STOCKS)")
    print("================================================================================")
    print(f"{'Model / Method':<18} | {'Brier':<8} | {'LogLoss':<8} | {'ECE%':<8} | {'DirAcc%':<8} | {'Mean P':<8} | {'Std P':<8}")
    print("-" * 75)
    for model, m in data["aggregate"]["calibration"].items():
        print(f"{model:<18} | {m['brier']:>7.4f} | {m['log_loss']:>7.4f} | {m['ece']*100:>7.2f}% | {m['dir_acc']:>7.2f}% | {m['mean_p']:>7.4f} | {m['std_p']:>7.4f}")

    print("\n================================================================================")
    print("CALIBRATION METRICS PER STOCK (ECE & LOG LOSS)")
    print("================================================================================")
    for sym, stock_data in data["per_stock"].items():
        print(f"\n--- {sym} Calibration ---")
        print(f"{'Model / Method':<18} | {'Brier':<8} | {'LogLoss':<8} | {'ECE%':<8} | {'Mean P':<8} | {'Std P':<8}")
        for model, m in stock_data["calibration"].items():
            print(f"{model:<18} | {m['brier']:>7.4f} | {m['log_loss']:>7.4f} | {m['ece']*100:>7.2f}% | {m['mean_p']:>7.4f} | {m['std_p']:>7.4f}")

    print("\n================================================================================")
    print("THRESHOLD SENSITIVITY (CALIBRATED PROBABILITY CONSENSUS)")
    print("================================================================================")
    print(f"{'Threshold':<20} | {'Cov%':<6} | {'ActAcc%':<7} | {'BuyP%':<6} | {'SellP%':<6} | {'CumRet%':<8} | {'Sharpe':<6}")
    print("-" * 70)
    for th, m in data["aggregate"]["threshold_sensitivity"].items():
        print(f"{th:<20} | {m['coverage']:>5.1f}% | {m['active_acc']:>6.1f}% | {m['buy_prec']:>5.1f}% | {m['sell_prec']:>5.1f}% | {m['cum_return']:>7.2f}% | {m['sharpe']:>6.2f}")

if __name__ == "__main__":
    main()
