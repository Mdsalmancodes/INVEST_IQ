"""PortfolioRiskCalculationService — Value at Risk (VaR) and Portfolio Risk Calculations.

Per VTU submitted major project specifications and Phase 10 risk requirements:
1. Historical Empirical VaR at 95% confidence level (5th percentile of empirical returns).
2. Parametric (Gaussian) VaR at 95% confidence level (Z = 1.6448536).
3. Historical Conditional Value at Risk (CVaR) / Expected Shortfall (ES) at 95%.
4. Annualized Portfolio Volatility (std * sqrt(252)).
5. Monetary Risk (scaled by total priced portfolio market value).
6. Percentage Risk (% of portfolio).
7. Asset risk weights and holdings contributions.
8. Insufficient data guards (minimum 30 historical return observations).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence

import numpy as np

from src.application.portfolio.calculation_service import PortfolioSummary
from src.domain.market_data.entities import Interval
from src.domain.market_data.repositories import (
    InstrumentRepository,
    OhlcvBarQuery,
    OhlcvBarRepository,
)
from src.domain.portfolio.entities import Portfolio
from src.domain.portfolio.value_objects import InstrumentId


@dataclass(frozen=True, slots=True)
class AssetRiskDetail:
    symbol: str
    weight_pct: float
    market_value: Decimal
    quantity: Decimal


@dataclass(frozen=True, slots=True)
class PortfolioRiskResult:
    portfolio_id: str
    status: str  # "ready" | "insufficient_data" | "empty"
    confidence_level: float = 0.95
    historical_var_95_pct: float | None = None
    parametric_var_95_pct: float | None = None
    historical_cvar_95_pct: float | None = None
    daily_volatility_pct: float | None = None
    portfolio_volatility_pct: float | None = None  # Annualized volatility (backward compat)
    annualized_volatility_pct: float | None = None
    historical_var_95_monetary: Decimal | None = None
    parametric_var_95_monetary: Decimal | None = None
    historical_cvar_95_monetary: Decimal | None = None
    hhi_index: float | None = None
    hhi_status: str | None = None
    max_drawdown_pct: float | None = None
    correlation_matrix: dict[str, dict[str, float]] | None = None
    total_portfolio_value: Decimal = Decimal("0.00")
    base_currency: str = "INR"
    assets: tuple[AssetRiskDetail, ...] = ()
    message: str | None = None


_Z_95 = 1.6448536269514722
_TRADING_DAYS_PER_YEAR = 252
_MIN_OBSERVATIONS = 30


class PortfolioRiskCalculationService:
    def __init__(
        self,
        ohlcv_bar_repository: OhlcvBarRepository,
        instrument_repository: InstrumentRepository | None = None,
    ) -> None:
        self._ohlcv_repo = ohlcv_bar_repository
        self._instrument_repo = instrument_repository

    async def compute_risk(
        self,
        portfolio: Portfolio,
        summary: PortfolioSummary,
    ) -> PortfolioRiskResult:
        if summary.cash_balance.amount < Decimal("0.00"):
            return PortfolioRiskResult(
                portfolio_id=str(portfolio.id),
                status="unsupported_configuration",
                total_portfolio_value=Decimal("0.00"),
                base_currency=portfolio.base_currency,
                message="Unsupported portfolio configuration: negative cash balance is not supported in long-only risk modeling.",
            )

        active_holdings = [
            h
            for h in summary.holdings
            if h.market_value is not None and h.market_value.amount > Decimal("0")
        ]

        total_stock_val = sum((h.market_value.amount for h in active_holdings), Decimal("0"))
        cash_balance = max(Decimal("0.00"), summary.cash_balance.amount)
        total_val = total_stock_val + cash_balance

        if total_val <= Decimal("0"):
            return PortfolioRiskResult(
                portfolio_id=str(portfolio.id),
                status="empty",
                total_portfolio_value=Decimal("0.00"),
                base_currency=portfolio.base_currency,
                message="Portfolio has zero value and no holdings to compute Value at Risk.",
            )

        # Build asset weights relative to TOTAL portfolio value (stocks + cash)
        asset_details: list[AssetRiskDetail] = []
        for h in active_holdings:
            assert h.market_value is not None
            weight = float((h.market_value.amount / total_val) * Decimal("100"))
            sym = h.symbol or str(h.instrument_id)[:8]
            asset_details.append(
                AssetRiskDetail(
                    symbol=sym,
                    weight_pct=round(weight, 4),
                    market_value=h.market_value.amount,
                    quantity=h.quantity,
                )
            )

        # If cash balance is present, include CASH asset detail
        if cash_balance > Decimal("0"):
            cash_weight = float((cash_balance / total_val) * Decimal("100"))
            asset_details.append(
                AssetRiskDetail(
                    symbol="CASH",
                    weight_pct=round(cash_weight, 4),
                    market_value=cash_balance,
                    quantity=cash_balance,
                )
            )

        # Case: All-cash portfolio (no active risky stock holdings)
        if not active_holdings or total_stock_val <= Decimal("0"):
            return PortfolioRiskResult(
                portfolio_id=str(portfolio.id),
                status="ready",
                confidence_level=0.95,
                historical_var_95_pct=0.0,
                parametric_var_95_pct=0.0,
                historical_cvar_95_pct=0.0,
                daily_volatility_pct=0.0,
                portfolio_volatility_pct=0.0,
                annualized_volatility_pct=0.0,
                historical_var_95_monetary=Decimal("0.00"),
                parametric_var_95_monetary=Decimal("0.00"),
                historical_cvar_95_monetary=Decimal("0.00"),
                hhi_index=0.0,
                hhi_status="diversified",
                max_drawdown_pct=0.0,
                correlation_matrix={},
                total_portfolio_value=total_val,
                base_currency=portfolio.base_currency,
                assets=tuple(asset_details),
                message="All-cash portfolio: risk and volatility are zero.",
            )

        # Compute Herfindahl-Hirschman Concentration Index (HHI) across stock holdings
        stock_weights = [
            float((h.market_value.amount / total_stock_val) * Decimal("100"))
            for h in active_holdings
        ]
        hhi = sum(w * w for w in stock_weights)
        if hhi < 1500.0:
            hhi_status = "diversified"
        elif hhi <= 2500.0:
            hhi_status = "moderately_concentrated"
        else:
            hhi_status = "highly_concentrated"
        hhi_index = round(hhi, 2)

        # Fetch daily bars for each stock holding
        returns_by_sym: dict[str, dict[str, float]] = {}
        for h in active_holdings:
            sym = h.symbol or str(h.instrument_id)
            bars = await self._ohlcv_repo.query(
                OhlcvBarQuery(
                    instrument_id=h.instrument_id,
                    interval=Interval.ONE_DAY,
                    limit=300,
                )
            )
            if len(bars) >= 2:
                sorted_bars = sorted(bars, key=lambda b: b.bar_time)
                ret_map: dict[str, float] = {}
                for idx in range(1, len(sorted_bars)):
                    prev_p = float(sorted_bars[idx - 1].close.amount)
                    curr_p = float(sorted_bars[idx].close.amount)
                    if prev_p > 0:
                        ret_map[sorted_bars[idx].bar_time.date().isoformat()] = (
                            curr_p - prev_p
                        ) / prev_p
                returns_by_sym[sym] = ret_map

        if not returns_by_sym:
            return PortfolioRiskResult(
                portfolio_id=str(portfolio.id),
                status="insufficient_data",
                hhi_index=hhi_index,
                hhi_status=hhi_status,
                total_portfolio_value=total_val,
                base_currency=portfolio.base_currency,
                assets=tuple(asset_details),
                message="Historical market price bars unavailable for stock holdings.",
            )

        # Align common dates across assets
        if len(returns_by_sym) == 1:
            sym = list(returns_by_sym.keys())[0]
            dates = sorted(returns_by_sym[sym].keys())
            h = active_holdings[0]
            w = float(h.market_value.amount / total_val)  # scaled by total portfolio value!
            portfolio_returns = [w * returns_by_sym[sym][d] for d in dates]
        else:
            all_date_sets = [set(m.keys()) for m in returns_by_sym.values()]
            common_dates = set.intersection(*all_date_sets) if all_date_sets else set()
            if len(common_dates) < _MIN_OBSERVATIONS:
                all_dates = sorted(set.union(*all_date_sets))
                common_dates = set(all_dates)

            dates = sorted(common_dates)
            portfolio_returns = []
            for d in dates:
                # Cash return is zero: r_cash = 0.0
                daily_p_ret = 0.0
                for h in active_holdings:
                    sym = h.symbol or str(h.instrument_id)
                    ret = returns_by_sym.get(sym, {}).get(d, 0.0)
                    w = float(h.market_value.amount / total_val)
                    daily_p_ret += w * ret
                portfolio_returns.append(daily_p_ret)

        if len(portfolio_returns) < _MIN_OBSERVATIONS:
            return PortfolioRiskResult(
                portfolio_id=str(portfolio.id),
                status="insufficient_data",
                hhi_index=hhi_index,
                hhi_status=hhi_status,
                total_portfolio_value=total_val,
                base_currency=portfolio.base_currency,
                assets=tuple(asset_details),
                message=f"Insufficient historical data bars ({len(portfolio_returns)} < {_MIN_OBSERVATIONS} required).",
            )

        returns_arr = np.array(portfolio_returns, dtype=float)
        std_daily = float(np.std(returns_arr, ddof=1))
        mean_daily = float(np.mean(returns_arr))

        # 1. Historical Empirical VaR (95%)
        var_5th_pct = float(np.percentile(returns_arr, 5.0))
        hist_var_95_pct = max(0.0, -var_5th_pct * 100.0)

        # 2. Parametric VaR (95%) (Gaussian assumption: Z * std - mean)
        param_var_95_pct = max(0.0, (_Z_95 * std_daily - mean_daily) * 100.0)

        # 3. Historical CVaR / Expected Shortfall (95%)
        tail_losses = returns_arr[returns_arr <= var_5th_pct]
        tail_mean = float(np.mean(tail_losses)) if len(tail_losses) > 0 else var_5th_pct
        hist_cvar_95_pct = max(0.0, -tail_mean * 100.0)

        # 4. Volatility: Daily and Annualized
        volatility_daily = std_daily * 100.0
        volatility_annualized = std_daily * math.sqrt(_TRADING_DAYS_PER_YEAR) * 100.0

        # 5. Monetary risk: exactly scaled by total portfolio value, strictly nonnegative
        hist_var_monetary = max(Decimal("0.00"), (total_val * Decimal(str(round(hist_var_95_pct, 4)))) / Decimal("100"))
        param_var_monetary = max(Decimal("0.00"), (total_val * Decimal(str(round(param_var_95_pct, 4)))) / Decimal("100"))
        hist_cvar_monetary = max(Decimal("0.00"), (total_val * Decimal(str(round(hist_cvar_95_pct, 4)))) / Decimal("100"))

        # 6. Pairwise Correlation Matrix across stock holdings
        corr_matrix: dict[str, dict[str, float]] = {}
        stock_symbols = [h.symbol or str(h.instrument_id) for h in active_holdings]
        for s1 in stock_symbols:
            corr_matrix[s1] = {}
            for s2 in stock_symbols:
                if s1 == s2:
                    corr_matrix[s1][s2] = 1.0
                elif s2 in corr_matrix and s1 in corr_matrix[s2]:
                    corr_matrix[s1][s2] = corr_matrix[s2][s1]
                else:
                    r1_map = returns_by_sym.get(s1, {})
                    r2_map = returns_by_sym.get(s2, {})
                    common_d = sorted(set(r1_map.keys()) & set(r2_map.keys()))
                    if len(common_d) >= 10:
                        v1 = np.array([r1_map[d] for d in common_d], dtype=float)
                        v2 = np.array([r2_map[d] for d in common_d], dtype=float)
                        s1_std, s2_std = np.std(v1, ddof=1), np.std(v2, ddof=1)
                        if s1_std > 1e-8 and s2_std > 1e-8:
                            val = float(np.corrcoef(v1, v2)[0, 1])
                            corr_matrix[s1][s2] = round(val, 4)
                        else:
                            corr_matrix[s1][s2] = 0.0
                    else:
                        corr_matrix[s1][s2] = 0.0

        # 7. Maximum Historical Portfolio Drawdown
        cum_ret = np.cumprod(1.0 + returns_arr)
        peak = np.maximum.accumulate(cum_ret)
        dd = (cum_ret - peak) / peak
        max_drawdown_pct = float(abs(np.min(dd))) * 100.0 if len(dd) > 0 else 0.0

        return PortfolioRiskResult(
            portfolio_id=str(portfolio.id),
            status="ready",
            confidence_level=0.95,
            historical_var_95_pct=round(hist_var_95_pct, 4),
            parametric_var_95_pct=round(param_var_95_pct, 4),
            historical_cvar_95_pct=round(hist_cvar_95_pct, 4),
            daily_volatility_pct=round(volatility_daily, 4),
            portfolio_volatility_pct=round(volatility_annualized, 4),
            annualized_volatility_pct=round(volatility_annualized, 4),
            historical_var_95_monetary=hist_var_monetary.quantize(Decimal("0.01")),
            parametric_var_95_monetary=param_var_monetary.quantize(Decimal("0.01")),
            historical_cvar_95_monetary=hist_cvar_monetary.quantize(Decimal("0.01")),
            hhi_index=hhi_index,
            hhi_status=hhi_status,
            max_drawdown_pct=round(max_drawdown_pct, 4),
            correlation_matrix=corr_matrix,
            total_portfolio_value=total_val,
            base_currency=portfolio.base_currency,
            assets=tuple(asset_details),
        )

