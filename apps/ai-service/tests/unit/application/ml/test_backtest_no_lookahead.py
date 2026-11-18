"""Mathematical & Empirical Zero-Lookahead Proof Tests for BacktestService and BacktestEngine."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.application.backtesting.backtest_service import BacktestService
from src.application.backtesting.engine import BacktestEngine


def _make_synthetic_ohlcv(n: int = 240, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2025-01-01", periods=n)
    rets = rng.normal(0.0004, 0.015, size=n)
    closes = 1000.0 * np.cumprod(1.0 + rets)
    opens = closes * (1.0 + rng.normal(0.0, 0.003, size=n))
    highs = np.maximum(opens, closes) * 1.008
    lows = np.minimum(opens, closes) * 0.992
    volumes = rng.integers(1_000_000, 5_000_000, size=n)
    return pd.DataFrame(
        {
            "bar_time": dates,
            "open": opens,
            "high": highs,
            "low": lows,
            "close": closes,
            "volume": volumes,
        }
    )


class TestBacktestZeroLookaheadAndReconciliation:
    def test_future_price_perturbation_never_alters_past_signals(self) -> None:
        """Causal invariance proof: modifying prices strictly after bar k
        must produce bit-for-bit identical signals for all bars <= k."""
        svc = BacktestService()
        df_base = _make_synthetic_ohlcv(240)
        eval_start_idx = int(len(df_base) * 0.60)
        cutoff_bar = eval_start_idx + 40  # midpoint inside OOS window

        df_perturbed = df_base.copy()
        for col in ("open", "high", "low", "close"):
            df_perturbed.loc[cutoff_bar + 1 :, col] = (
                df_perturbed.loc[cutoff_bar + 1 :, col] * 4.0
            )

        for strategy in ("hybrid", "volatility_filtered", "technical_sma", "persistence"):
            sig_base = svc.generate_signals(
                df_base, strategy=strategy, eval_start_idx=eval_start_idx
            )
            sig_pert = svc.generate_signals(
                df_perturbed, strategy=strategy, eval_start_idx=eval_start_idx
            )
            prefix_len = cutoff_bar - eval_start_idx + 1
            assert list(sig_base.iloc[:prefix_len]) == list(sig_pert.iloc[:prefix_len]), (
                f"Lookahead bias detected in strategy={strategy!r}!"
            )

    def test_buy_and_hold_reconciles_identically_across_benchmark_and_table(
        self, tmp_path
    ) -> None:
        """Verify Buy & Hold return and max drawdown match identically between
        BacktestResult benchmark fields and the Buy & Hold comparison row."""
        df = _make_synthetic_ohlcv(200)
        csv_path = tmp_path / "test.ns_ohlcv.csv"
        df.to_csv(csv_path, index=False)

        svc = BacktestService(data_dir=tmp_path)
        res = svc.run_backtest("TEST.NS", strategy="hybrid")

        bh_row = next(
            row for row in res.strategy_comparisons if row["strategy"] == "buy_and_hold"
        )
        assert res.benchmark_return_pct == bh_row["cumulative_return_pct"]
        assert res.benchmark_max_drawdown_pct == bh_row["max_drawdown_pct"]

    def test_engine_executes_bar_t_signal_at_bar_t_plus_1_open(self) -> None:
        """A BUY signal emitted at bar 0 close must execute at bar 1 OPEN,
        leaving position_units == 0 on bar 0."""
        df = _make_synthetic_ohlcv(20)
        signals = pd.Series(["BUY"] + ["HOLD"] * 19, index=df.index)
        engine = BacktestEngine(slippage_bps=5.0, brokerage_bps=5.0)
        res = engine.run("TEST.NS", df, signals, initial_capital=100_000.0)

        assert res.equity_curve[0]["position_units"] == 0.0
        assert res.equity_curve[1]["position_units"] > 0.0

