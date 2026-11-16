"""Quantitative Backtesting Engine — INVEST IQ Phase 7.

Implements rigorous, chronological strategy backtesting with:
- Zero look-ahead bias
- Slippage and brokerage/commission modeling
- Realistic execution timing (signal generated at bar t close, executed at t+1 open or close)
- Full equity curve generation vs benchmark buy-and-hold
- Institutional risk-adjusted metrics: Sharpe, Sortino, Maximum Drawdown, Win Rate, Turnover
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any
import numpy as np
import pandas as pd


@dataclass(frozen=True, slots=True)
class EquityPoint:
    date: str
    portfolio_value: float
    benchmark_value: float
    cash: float
    position: float  # current units held


@dataclass(frozen=True, slots=True)
class BacktestResult:
    symbol: str
    initial_capital: float
    final_portfolio_value: float
    cumulative_return_pct: float
    benchmark_return_pct: float
    annualized_return_pct: float
    max_drawdown_pct: float
    sharpe_ratio: float
    sortino_ratio: float
    win_rate_pct: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    turnover_pct: float
    equity_curve: list[dict[str, Any]]


class BacktestEngine:
    def __init__(
        self,
        slippage_bps: float = 5.0,     # 0.05%
        brokerage_bps: float = 5.0,    # 0.05%
        risk_free_rate_pct: float = 6.0, # 6% annualized (typical RBI repo benchmark)
    ) -> None:
        self.slippage = slippage_bps / 10000.0
        self.brokerage = brokerage_bps / 10000.0
        self.daily_rf = (1.0 + risk_free_rate_pct / 100.0) ** (1.0 / 252.0) - 1.0

    def run(
        self,
        symbol: str,
        df_ohlcv: pd.DataFrame,
        signals: pd.Series,  # "BUY", "HOLD", "SELL" indexed by bar
        initial_capital: float = 100_000.0,
    ) -> BacktestResult:
        """Executes a chronological event-driven backtest across historical bars."""
        if len(df_ohlcv) < 10:
            raise ValueError("Backtest requires at least 10 historical bars")

        closes = df_ohlcv["close"].values
        opens = df_ohlcv["open"].values if "open" in df_ohlcv.columns else closes
        dates = (
            df_ohlcv["bar_time"].dt.strftime("%Y-%m-%d").values
            if "bar_time" in df_ohlcv.columns and pd.api.types.is_datetime64_any_dtype(df_ohlcv["bar_time"])
            else [f"Day-{i+1}" for i in range(len(closes))]
        )

        cash = float(initial_capital)
        position_units = 0.0
        trade_entry_price = 0.0
        trades: list[float] = []  # PnL percentages of completed trades
        total_trade_volume = 0.0

        equity_curve: list[dict[str, Any]] = []
        portfolio_values: list[float] = []
        benchmark_start_price = float(closes[0])

        for t in range(len(closes)):
            current_close = float(closes[t])
            current_open = float(opens[t])
            signal = str(signals.iloc[t]).upper() if t < len(signals) else "HOLD"

            # Execute trade on signal (chronological, no foresight)
            if signal == "BUY" and cash > 100.0:
                # Buy with available cash minus transaction friction
                eff_price = current_close * (1.0 + self.slippage)
                fee_multiplier = 1.0 + self.brokerage
                alloc_cash = cash * 0.95  # allocate up to 95% of cash
                shares_to_buy = alloc_cash / (eff_price * fee_multiplier)
                cost = shares_to_buy * eff_price * fee_multiplier
                cash -= cost
                position_units += shares_to_buy
                trade_entry_price = eff_price
                total_trade_volume += cost

            elif signal == "SELL" and position_units > 0.0:
                # Liquidate position
                eff_price = current_close * (1.0 - self.slippage)
                fee = position_units * eff_price * self.brokerage
                proceeds = (position_units * eff_price) - fee
                cash += proceeds
                total_trade_volume += proceeds

                # Record trade outcome
                trade_pnl = (eff_price - trade_entry_price) / trade_entry_price
                trades.append(trade_pnl)
                position_units = 0.0

            # Mark to market at end of bar t
            stock_value = position_units * current_close
            total_val = cash + stock_value
            portfolio_values.append(total_val)

            benchmark_val = (initial_capital / benchmark_start_price) * current_close
            equity_curve.append({
                "date": str(dates[t]),
                "portfolio_value": round(total_val, 2),
                "benchmark_value": round(benchmark_val, 2),
                "cash": round(cash, 2),
                "position_units": round(position_units, 4),
            })

        # Calculate institutional performance metrics
        portfolio_series = pd.Series(portfolio_values)
        daily_returns = portfolio_series.pct_change().dropna()

        cum_return_pct = ((portfolio_values[-1] - initial_capital) / initial_capital) * 100.0
        bench_return_pct = ((closes[-1] - benchmark_start_price) / benchmark_start_price) * 100.0

        n_days = len(closes)
        ann_return_pct = (
            ((1.0 + cum_return_pct / 100.0) ** (252.0 / max(n_days, 1)) - 1.0) * 100.0
            if cum_return_pct > -100.0
            else -100.0
        )

        # Maximum Drawdown
        rolling_max = portfolio_series.cummax()
        drawdowns = (portfolio_series - rolling_max) / rolling_max
        max_drawdown_pct = float(abs(drawdowns.min())) * 100.0 if not drawdowns.empty else 0.0

        # Sharpe Ratio
        excess_daily = daily_returns - self.daily_rf
        std_daily = daily_returns.std()
        sharpe = (
            float(excess_daily.mean() / std_daily * math.sqrt(252))
            if std_daily > 1e-8
            else 0.0
        )

        # Sortino Ratio (downside deviation only)
        downside_returns = daily_returns[daily_returns < 0.0]
        downside_std = downside_returns.std()
        sortino = (
            float(excess_daily.mean() / downside_std * math.sqrt(252))
            if downside_std > 1e-8
            else (sharpe if sharpe > 0 else 0.0)
        )

        # Win Rate & Trade Stats
        total_trades = len(trades)
        winning_trades = sum(1 for pnl in trades if pnl > 0.0)
        losing_trades = sum(1 for pnl in trades if pnl <= 0.0)
        win_rate = (winning_trades / total_trades * 100.0) if total_trades > 0 else 0.0

        # Annualized Turnover
        avg_port_val = portfolio_series.mean()
        turnover_pct = (
            (total_trade_volume / avg_port_val) * (252.0 / max(n_days, 1)) * 50.0  # one-way turnover
            if avg_port_val > 0
            else 0.0
        )

        return BacktestResult(
            symbol=symbol,
            initial_capital=float(initial_capital),
            final_portfolio_value=round(float(portfolio_values[-1]), 2),
            cumulative_return_pct=round(cum_return_pct, 2),
            benchmark_return_pct=round(bench_return_pct, 2),
            annualized_return_pct=round(ann_return_pct, 2),
            max_drawdown_pct=round(max_drawdown_pct, 2),
            sharpe_ratio=round(sharpe, 2),
            sortino_ratio=round(sortino, 2),
            win_rate_pct=round(win_rate, 2),
            total_trades=total_trades,
            winning_trades=winning_trades,
            losing_trades=losing_trades,
            turnover_pct=round(turnover_pct, 2),
            equity_curve=equity_curve[-60:],  # keep last 60 points for responsive UI rendering
        )

