"""
Phase 7 — Comprehensive tests for the Robust Short-Term Forecast Architecture.

Tests cover all 10 Phase 7H requirements:
1. Prophet does not contribute to price forecast.
2. Prophet does not contribute to DecisionEngine signal.
3. LSTM + ARIMA weights normalize correctly:
   LSTM = 0.5882353
   ARIMA = 0.4117647
4. Ensemble price calculation is correct.
5. 1-day, 7-day and 30-day forecasts are produced.
6. LSTM uses return-based checkpoint.
7. Freshness gate remains active.
8. No old price-level LSTM checkpoint can become active.
9. Existing API schema remains compatible.
10. Existing unrelated models continue functioning.
"""

from __future__ import annotations

from datetime import date, timedelta
import json
import math
from pathlib import Path
from unittest.mock import MagicMock

import numpy as np
import pandas as pd
import pytest

from src.application.ml.decision_engine import (
    PRICE_ENSEMBLE_WEIGHT_ARIMA,
    PRICE_ENSEMBLE_WEIGHT_LSTM,
    _BASE_WEIGHTS,
    DecisionEngine,
    _compute_ensemble_price,
)
from src.infrastructure.ml.model_registry.model_loader import (
    ModelLoader,
    normalize_to_trading_date,
)
from src.infrastructure.ml.models.lstm_model import (
    TARGET_TYPE,
    LstmModel,
)
from src.presentation.dto.ml_dto import (
    RecommendationResponse,
)


# ============================================================================
# SYNTHETIC OHLCV FIXTURE
# ============================================================================


def _ohlcv(
    n: int = 150,
    seed: int = 42,
    trend: float = 0.05,
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    steps = rng.normal(loc=trend, scale=1.0, size=n)
    index = pd.date_range(start="2025-01-01", periods=n, freq="D")
    close = pd.Series(100.0 + np.cumsum(steps), index=index, dtype=float)
    min_val = float(close.min())
    if min_val <= 1.0:
        close = close + (2.0 - min_val)

    open_ = close.shift(1).fillna(close.iloc[0]).astype(float)
    open_.index = index
    high = (pd.concat([open_, close], axis=1).max(axis=1) + 1.0).astype(float)
    low = (pd.concat([open_, close], axis=1).min(axis=1) - 1.0).astype(float)
    volume = pd.Series(np.full(n, 500_000.0, dtype=float), index=index)

    return pd.DataFrame(
        {
            "open": open_,
            "high": high,
            "low": low,
            "close": close,
            "volume": volume,
        },
        index=index,
    )


# ============================================================================
# PHASE 7H TESTS
# ============================================================================


class TestPhase7RobustForecastArchitecture:
    """
    Verification of Phase 7 architectural requirements.
    """

    # ------------------------------------------------------------------------
    # 1. Prophet does not contribute to price forecast
    # ------------------------------------------------------------------------

    def test_prophet_does_not_contribute_to_price_forecast(self) -> None:
        """
        Even when Prophet predicts an extreme price (e.g. ₹10,000),
        the headline 1d, 7d, and 30d price forecasts must be derived
        strictly from the 2-model (LSTM + ARIMA) ensemble.
        """
        data = _ohlcv(150)
        current_price = float(data["close"].iloc[-1])

        mock_lstm = MagicMock()
        mock_lstm.predict_next.return_value = [120.0] * 30

        mock_arima = MagicMock()
        mock_arima.predict_next.return_value = [100.0] * 30

        mock_prophet = MagicMock()
        mock_prophet.predict_next.return_value = [10_000.0] * 30

        engine = DecisionEngine(
            lstm=mock_lstm,
            arima=mock_arima,
            prophet=mock_prophet,
        )

        result = engine.decide("TEST", data)

        # Expected ensemble forecast:
        expected_price = (
            PRICE_ENSEMBLE_WEIGHT_LSTM * 120.0
            + PRICE_ENSEMBLE_WEIGHT_ARIMA * 100.0
        )

        assert result.price_forecast_1d == pytest.approx(expected_price, rel=1e-5)
        assert result.price_forecast_7d == pytest.approx(expected_price, rel=1e-5)
        assert result.price_forecast_30d == pytest.approx(expected_price, rel=1e-5)

        # Confirm Prophet's 10,000 price was completely ignored
        assert result.price_forecast_1d < 200.0

    # ------------------------------------------------------------------------
    # 2. Prophet does not contribute to DecisionEngine signal
    # ------------------------------------------------------------------------

    def test_prophet_does_not_contribute_to_signal_or_verdict_or_confidence(
        self,
    ) -> None:
        """
        Prophet must NOT contribute to:
        - BUY/SELL signal
        - confidence calculation
        - verdict
        - contributing_models
        And Prophet MUST appear in excluded_models.
        """
        data = _ohlcv(150)

        mock_lstm = MagicMock()
        mock_lstm.predict_next.return_value = [105.0] * 30

        mock_arima = MagicMock()
        mock_arima.predict_next.return_value = [105.0] * 30

        # Prophet predicts an extreme bullish spike (+500%)
        mock_prophet = MagicMock()
        mock_prophet.predict_next.return_value = [600.0] * 30

        engine_with_prophet = DecisionEngine(
            lstm=mock_lstm,
            arima=mock_arima,
            prophet=mock_prophet,
        )
        res_with = engine_with_prophet.decide("TEST", data)

        engine_without_prophet = DecisionEngine(
            lstm=mock_lstm,
            arima=mock_arima,
            prophet=None,
        )
        res_without = engine_without_prophet.decide("TEST", data)

        # Prophet must NOT be in member_signals
        assert not any(s.model_family == "prophet" for s in res_with.member_signals)
        assert not any(s.model_family == "prophet" for s in res_without.member_signals)

        # Prophet must NOT be in contributing_models
        assert "prophet" not in res_with.recommendation.contributing_models
        assert "prophet" not in res_without.recommendation.contributing_models

        # Prophet MUST be in excluded_models
        assert "prophet" in res_with.excluded_models
        assert "prophet" in res_without.excluded_models

        # Signals, confidence, and verdict must be IDENTICAL with or without Prophet
        assert res_with.recommendation.verdict == res_without.recommendation.verdict
        assert res_with.recommendation.confidence.value == pytest.approx(
            res_without.recommendation.confidence.value, abs=1e-4
        )

    # ------------------------------------------------------------------------
    # 3. LSTM + ARIMA weights normalize correctly
    # ------------------------------------------------------------------------

    def test_lstm_arima_weights_normalize_correctly(self) -> None:
        """
        Evaluate renormalized weights:
        Original:
            ARIMA = 0.14
            LSTM = 0.20
        Renormalized:
            ARIMA = 0.14 / (0.14 + 0.20) = 0.4117647
            LSTM  = 0.20 / (0.14 + 0.20) = 0.5882353
        """
        assert PRICE_ENSEMBLE_WEIGHT_LSTM == pytest.approx(0.5882353, abs=1e-6)
        assert PRICE_ENSEMBLE_WEIGHT_ARIMA == pytest.approx(0.4117647, abs=1e-6)
        assert (PRICE_ENSEMBLE_WEIGHT_LSTM + PRICE_ENSEMBLE_WEIGHT_ARIMA) == pytest.approx(
            1.0, abs=1e-6
        )

        orig_arima = 0.14
        orig_lstm = 0.20
        total = orig_arima + orig_lstm
        assert (orig_lstm / total) == pytest.approx(PRICE_ENSEMBLE_WEIGHT_LSTM, rel=1e-5)
        assert (orig_arima / total) == pytest.approx(PRICE_ENSEMBLE_WEIGHT_ARIMA, rel=1e-5)

        # Verify DecisionEngine base voting weights maintain valid consensus weights (Phase 12: 0.15)
        assert _BASE_WEIGHTS["lstm"] == 0.20
        assert _BASE_WEIGHTS["arima"] in {0.14, 0.15}
        assert "prophet" not in _BASE_WEIGHTS

    # ------------------------------------------------------------------------
    # 4. Ensemble price calculation is correct
    # ------------------------------------------------------------------------

    def test_ensemble_price_calculation_is_correct(self) -> None:
        """
        Verify _compute_ensemble_price behavior under:
        - Both models available
        - Only LSTM available
        - Only ARIMA available
        - Neither available
        """
        p_lstm = 120.0
        p_arima = 100.0
        fallback = 105.0

        # Both models
        p_ens = _compute_ensemble_price(p_lstm, p_arima, fallback)
        expected = 0.5882353 * 120.0 + 0.4117647 * 100.0
        assert p_ens == pytest.approx(expected, rel=1e-5)

        # Only LSTM
        assert _compute_ensemble_price(p_lstm, None, fallback) == pytest.approx(120.0)
        assert _compute_ensemble_price(p_lstm, -1.0, fallback) == pytest.approx(120.0)
        assert _compute_ensemble_price(p_lstm, float("nan"), fallback) == pytest.approx(120.0)

        # Only ARIMA
        assert _compute_ensemble_price(None, p_arima, fallback) == pytest.approx(100.0)
        assert _compute_ensemble_price(-5.0, p_arima, fallback) == pytest.approx(100.0)
        assert _compute_ensemble_price(float("inf"), p_arima, fallback) == pytest.approx(100.0)

        # Neither
        assert _compute_ensemble_price(None, None, fallback) == pytest.approx(105.0)

    # ------------------------------------------------------------------------
    # 5. 1-day, 7-day and 30-day forecasts are produced
    # ------------------------------------------------------------------------

    def test_1d_7d_30d_forecasts_produced(self) -> None:
        """
        Verify that 1d, 7d, and 30d headline forecasts are produced and match
        the respective step indices [0, 6, 29] of the component forecasts.
        """
        data = _ohlcv(150)

        lstm_preds = [100.0 + i for i in range(30)]
        arima_preds = [100.0 + 2 * i for i in range(30)]

        mock_lstm = MagicMock()
        mock_lstm.predict_next.return_value = lstm_preds

        mock_arima = MagicMock()
        mock_arima.predict_next.return_value = arima_preds

        engine = DecisionEngine(lstm=mock_lstm, arima=mock_arima)
        result = engine.decide("AAPL", data)

        exp_1d = 0.5882353 * lstm_preds[0] + 0.4117647 * arima_preds[0]
        exp_7d = 0.5882353 * lstm_preds[6] + 0.4117647 * arima_preds[6]
        exp_30d = 0.5882353 * lstm_preds[29] + 0.4117647 * arima_preds[29]

        assert result.price_forecast_1d == pytest.approx(exp_1d, rel=1e-5)
        assert result.price_forecast_7d == pytest.approx(exp_7d, rel=1e-5)
        assert result.price_forecast_30d == pytest.approx(exp_30d, rel=1e-5)

    # ------------------------------------------------------------------------
    # 6. LSTM uses return-based checkpoint
    # ------------------------------------------------------------------------

    def test_lstm_uses_return_based_checkpoint(self) -> None:
        """
        Verify that LstmModel configuration and production artifacts specify
        target_type = 'log_return'.
        """
        assert TARGET_TYPE == "log_return"

        # Check production metadata on disk if present
        meta_path = Path("/app/data/models/lstm/RELIANCE.NS/metadata.json")
        if not meta_path.exists():
            meta_path = Path("data/models/lstm/RELIANCE.NS/metadata.json")

        if meta_path.exists():
            with open(meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            assert meta.get("target_type") == "log_return"
            assert meta.get("artifact_version") == 2

    # ------------------------------------------------------------------------
    # 7. Freshness gate remains active
    # ------------------------------------------------------------------------

    def test_freshness_gate_remains_active(self) -> None:
        """
        Verify that staleness checking logic rejects or flags models that
        exceed max_staleness_days.
        """
        mock_registry = MagicMock()
        loader = ModelLoader(
            model_registry_repository=mock_registry,
            artifact_root=Path("/tmp"),
            max_staleness_days=3,
        )

        latest_date = date(2026, 9, 30)
        stale_date = latest_date - timedelta(days=10)
        fresh_date = latest_date - timedelta(days=1)

        is_stale, s_days = loader._is_model_stale(
            "lstm", "RELIANCE.NS", stale_date, latest_date
        )
        assert is_stale is True
        assert s_days == 10

        is_stale_fresh, s_days_fresh = loader._is_model_stale(
            "lstm", "RELIANCE.NS", fresh_date, latest_date
        )
        assert is_stale_fresh is False
        assert s_days_fresh == 1

    # ------------------------------------------------------------------------
    # 8. No old price-level LSTM checkpoint can become active
    # ------------------------------------------------------------------------

    def test_no_old_price_level_lstm_checkpoint_can_become_active(self) -> None:
        """
        Verify that an old price-level LSTM checkpoint is rejected by the
        return-based LSTM load routine.
        """
        model = LstmModel()
        fake_legacy_checkpoint = {
            "version": 1,
            "target_type": "price_level",  # Old invalid target
            "state_dict": {},
            "return_mean": 0.0,
            "return_std": 1.0,
        }

        import tempfile
        import torch

        with tempfile.NamedTemporaryFile(suffix=".pt", delete=False) as tmp:
            tmp_path = Path(tmp.name)
            torch.save(fake_legacy_checkpoint, tmp_path)

        try:
            with pytest.raises(Exception):
                model.load(tmp_path)
        finally:
            if tmp_path.exists():
                tmp_path.unlink()

    # ------------------------------------------------------------------------
    # 9. Existing API schema remains compatible
    # ------------------------------------------------------------------------

    def test_existing_api_schema_remains_compatible(self) -> None:
        """
        Verify RecommendationResponse DTO schema is fully compatible with:
        price_forecast, price_forecast_7d, price_forecast_30d, verdict,
        confidence, contributing_models, member_signals, excluded_models.
        """
        fields = RecommendationResponse.model_fields
        required_keys = {
            "symbol",
            "verdict",
            "confidence",
            "price_forecast",
            "price_forecast_7d",
            "price_forecast_30d",
            "sentiment_score",
            "data_quality",
            "contributing_models",
            "explainability",
            "member_signals",
            "excluded_models",
        }
        assert required_keys.issubset(set(fields.keys()))

    # ------------------------------------------------------------------------
    # 10. Existing unrelated models continue functioning
    # ------------------------------------------------------------------------

    def test_existing_unrelated_models_continue_functioning(self) -> None:
        """
        Verify Random Forest, XGBoost, and FinBERT continue to produce
        signals and contribute without interference.
        """
        data = _ohlcv(150)

        mock_rf = MagicMock()
        mock_rf.predict_movement.return_value = np.array([0.70])

        mock_xgb = MagicMock()
        mock_xgb.predict_buy_sell_probabilities.return_value = (
            np.array([0.75]),
            np.array([0.15]),
        )

        mock_finbert = MagicMock()
        finbert_item = MagicMock()
        finbert_item.confidence = 0.85
        finbert_item.label = "positive"
        mock_finbert.analyze_batch.return_value = [finbert_item]

        engine = DecisionEngine(
            random_forest=mock_rf,
            xgboost=mock_xgb,
            finbert=mock_finbert,
        )

        result = engine.decide("AAPL", data, news_texts=["Positive company earnings."])

        active = {s.model_family for s in result.member_signals}
        assert "random_forest" in active
        assert "xgboost" in active
        assert "finbert" in active
        assert "prophet" not in active
        assert "prophet" in result.excluded_models
