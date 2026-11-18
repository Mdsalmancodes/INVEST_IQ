"""Unit tests for BacktestEngine — Phase 7 Professional Backtesting.

Deterministic tests for:
1. All-HOLD strategy preserves capital with zero trades and zero drawdown.
2. Perfect BUY/SELL strategy on monotonic up-trend generates positive Sharpe and gains.
3. Transaction costs and slippage strictly reduce net proceeds compared to frictionless.
4. Max drawdown accurately computes peak-to-trough drop.
"""

from __future__ import annotations

import pandas as pd
import pytest

from src.application.backtesting.engine import BacktestEngine


def make_ohlcv_series(closes: list[float]) -> pd.DataFrame:
    return pd.DataFrame({
        "open": closes,
        "high": [c * 1.01 for c in closes],
        "low": [c * 0.99 for c in closes],
        "close": closes,
        "volume": [10000] * len(closes),
    })


def test_all_hold_strategy_preserves_capital():
    closes = [100.0, 105.0, 95.0, 110.0, 90.0, 100.0, 105.0, 98.0, 102.0, 100.0]
    df = make_ohlcv_series(closes)
    signals = pd.Series(["HOLD"] * len(closes))

    engine = BacktestEngine(slippage_bps=5.0, brokerage_bps=5.0)
    result = engine.run("TEST.NS", df, signals, initial_capital=50000.0)

    assert result.final_portfolio_value == 50000.0
    assert result.cumulative_return_pct == 0.0
    assert result.total_trades == 0
    assert result.max_drawdown_pct == 0.0


def test_monotonic_uptrend_buy_and_hold():
    closes = [100.0 + i * 5.0 for i in range(20)]  # 100 to 195
    df = make_ohlcv_series(closes)
    # Buy on day 0, hold thereafter
    signals = pd.Series(["BUY"] + ["HOLD"] * 19)

    engine = BacktestEngine(slippage_bps=0.0, brokerage_bps=0.0)
    result = engine.run("UPTREND.NS", df, signals, initial_capital=10000.0)

    assert result.cumulative_return_pct > 80.0
    assert result.sharpe_ratio > 1.0
    assert result.max_drawdown_pct == 0.0


def test_transaction_costs_reduce_returns():
    closes = [100.0, 110.0, 105.0, 115.0, 110.0, 120.0, 115.0, 125.0, 120.0, 130.0]
    df = make_ohlcv_series(closes)
    signals = pd.Series(["BUY"] + ["HOLD"] * 9)

    frictionless = BacktestEngine(slippage_bps=0.0, brokerage_bps=0.0).run("F.NS", df, signals, 10000.0)
    with_friction = BacktestEngine(slippage_bps=10.0, brokerage_bps=10.0).run("W.NS", df, signals, 10000.0)

    assert with_friction.final_portfolio_value < frictionless.final_portfolio_value
    assert with_friction.cumulative_return_pct < frictionless.cumulative_return_pct


def test_max_drawdown_calculation():
    # Price rises from 100 to 200, then crashes to 100 (-50% DD), then recovers to 150
    closes = [100.0, 120.0, 150.0, 200.0, 180.0, 140.0, 100.0, 120.0, 140.0, 150.0]
    df = make_ohlcv_series(closes)
    signals = pd.Series(["BUY"] + ["HOLD"] * 9)

    engine = BacktestEngine(slippage_bps=0.0, brokerage_bps=0.0)
    result = engine.run("CRASH.NS", df, signals, initial_capital=10000.0)

    # Next-bar open execution (zero lookahead): signal at bar 0 executes at bar 1 open (120.0).
    # 95% alloc = 9,500 / 120 = 79.1667 shares + 500 cash.
    # Peak @ 200 = 16,333.33; trough @ 100 = 8,416.67; DD = (16,333.33 - 8,416.67) / 16,333.33 = 48.47%.
    assert abs(result.max_drawdown_pct - 48.47) < 0.1
