"""Unit tests for BacktestService and its integration with historical data."""

from __future__ import annotations

import pandas as pd
import pytest

from src.application.backtesting.backtest_service import BacktestService


def test_generate_signals_buy_and_hold():
    df = pd.DataFrame({
        "close": [100.0, 102.0, 105.0, 103.0, 108.0]
    })
    service = BacktestService()
    signals = service.generate_signals(df, strategy="buy_and_hold")
    assert len(signals) == 5
    assert signals.iloc[0] == "BUY"
    assert all(s == "HOLD" for s in signals.iloc[1:])


def test_generate_signals_hybrid():
    # Construct 30 bars with an uptrend followed by a downtrend
    prices = [100.0 + i * 2.0 for i in range(20)] + [140.0 - i * 3.0 for i in range(10)]
    df = pd.DataFrame({"close": prices})
    service = BacktestService()
    signals = service.generate_signals(df, strategy="hybrid")
    assert len(signals) == 30
    assert set(signals.unique()).issubset({"BUY", "HOLD", "SELL"})


def test_run_backtest_with_mock_ohlcv(tmp_path):
    # Create temporary CSV
    csv_file = tmp_path / "mock.ns_ohlcv.csv"
    data = {
        "bar_time": [f"2024-01-{i+1:02d} 10:00:00+00:00" for i in range(25)],
        "open": [100.0 + i for i in range(25)],
        "high": [102.0 + i for i in range(25)],
        "low": [99.0 + i for i in range(25)],
        "close": [101.0 + i for i in range(25)],
        "volume": [1000 for _ in range(25)],
    }
    pd.DataFrame(data).to_csv(csv_file, index=False)

    service = BacktestService(data_dir=tmp_path)
    res = service.run_backtest("MOCK.NS", strategy="buy_and_hold", initial_capital=50000.0)

    assert res.symbol == "MOCK.NS"
    assert res.initial_capital == 50000.0
    assert res.final_portfolio_value > 50000.0
    assert res.cumulative_return_pct > 0.0
    assert len(res.equity_curve) == 25


def test_generate_signals_no_trade():
    df = pd.DataFrame({"close": [100.0, 105.0, 110.0, 95.0, 90.0]})
    service = BacktestService()
    signals = service.generate_signals(df, strategy="no_trade")
    assert all(s == "HOLD" for s in signals)


def test_generate_signals_volatility_filtered():
    prices = [100.0 + i * 1.5 for i in range(25)] + [137.5 - i * 2.5 for i in range(15)]
    df = pd.DataFrame({"close": prices})
    service = BacktestService()
    signals = service.generate_signals(df, strategy="volatility_filtered")
    assert len(signals) == 40
    assert set(signals.unique()).issubset({"BUY", "HOLD", "SELL"})

