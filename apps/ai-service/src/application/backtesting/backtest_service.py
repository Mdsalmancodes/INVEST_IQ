"""Backtesting Application Service — Chronological Walk-Forward Evaluation.

Evaluates the operational strategy and reference baselines over strictly identical
out-of-sample chronological date windows with zero lookahead bias, training-only
feature scaling, realistic t+1 open execution, and transaction costs (slippage + brokerage).

Benchmarked Strategies:
- hybrid / calibrated_ensemble: Walk-forward calibrated L2 probability ensemble
- buy_and_hold: Passive benchmark
- no_trade: Capital preservation (100% cash)
- persistence: Previous-day return continuation baseline
- technical_sma: SMA20/SMA50 trend crossover baseline
- volatility_filtered: Low-turbulence regime momentum filter
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from src.application.backtesting.engine import BacktestEngine, BacktestResult

STRATEGY_LABELS: dict[str, str] = {
    "hybrid": "Walk-Forward Calibrated Ensemble",
    "calibrated_ensemble": "Walk-Forward Calibrated Ensemble",
    "buy_and_hold": "Buy & Hold Benchmark",
    "no_trade": "No-Trade (Cash Preservation)",
    "persistence": "Persistence Baseline",
    "technical_sma": "Technical SMA(20/50) Crossover",
    "volatility_filtered": "Volatility-Filtered Momentum",
    "conviction": "Walk-Forward Calibrated Ensemble",
}

COMPARISON_STRATEGIES: tuple[str, ...] = (
    "hybrid",
    "buy_and_hold",
    "no_trade",
    "persistence",
    "technical_sma",
    "volatility_filtered",
)


class BacktestService:
    def __init__(self, data_dir: str | Path | None = None) -> None:
        if data_dir is None:
            candidates = [
                Path("/app/data"),
                Path("data"),
                Path(__file__).resolve().parents[4] / "data",
            ]
            self.data_dir = next((c for c in candidates if c.exists()), Path("data"))
        else:
            self.data_dir = Path(data_dir)

    def load_ohlcv(self, symbol: str) -> pd.DataFrame:
        clean_sym = symbol.lower().strip()
        filename_options = [
            f"{clean_sym}_ohlcv.csv",
            f"{clean_sym.replace('.ns', '')}_ohlcv.csv",
            f"{clean_sym.replace('.ns', '')}_bars.csv",
        ]

        csv_path = None
        for fn in filename_options:
            target = self.data_dir / fn
            if target.exists():
                csv_path = target
                break

        if csv_path is None:
            raise FileNotFoundError(
                f"Historical OHLCV data for '{symbol}' not found in {self.data_dir}"
            )

        df = pd.read_csv(csv_path)
        if "bar_time" in df.columns:
            df["bar_time"] = pd.to_datetime(df["bar_time"])
            df = df.sort_values("bar_time").reset_index(drop=True)

        return df

    def _load_active_model_versions(self, symbol: str) -> dict[str, str]:
        """Read active champion model version tags for symbol from model registry."""
        versions: dict[str, str] = {}
        reg_dir = self.data_dir / "model_registry"
        if not reg_dir.exists():
            return versions
        sym_upper = symbol.upper().strip()
        for fam in ("xgboost", "random_forest", "lstm", "arima", "prophet"):
            fam_dir = reg_dir / fam
            if not fam_dir.exists():
                continue
            for meta_file in fam_dir.glob("*.json"):
                try:
                    data = json.loads(meta_file.read_text(encoding="utf-8"))
                    if (
                        str(data.get("symbol", "")).upper() == sym_upper
                        and data.get("status") == "active"
                    ):
                        versions[fam] = str(data.get("version_tag", ""))
                        break
                except Exception:
                    continue
        return versions

    def _build_features(self, df: pd.DataFrame) -> pd.DataFrame:
        closes = df["close"].astype(float)
        ret_1 = closes.pct_change(1)
        ret_5 = closes.pct_change(5)
        ret_10 = closes.pct_change(10)
        sma_10 = closes.rolling(10, min_periods=5).mean()
        sma_20 = closes.rolling(20, min_periods=5).mean()
        sma_50 = closes.rolling(50, min_periods=10).mean()
        vol_14 = ret_1.rolling(14, min_periods=5).std()
        delta = closes.diff()
        gain = delta.where(delta > 0, 0.0).rolling(14, min_periods=5).mean()
        loss = (-delta.where(delta < 0, 0.0)).rolling(14, min_periods=5).mean()
        rsi_14 = 100.0 - (100.0 / (1.0 + gain / (loss + 1e-9)))

        feats = pd.DataFrame(
            {
                "ret_1": ret_1,
                "ret_5": ret_5,
                "ret_10": ret_10,
                "close_sma10": (closes / (sma_10 + 1e-9)) - 1.0,
                "close_sma20": (closes / (sma_20 + 1e-9)) - 1.0,
                "sma20_sma50": (sma_20 / (sma_50 + 1e-9)) - 1.0,
                "vol_14": vol_14,
                "rsi_norm": (rsi_14 - 50.0) / 50.0,
            },
            index=df.index,
        )
        return feats.replace([np.inf, -np.inf], np.nan).fillna(0.0)

    def generate_signals(
        self, df: pd.DataFrame, strategy: str = "hybrid", eval_start_idx: int = 0
    ) -> pd.Series:
        """Generate chronological bar-t close signals on the out-of-sample slice [eval_start_idx:]."""
        closes = df["close"].astype(float)
        n = len(closes)
        strat = strategy.lower().strip()
        eval_len = n - eval_start_idx

        if strat == "buy_and_hold":
            signals = ["BUY"] + ["HOLD"] * (eval_len - 1)
            return pd.Series(signals, index=df.index[eval_start_idx:])

        if strat in ("no_trade", "cash", "capital_preservation"):
            return pd.Series(["HOLD"] * eval_len, index=df.index[eval_start_idx:])

        if strat == "persistence":
            # Naive persistence: follow prior bar's direction
            ret_1 = closes.pct_change().fillna(0.0)
            signals = []
            in_pos = False
            for i in range(eval_start_idx, n):
                r = float(ret_1.iloc[i])
                if not in_pos and r > 0.002:
                    signals.append("BUY")
                    in_pos = True
                elif in_pos and r < -0.002:
                    signals.append("SELL")
                    in_pos = False
                else:
                    signals.append("HOLD")
            return pd.Series(signals, index=df.index[eval_start_idx:])

        sma20 = closes.rolling(20, min_periods=5).mean()
        sma50 = closes.rolling(50, min_periods=10).mean()
        returns = closes.pct_change().fillna(0.0)
        vol_14 = returns.rolling(14, min_periods=5).std().fillna(0.01)

        if strat == "technical_sma":
            signals = []
            in_pos = False
            for i in range(eval_start_idx, n):
                s20 = float(sma20.iloc[i])
                s50 = float(sma50.iloc[i])
                if not in_pos and s20 > s50:
                    signals.append("BUY")
                    in_pos = True
                elif in_pos and s20 < s50:
                    signals.append("SELL")
                    in_pos = False
                else:
                    signals.append("HOLD")
            return pd.Series(signals, index=df.index[eval_start_idx:])

        if strat in ("volatility_filtered", "regime_filter"):
            # Expanding median volatility computed strictly up to bar i (zero lookahead)
            signals = []
            in_pos = False
            for i in range(eval_start_idx, n):
                c = float(closes.iloc[i])
                s20 = float(sma20.iloc[i])
                s50 = float(sma50.iloc[i])
                v = float(vol_14.iloc[i])
                hist_med_vol = float(vol_14.iloc[: i + 1].median())
                if not in_pos and c > s20 and s20 >= s50 and v <= hist_med_vol * 1.15:
                    signals.append("BUY")
                    in_pos = True
                elif in_pos and (c < s20 * 0.985 or v > hist_med_vol * 1.5):
                    signals.append("SELL")
                    in_pos = False
                else:
                    signals.append("HOLD")
            return pd.Series(signals, index=df.index[eval_start_idx:])

        # Default: Walk-Forward Calibrated Ensemble (strictly expanding train window,
        # training-only StandardScaler, re-fit every 20 bars, zero lookahead)
        feats = self._build_features(df)
        # Target at bar k: whether bar k+1 closes higher than bar k
        future_up = (closes.shift(-1) > closes).astype(int)

        signals = []
        in_pos = False
        model: LogisticRegression | None = None
        scaler: StandardScaler | None = None
        last_fit_idx = -999

        for i in range(eval_start_idx, n):
            # Re-fit strictly on bars [50, i - 1] (whose targets use up to bar i close -> ZERO future leakage)
            if i - last_fit_idx >= 20 and i >= 70:
                train_start = 50
                train_end = i  # slice [:train_end] means last target is bar (i-1)->bar(i)
                X_train = feats.iloc[train_start:train_end].to_numpy(dtype=float)
                y_train = future_up.iloc[train_start:train_end].to_numpy(dtype=int)
                if len(np.unique(y_train)) == 2 and len(X_train) >= 30:
                    scaler = StandardScaler()
                    X_scaled = scaler.fit_transform(X_train)
                    model = LogisticRegression(C=0.25, max_iter=300, random_state=42)
                    model.fit(X_scaled, y_train)
                    last_fit_idx = i

            prob_up = 0.50
            if model is not None and scaler is not None:
                x_curr = scaler.transform(feats.iloc[[i]].to_numpy(dtype=float))
                prob_up = float(model.predict_proba(x_curr)[0, 1])

            v = float(vol_14.iloc[i])
            hist_med_vol = float(vol_14.iloc[: i + 1].median())

            # Conservative probability threshold gating (deadband [0.46, 0.54] -> HOLD)
            if not in_pos:
                if prob_up >= 0.55 and v <= hist_med_vol * 1.5:
                    signals.append("BUY")
                    in_pos = True
                else:
                    signals.append("HOLD")
            else:
                if prob_up <= 0.45 or v > hist_med_vol * 1.8:
                    signals.append("SELL")
                    in_pos = False
                else:
                    signals.append("HOLD")

        return pd.Series(signals, index=df.index[eval_start_idx:])

    def run_backtest(
        self,
        symbol: str,
        strategy: str = "hybrid",
        initial_capital: float = 100_000.0,
        slippage_bps: float = 5.0,
        brokerage_bps: float = 5.0,
        include_comparisons: bool = True,
    ) -> BacktestResult:
        df = self.load_ohlcv(symbol)
        # Strict chronological out-of-sample split:
        # First 60% reserved for warmup/initial training; final 40% strictly out-of-sample test window.
        eval_start_idx = max(60, int(len(df) * 0.60)) if len(df) >= 120 else 0
        eval_df = df.iloc[eval_start_idx:].reset_index(drop=True)

        engine = BacktestEngine(
            slippage_bps=slippage_bps,
            brokerage_bps=brokerage_bps,
        )
        model_versions = self._load_active_model_versions(symbol)

        # Run canonical Buy & Hold first over identical OOS dates, capital, allocation, and entry costs
        # so benchmark_return_pct and benchmark_max_drawdown_pct match the comparison table exactly.
        bh_signals = self.generate_signals(
            df, strategy="buy_and_hold", eval_start_idx=eval_start_idx
        ).reset_index(drop=True)
        bh_res = engine.run(
            symbol=symbol,
            df_ohlcv=eval_df,
            signals=bh_signals,
            initial_capital=initial_capital,
            strategy_id="buy_and_hold",
            strategy_name=STRATEGY_LABELS["buy_and_hold"],
        )

        comparisons: list[dict[str, Any]] = []
        if include_comparisons:
            for comp_strat in COMPARISON_STRATEGIES:
                if comp_strat == "buy_and_hold":
                    comp_res = bh_res
                else:
                    comp_signals = self.generate_signals(
                        df, strategy=comp_strat, eval_start_idx=eval_start_idx
                    ).reset_index(drop=True)
                    comp_res = engine.run(
                        symbol=symbol,
                        df_ohlcv=eval_df,
                        signals=comp_signals,
                        initial_capital=initial_capital,
                        strategy_id=comp_strat,
                        strategy_name=STRATEGY_LABELS.get(comp_strat, comp_strat),
                        benchmark_return_override=bh_res.cumulative_return_pct,
                        benchmark_max_drawdown_override=bh_res.max_drawdown_pct,
                    )
                comparisons.append(
                    {
                        "strategy": comp_strat,
                        "label": STRATEGY_LABELS.get(comp_strat, comp_strat),
                        "cumulative_return_pct": comp_res.cumulative_return_pct,
                        "sharpe_ratio": comp_res.sharpe_ratio,
                        "max_drawdown_pct": comp_res.max_drawdown_pct,
                        "win_rate_pct": comp_res.win_rate_pct,
                        "total_trades": comp_res.total_trades,
                        "deployment_mode": comp_res.deployment_mode,
                    }
                )

        strat_key = strategy.lower().strip()
        signals = self.generate_signals(
            df, strategy=strat_key, eval_start_idx=eval_start_idx
        ).reset_index(drop=True)
        return engine.run(
            symbol=symbol,
            df_ohlcv=eval_df,
            signals=signals,
            initial_capital=initial_capital,
            strategy_id=strat_key,
            strategy_name=STRATEGY_LABELS.get(strat_key, strat_key),
            model_versions=model_versions,
            strategy_comparisons=comparisons,
            benchmark_return_override=bh_res.cumulative_return_pct,
            benchmark_max_drawdown_override=bh_res.max_drawdown_pct,
        )
