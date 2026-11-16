"""Backtesting Router — Exposes strategy backtesting endpoints.

Endpoints:
- GET  /api/v1/ml/backtest/{symbol}
- POST /api/v1/ml/backtest/{symbol}/run
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from src.application.backtesting.backtest_service import BacktestService

router = APIRouter(
    prefix="/api/v1/ml/backtest",
    tags=["Backtesting"],
)

_service = BacktestService()


class BacktestRunRequest(BaseModel):
    strategy: str = Field(default="hybrid", description="Strategy name ('hybrid', 'buy_and_hold')")
    initial_capital: float = Field(default=100000.0, ge=1000.0, description="Initial investment capital")
    slippage_bps: float = Field(default=5.0, ge=0.0, description="Slippage in basis points")
    brokerage_bps: float = Field(default=5.0, ge=0.0, description="Brokerage commission in basis points")


@router.get(
    "/{symbol}",
    summary="Run or retrieve backtest for a specific symbol",
    response_model=dict[str, Any],
)
async def get_backtest(
    symbol: str,
    strategy: str = Query(default="hybrid", description="Strategy identifier"),
    initial_capital: float = Query(default=100000.0, ge=1000.0),
    slippage_bps: float = Query(default=5.0, ge=0.0),
    brokerage_bps: float = Query(default=5.0, ge=0.0),
) -> dict[str, Any]:
    try:
        result = _service.run_backtest(
            symbol=symbol,
            strategy=strategy,
            initial_capital=initial_capital,
            slippage_bps=slippage_bps,
            brokerage_bps=brokerage_bps,
        )
        return asdict(result)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Backtest execution failed: {exc}",
        ) from exc


@router.post(
    "/{symbol}/run",
    summary="Execute backtest via POST request",
    response_model=dict[str, Any],
)
async def run_backtest_endpoint(
    symbol: str,
    req: BacktestRunRequest,
) -> dict[str, Any]:
    try:
        result = _service.run_backtest(
            symbol=symbol,
            strategy=req.strategy,
            initial_capital=req.initial_capital,
            slippage_bps=req.slippage_bps,
            brokerage_bps=req.brokerage_bps,
        )
        return asdict(result)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Backtest execution failed: {exc}",
        ) from exc

