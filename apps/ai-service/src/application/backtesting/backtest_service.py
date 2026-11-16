"""Backtesting Application Service — Orchestrates strategy backtesting.

Loads historical market data for the target equity, applies strategy signal logic,
and executes the chronological BacktestEngine to produce institutional performance metrics.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any
import pandas as pd

from src.application.backtesting.engine import BacktestEngine, BacktestResult


class BacktestService:
    def __init__(self, data_dir: str | Path | None = None) -> None:
        if data_dir is None:
            # Check standard project locations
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

    def generate_signals(self, df: pd.DataFrame, strategy: str = "hybrid") -> pd.Series:
        closes = df["close"]
        n = len(closes)
        strat = strategy.lower().strip()

        if strat == "buy_and_hold":
            signals = ["BUY"] + ["HOLD"] * (n - 1)
            return pd.Series(signals, index=df.index)

        if strat in ("no_trade", "cash", "capital_preservation"):
            signals = ["HOLD"] * n
            return pd.Series(signals, index=df.index)

        # Technical indicator signals
        sma20 = closes.rolling(20, min_periods=5).mean()
        delta = closes.diff()
        gain = delta.where(delta > 0, 0.0).rolling(14, min_periods=5).mean()
        loss = (-delta.where(delta < 0, 0.0)).rolling(14, min_periods=5).mean()
        rs = gain / (loss + 1e-9)
        rsi = 100.0 - (100.0 / (1.0 + rs))

        # Returns and realized volatility for regime filtering
        returns = closes.pct_change()
        volatility_14 = returns.rolling(14, min_periods=5).std().fillna(0.01)
        med_vol = volatility_14.median()

        signals = []
        in_pos = False

        if strat in ("volatility_filtered", "regime_filter"):
            # Volatility-filtered strategy: only enters when market volatility is stable,
            # avoiding high-friction whipsaws during turbulent market regimes.
            for i in range(n):
                c = closes.iloc[i]
                s = sma20.iloc[i]
                r = rsi.iloc[i]
                v = volatility_14.iloc[i]

                if not in_pos:
                    if c > s and r > 52.0 and v <= med_vol * 1.2:
                        signals.append("BUY")
                        in_pos = True
                    else:
                        signals.append("HOLD")
                else:
                    if c < s or r < 45.0 or v > med_vol * 1.6:
                        signals.append("SELL")
                        in_pos = False
                    else:
                        signals.append("HOLD")
            return pd.Series(signals, index=df.index)

        if strat in ("probability_threshold", "conviction"):
            # Conviction threshold strategy: requires clear momentum alignment
            # before initiating directional exposure.
            for i in range(n):
                c = closes.iloc[i]
                s = sma20.iloc[i]
                r = rsi.iloc[i]

                if not in_pos:
                    if c > s * 1.01 and r > 55.0:
                        signals.append("BUY")
                        in_pos = True
                    else:
                        signals.append("HOLD")
                else:
                    if c < s * 0.99 and r < 45.0:
                        signals.append("SELL")
                        in_pos = False
                    else:
                        signals.append("HOLD")
            return pd.Series(signals, index=df.index)

        # Default: Adaptive Trend/Momentum Hybrid
        for i in range(n):
            c = closes.iloc[i]
            s = sma20.iloc[i]
            r = rsi.iloc[i]

            if not in_pos:
                if c > s and r > 50.0:
                    signals.append("BUY")
                    in_pos = True
                else:
                    signals.append("HOLD")
            else:
                if c < s and r < 45.0:
                    signals.append("SELL")
                    in_pos = False
                else:
                    signals.append("HOLD")

        return pd.Series(signals, index=df.index)

    def run_backtest(
        self,
        symbol: str,
        strategy: str = "hybrid",
        initial_capital: float = 100_000.0,
        slippage_bps: float = 5.0,
        brokerage_bps: float = 5.0,
    ) -> BacktestResult:
        df = self.load_ohlcv(symbol)
        signals = self.generate_signals(df, strategy=strategy)
        engine = BacktestEngine(
            slippage_bps=slippage_bps,
            brokerage_bps=brokerage_bps,
        )
        return engine.run(
            symbol=symbol,
            df_ohlcv=df,
            signals=signals,
            initial_capital=initial_capital,
        )

