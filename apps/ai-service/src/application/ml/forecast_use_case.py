"""ForecastUseCase — backs the dedicated "Forecast" API endpoint.

Loads active registered LSTM, ARIMA, and Prophet models via ModelLoader
(inference-only — never retrains models on page refresh or GET requests).
Computes genuine statistical 95% prediction intervals derived from trailing
daily log-return volatility scaled by sqrt(horizon_days), and reports honest
diagnostic notes when Prophet's unanchored additive trend diverges from spot.
"""

from __future__ import annotations

import asyncio
import math
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

import numpy as np
import pandas as pd

from src.domain.ml.entities import Forecast, HorizonPoint
from src.domain.ml.exceptions import InsufficientDataError
from src.domain.ml.repositories import MarketDataRepository
from src.domain.ml.value_objects import Confidence, ModelVersionId
from src.infrastructure.ml.models.arima_model import ArimaModel
from src.infrastructure.ml.models.lstm_model import LstmModel
from src.infrastructure.ml.models.prophet_model import ProphetModel
from src.infrastructure.ml.models.prophet_model import is_available as prophet_is_available

FORECAST_HORIZONS = (1, 7, 30)
Z_SCORE_95 = 1.96


@dataclass(frozen=True, slots=True)
class ForecastCommand:
    symbol: str
    lookback_days: int = 400


@dataclass(frozen=True, slots=True)
class ForecastResult:
    symbol: str
    member_forecasts: tuple[Forecast, ...]
    excluded_models: tuple[str, ...]
    reference_price: float | None = None
    market_data_cutoff: str | None = None
    daily_volatility: float | None = None
    interval_methodology: str = (
        "Log-normal 95% prediction interval (z=1.96) using trailing daily log-return volatility scaled by sqrt(horizon)"
    )
    prophet_divergence_note: str | None = None


def _compute_daily_log_volatility(close_array: np.ndarray[Any, np.dtype[Any]]) -> float:
    """Compute realized daily log-return standard deviation (trailing up to 60 sessions)."""
    if len(close_array) < 5:
        return 0.015
    window = close_array[-61:] if len(close_array) > 61 else close_array
    safe = np.where(window > 0, window, np.nan)
    log_returns = np.diff(np.log(safe))
    log_returns = log_returns[np.isfinite(log_returns)]
    if len(log_returns) < 3:
        return 0.015
    sigma = float(np.std(log_returns, ddof=1))
    # Guard against degenerate zero-variance synthetic series
    return max(0.002, min(sigma, 0.15))


class ForecastUseCase:
    def __init__(
        self,
        market_data_repository: MarketDataRepository,
        lstm: LstmModel | None = None,
        arima: ArimaModel | None = None,
        prophet: ProphetModel | None = None,
        model_loader: Any | None = None,
    ) -> None:
        self._market_data_repository = market_data_repository
        self._model_loader = model_loader
        # In production (model_loader injected), never instantiate untrained models.
        # In isolated unit tests (model_loader is None), preserve legacy defaults.
        self._lstm = lstm if (lstm is not None or model_loader is not None) else LstmModel()
        self._arima = arima if (arima is not None or model_loader is not None) else ArimaModel()
        self._prophet = prophet if (prophet is not None or model_loader is not None) else ProphetModel()

    async def execute(self, command: ForecastCommand) -> ForecastResult:
        symbol = command.symbol.upper().strip()
        end = date.today()
        start = end - timedelta(days=command.lookback_days)
        bars = await self._market_data_repository.get_ohlcv_bars(symbol, start, end)
        if not bars:
            raise InsufficientDataError(
                f"No OHLCV history available for {command.symbol!r} — cannot forecast"
            )

        close = pd.Series([b.close for b in bars], dtype=float)
        dates = np.array([b.bar_time for b in bars])
        close_np = close.to_numpy(dtype=float)
        reference_price = float(close_np[-1])
        last_bar_time = bars[-1].bar_time
        cutoff_str = (
            last_bar_time.isoformat()
            if hasattr(last_bar_time, "isoformat")
            else str(last_bar_time)
        )
        daily_vol = _compute_daily_log_volatility(close_np)

        loaded_models: dict[str, Any] = {}
        version_ids: dict[str, ModelVersionId] = {}
        if self._model_loader is not None:
            loaded = await self._model_loader.load_all_models(symbol)
            loaded_models = dict(loaded.models)
            version_ids = dict(loaded.model_version_ids)

        forecasts, excluded = await asyncio.to_thread(
            self._run_forecasting_models,
            symbol,
            close_np,
            dates,
            daily_vol,
            loaded_models,
            version_ids,
        )

        if not forecasts:
            raise InsufficientDataError(
                f"No forecasting model could run for {command.symbol!r} — "
                f"insufficient history or unavailable artifacts for LSTM, ARIMA, and Prophet"
            )

        prophet_note: str | None = None
        prophet_fc = next((f for f in forecasts if f.model_family == "prophet"), None)
        if prophet_fc and reference_price > 0:
            p1 = prophet_fc.points[0].predicted_price
            div_pct = ((p1 - reference_price) / reference_price) * 100.0
            if abs(div_pct) >= 4.0:
                prophet_note = (
                    f"Prophet 1-day projection (₹{p1:,.2f}) diverges {div_pct:+.2f}% from spot "
                    f"(₹{reference_price:,.2f}) because Prophet fits a global piecewise-linear additive "
                    f"trend + seasonality curve over the training window without anchoring to the latest "
                    f"closing price. Kept unmodified as an independent experimental benchmark (Phase 7 isolated)."
                )

        return ForecastResult(
            symbol=symbol,
            member_forecasts=tuple(forecasts),
            excluded_models=tuple(excluded),
            reference_price=round(reference_price, 4),
            market_data_cutoff=cutoff_str,
            daily_volatility=round(daily_vol, 6),
            interval_methodology=(
                f"Log-normal 95% PI (z={Z_SCORE_95}, trailing daily σ={daily_vol * 100:.2f}%, scaled by √h)"
            ),
            prophet_divergence_note=prophet_note,
        )

    def _run_forecasting_models(
        self,
        symbol: str,
        close_np: np.ndarray[Any, np.dtype[Any]],
        dates: np.ndarray[Any, np.dtype[Any]],
        daily_vol: float,
        loaded_models: dict[str, Any],
        version_ids: dict[str, ModelVersionId],
    ) -> tuple[list[Forecast], list[str]]:
        n_rows = len(close_np)
        forecasts: list[Forecast] = []
        excluded: list[str] = []

        # --- LSTM (inference-only when registered model is loaded) ---
        lstm_model = loaded_models.get("lstm") or self._lstm
        if lstm_model is not None and LstmModel.has_sufficient_history(n_rows):
            try:
                if self._model_loader is None and not getattr(lstm_model, "_is_trained", False):
                    lstm_model.train(close_np)
                predictions = lstm_model.predict_next(close_np[-60:], steps_ahead=30)
                forecasts.append(
                    _build_forecast(
                        symbol,
                        "lstm",
                        predictions,
                        daily_vol,
                        version_id=version_ids.get("lstm"),
                    )
                )
            except Exception:
                excluded.append("lstm")
        else:
            excluded.append("lstm")

        # --- ARIMA (inference-only when registered model is loaded) ---
        arima_model = loaded_models.get("arima") or self._arima
        if arima_model is not None and ArimaModel.has_sufficient_history(n_rows):
            try:
                if self._model_loader is None and not getattr(arima_model, "_is_trained", False):
                    arima_model.train(close_np)
                predictions = arima_model.predict_next(steps_ahead=30)
                forecasts.append(
                    _build_forecast(
                        symbol,
                        "arima",
                        predictions,
                        daily_vol,
                        version_id=version_ids.get("arima"),
                    )
                )
            except Exception:
                excluded.append("arima")
        else:
            excluded.append("arima")

        # --- Prophet (independent experimental forecast; inference-only when loaded) ---
        prophet_model = loaded_models.get("prophet") or self._prophet
        if (
            prophet_model is not None
            and ProphetModel.has_sufficient_history(n_rows)
            and prophet_is_available()
        ):
            try:
                if self._model_loader is None and not getattr(prophet_model, "_is_trained", False):
                    prophet_model.train(dates, close_np)
                predictions = prophet_model.predict_next(steps_ahead=30)
                forecasts.append(
                    _build_forecast(
                        symbol,
                        "prophet",
                        predictions,
                        daily_vol,
                        version_id=version_ids.get("prophet"),
                    )
                )
            except Exception:
                excluded.append("prophet")
        else:
            excluded.append("prophet")

        return forecasts, excluded


def _build_forecast(
    symbol: str,
    model_family: str,
    predictions: list[float],
    daily_vol: float,
    version_id: ModelVersionId | None = None,
) -> Forecast:
    points = []
    for horizon in FORECAST_HORIZONS:
        pred = float(
            predictions[horizon - 1]
            if horizon - 1 < len(predictions)
            else predictions[-1]
        )
        # Statistical log-normal 95% prediction interval: P_hat * exp(± 1.96 * sigma_d * sqrt(h))
        half_width_log = Z_SCORE_95 * daily_vol * math.sqrt(horizon)
        lower = pred * math.exp(-half_width_log)
        upper = pred * math.exp(half_width_log)
        points.append(
            HorizonPoint(
                horizon_days=horizon,
                predicted_price=round(pred, 4),
                lower_bound=round(lower, 4),
                upper_bound=round(upper, 4),
            )
        )
    return Forecast.create(
        symbol=symbol,
        model_family=model_family,  # type: ignore[arg-type]
        model_version_id=version_id or ModelVersionId.new(),
        points=tuple(points),
        confidence=Confidence(0.6),
        data_quality="full",
    )
