"""
Phase 12 — Production Migration: Invest IQ Calibrated Probability Consensus Test Suite.

Verifies all Target Architecture Invariants A through M:
A. Probability range: Every calibrated probability satisfies 0 <= P <= 1
B. Weight invariant: 0.20 + 0.15 + 0.30 + 0.35 == 1.0
C. Consensus range: 0 <= P_consensus <= 1
D. Decision thresholds: P_consensus > 0.60 => BUY, P_consensus < 0.40 => SELL, 0.40 <= P <= 0.60 => HOLD
E. Confidence range: 0 <= confidence <= 1
F. Confidence does not alter decision (confidence is advisory only)
G. No confidence-weighted voting (model confidence does not change consensus probability)
H. Soft divergence warning: Correct warning generated for BUY+negative return and SELL+positive return
I. Divergence warning does not alter decision (no hard veto, no confidence haircut, no forced HOLD)
J. Missing-model handling: Unavailable models are never fabricated; weights renormalize over available models
K. Prophet isolation: Prophet cannot enter price forecasts or consensus
L. FinBERT isolation: FinBERT cannot enter numerical consensus; weight == 0.0
M. Return-LSTM: Verify production LSTM artifact remains the return-based model
"""

from __future__ import annotations

import math
from unittest.mock import MagicMock

import numpy as np
import pandas as pd
import pytest

from src.application.ml.decision_engine import (
    _BUY_THRESHOLD_DELTA,
    _CONSENSUS_WEIGHTS,
    _SELL_THRESHOLD_DELTA,
    DecisionEngine,
    MemberSignal,
)
from src.infrastructure.ml.models.lstm_model import LstmModel, TARGET_TYPE


# ============================================================================
# SYNTHETIC DATA FIXTURES
# ============================================================================


def _ohlcv(n: int = 150, seed: int = 42, trend: float = 0.05) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    steps = rng.normal(loc=trend, scale=1.0, size=n)
    close = pd.Series(100.0 + np.cumsum(steps), dtype=float)
    min_close = float(close.min())
    if min_close <= 1.0:
        close = close + (2.0 - min_close)
    open_ = close.shift(1).fillna(close.iloc[0]).astype(float)
    high = (pd.concat([open_, close], axis=1).max(axis=1) + 1.0).astype(float)
    low = (pd.concat([open_, close], axis=1).min(axis=1) - 1.0).astype(float)
    volume = pd.Series(np.full(n, 500_000.0, dtype=float))
    index = pd.date_range(start="2025-01-01", periods=n, freq="D")
    return pd.DataFrame(
        {
            "open": open_.to_numpy(dtype=float),
            "high": high.to_numpy(dtype=float),
            "low": low.to_numpy(dtype=float),
            "close": close.to_numpy(dtype=float),
            "volume": volume.to_numpy(dtype=float),
        },
        index=index,
    )


def _mock_lstm(p1d: float = 105.0) -> MagicMock:
    model = MagicMock(name="LSTM")
    model.predict_next.side_effect = lambda history, steps_ahead=30: [p1d] * steps_ahead
    return model


def _mock_arima(p1d: float = 105.0) -> MagicMock:
    model = MagicMock(name="ARIMA")
    model.predict_next.side_effect = lambda steps_ahead=30: [p1d] * steps_ahead
    return model


def _mock_calibrated_rf(p_raw: float, p_cal: float) -> MagicMock:
    model = MagicMock(name="RandomForest")
    model.predict_calibrated_movement.return_value = (
        np.array([p_raw], dtype=float),
        np.array([p_cal], dtype=float),
    )
    model.predict_movement.return_value = np.array([p_raw], dtype=float)
    return model


def _mock_calibrated_xgb(p_raw: float, p_cal: float) -> MagicMock:
    model = MagicMock(name="XGBoost")
    model.predict_calibrated_movement.return_value = (
        np.array([p_raw], dtype=float),
        np.array([p_cal], dtype=float),
    )
    model.predict_buy_sell_probabilities.return_value = (
        np.array([p_raw], dtype=float),
        np.array([1.0 - p_raw], dtype=float),
    )
    return model


def _mock_finbert(score: float = 0.8, conf: float = 0.9) -> MagicMock:
    model = MagicMock(name="FinBERT")
    result = MagicMock()
    result.label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    result.confidence = conf
    model.analyze_batch.return_value = [result]
    return model


# ============================================================================
# INVARIANT TESTS
# ============================================================================


class TestPhase12CalibratedConsensusInvariants:

    # ------------------------------------------------------------------------
    # B. WEIGHT INVARIANT
    # ------------------------------------------------------------------------
    def test_b_weight_invariant(self) -> None:
        """
        Verify:
        LSTM = 0.20
        ARIMA = 0.15
        RF = 0.30
        XGB = 0.35
        sum(weights) == 1.0
        """
        assert _CONSENSUS_WEIGHTS["lstm"] == 0.20
        assert _CONSENSUS_WEIGHTS["arima"] == 0.15
        assert _CONSENSUS_WEIGHTS["random_forest"] == 0.30
        assert _CONSENSUS_WEIGHTS["xgboost"] == 0.35
        assert sum(_CONSENSUS_WEIGHTS.values()) == pytest.approx(1.0, abs=1e-9)

    # ------------------------------------------------------------------------
    # A & C. PROBABILITY RANGE & CONSENSUS RANGE
    # ------------------------------------------------------------------------
    def test_a_and_c_probability_and_consensus_ranges(self) -> None:
        """
        Every calibrated probability satisfies 0 <= P <= 1.
        Consensus probability satisfies 0 <= P_consensus <= 1.
        """
        data = _ohlcv(150)
        curr = float(data["close"].iloc[-1])

        # Test extreme bullish
        engine = DecisionEngine(
            lstm=_mock_lstm(curr * 1.10),
            arima=_mock_arima(curr * 1.10),
            random_forest=_mock_calibrated_rf(0.99, 0.95),
            xgboost=_mock_calibrated_xgb(0.99, 0.92),
        )
        res = engine.decide("AAPL", data)
        assert res.consensus_probability is not None
        assert 0.0 <= res.consensus_probability <= 1.0
        for model_name, prob in res.calibrated_probabilities.items():
            assert 0.0 <= prob <= 1.0, f"{model_name} prob {prob} out of bounds"

        # Test extreme bearish
        engine_bear = DecisionEngine(
            lstm=_mock_lstm(curr * 0.90),
            arima=_mock_arima(curr * 0.90),
            random_forest=_mock_calibrated_rf(0.01, 0.05),
            xgboost=_mock_calibrated_xgb(0.01, 0.08),
        )
        res_bear = engine_bear.decide("AAPL", data)
        assert res_bear.consensus_probability is not None
        assert 0.0 <= res_bear.consensus_probability <= 1.0
        for model_name, prob in res_bear.calibrated_probabilities.items():
            assert 0.0 <= prob <= 1.0, f"{model_name} prob {prob} out of bounds"

    # ------------------------------------------------------------------------
    # D. DECISION THRESHOLDS (±0.10 DELTA RULE)
    # ------------------------------------------------------------------------
    def test_d_decision_thresholds(self) -> None:
        """
        P_consensus > 0.60 => BUY
        P_consensus < 0.40 => SELL
        0.40 <= P_consensus <= 0.60 => HOLD
        Old +-0.15 threshold is NOT used.
        """
        assert _BUY_THRESHOLD_DELTA == 0.10
        assert _SELL_THRESHOLD_DELTA == -0.10

        data = _ohlcv(150)
        curr = float(data["close"].iloc[-1])

        # 1. P_consensus > 0.60 => BUY
        # Set all models to produce P_cal = 0.62 => Delta = +0.12 > 0.10
        engine_buy = DecisionEngine(
            lstm=_mock_lstm(curr),  # P_LSTM ~ 0.50
            arima=_mock_arima(curr),  # P_ARIMA ~ 0.50
            random_forest=_mock_calibrated_rf(0.70, 0.70),  # RF = 0.70
            xgboost=_mock_calibrated_xgb(0.70, 0.70),  # XGB = 0.70
        )
        # P = 0.20*0.50 + 0.15*0.50 + 0.30*0.70 + 0.35*0.70 = 0.10 + 0.075 + 0.21 + 0.245 = 0.6300
        res_buy = engine_buy.decide("AAPL", data)
        assert res_buy.consensus_probability == pytest.approx(0.6300, abs=1e-3)
        assert res_buy.delta == pytest.approx(0.1300, abs=1e-3)
        assert res_buy.recommendation.verdict == "buy"

        # 2. P_consensus < 0.40 => SELL
        engine_sell = DecisionEngine(
            lstm=_mock_lstm(curr),  # 0.50
            arima=_mock_arima(curr),  # 0.50
            random_forest=_mock_calibrated_rf(0.30, 0.30),  # 0.30
            xgboost=_mock_calibrated_xgb(0.30, 0.30),  # 0.30
        )
        # P = 0.175 + 0.30*0.30 + 0.35*0.30 = 0.175 + 0.09 + 0.105 = 0.3700
        res_sell = engine_sell.decide("AAPL", data)
        assert res_sell.consensus_probability == pytest.approx(0.3700, abs=1e-3)
        assert res_sell.delta == pytest.approx(-0.1300, abs=1e-3)
        assert res_sell.recommendation.verdict == "sell"

        # 3. 0.40 <= P_consensus <= 0.60 => HOLD
        # E.g. P = 0.55 => Delta = +0.05 => HOLD
        engine_hold = DecisionEngine(
            lstm=_mock_lstm(curr),  # 0.50
            arima=_mock_arima(curr),  # 0.50
            random_forest=_mock_calibrated_rf(0.58, 0.58),
            xgboost=_mock_calibrated_xgb(0.58, 0.58),
        )
        res_hold = engine_hold.decide("AAPL", data)
        assert 0.40 <= res_hold.consensus_probability <= 0.60
        assert res_hold.recommendation.verdict == "hold"

    # ------------------------------------------------------------------------
    # E. CONFIDENCE RANGE
    # ------------------------------------------------------------------------
    def test_e_confidence_range(self) -> None:
        """
        Verify: 0 <= confidence <= 1 across scenarios.
        """
        data = _ohlcv(150)
        curr = float(data["close"].iloc[-1])

        for p_val in [0.1, 0.3, 0.5, 0.7, 0.9]:
            engine = DecisionEngine(
                lstm=_mock_lstm(curr),
                arima=_mock_arima(curr),
                random_forest=_mock_calibrated_rf(p_val, p_val),
                xgboost=_mock_calibrated_xgb(p_val, p_val),
            )
            res = engine.decide("AAPL", data)
            conf = res.recommendation.confidence.value
            assert 0.0 <= conf <= 1.0, f"Confidence {conf} out of range [0, 1]"

    # ------------------------------------------------------------------------
    # F. CONFIDENCE DOES NOT ALTER DECISION (ADVISORY ONLY)
    # ------------------------------------------------------------------------
    def test_f_confidence_does_not_alter_decision(self) -> None:
        """
        Changing dispersion / confidence alone must NOT change the BUY/SELL/HOLD decision.
        """
        data = _ohlcv(150)
        curr = float(data["close"].iloc[-1])

        # Scenario 1: Unanimous agreement at 0.70 => High confidence BUY
        engine_unanimous = DecisionEngine(
            lstm=_mock_lstm(curr * 1.05),  # bullish ~ 0.70
            arima=_mock_arima(curr * 1.05),  # bullish ~ 0.70
            random_forest=_mock_calibrated_rf(0.70, 0.70),
            xgboost=_mock_calibrated_xgb(0.70, 0.70),
        )
        res_unanimous = engine_unanimous.decide("AAPL", data)
        assert res_unanimous.recommendation.verdict == "buy"

        # Scenario 2: High dispersion but same average consensus > 0.60 => Low confidence BUY
        # RF=0.95, XGB=0.90, LSTM=0.35, ARIMA=0.35 => P_cons > 0.60
        engine_dispersed = DecisionEngine(
            lstm=_mock_lstm(curr * 0.98),  # slightly bearish ~0.35
            arima=_mock_arima(curr * 0.98),  # slightly bearish ~0.35
            random_forest=_mock_calibrated_rf(0.95, 0.95),  # very bullish
            xgboost=_mock_calibrated_xgb(0.90, 0.90),  # very bullish
        )
        res_dispersed = engine_dispersed.decide("AAPL", data)
        assert res_dispersed.recommendation.verdict == "buy"
        # Low confidence did not force HOLD or override BUY
        assert res_dispersed.recommendation.confidence.value < res_unanimous.recommendation.confidence.value

    # ------------------------------------------------------------------------
    # G. NO CONFIDENCE-WEIGHTED VOTING
    # ------------------------------------------------------------------------
    def test_g_no_confidence_weighted_voting(self) -> None:
        """
        Verify model confidence cannot change consensus probability.
        Weights must be fixed base weights (0.20, 0.15, 0.30, 0.35).
        """
        data = _ohlcv(150)
        curr = float(data["close"].iloc[-1])

        engine = DecisionEngine(
            lstm=_mock_lstm(curr),
            arima=_mock_arima(curr),
            random_forest=_mock_calibrated_rf(0.80, 0.60),
            xgboost=_mock_calibrated_xgb(0.95, 0.60),
        )
        res = engine.decide("AAPL", data)

        # Expected consensus: weights are strictly 0.20, 0.15, 0.30, 0.35 regardless of raw probabilities
        p_lstm = res.calibrated_probabilities["lstm"]
        p_arima = res.calibrated_probabilities["arima"]
        p_rf = res.calibrated_probabilities["random_forest"]
        p_xgb = res.calibrated_probabilities["xgboost"]

        expected_p = (
            0.20 * p_lstm
            + 0.15 * p_arima
            + 0.30 * p_rf
            + 0.35 * p_xgb
        )
        assert res.consensus_probability == pytest.approx(expected_p, abs=1e-4)

    # ------------------------------------------------------------------------
    # H & I. SOFT DIVERGENCE WARNING (AND DOES NOT ALTER DECISION)
    # ------------------------------------------------------------------------
    def test_h_and_i_divergence_warning_advisory_only(self) -> None:
        """
        Correct warning generated for:
        - BUY + negative ensemble return
        - SELL + positive ensemble return
        Warning MUST NOT alter the verdict (no hard veto, no haircut, no forced HOLD).
        """
        data = _ohlcv(150)
        curr = float(data["close"].iloc[-1])

        # BUY with negative ensemble price forecast (price drops to 0.99*curr)
        engine_divergent_buy = DecisionEngine(
            lstm=_mock_lstm(curr * 0.99),
            arima=_mock_arima(curr * 0.99),
            random_forest=_mock_calibrated_rf(0.90, 0.85),
            xgboost=_mock_calibrated_xgb(0.90, 0.85),
        )
        res_buy = engine_divergent_buy.decide("AAPL", data)

        # Consensus: 0.20*P_lstm + 0.15*P_arima + 0.30*0.85 + 0.35*0.85 > 0.60 => BUY
        assert res_buy.recommendation.verdict == "buy"
        assert res_buy.divergence_flag is True
        assert any("bullish" in w and "negative" in w for w in res_buy.advisory_warnings)
        # Invariant I: Decision is NOT vetoed to HOLD
        assert res_buy.recommendation.verdict != "hold"

        # SELL with positive ensemble price forecast (price rises to 1.01*curr)
        engine_divergent_sell = DecisionEngine(
            lstm=_mock_lstm(curr * 1.01),
            arima=_mock_arima(curr * 1.01),
            random_forest=_mock_calibrated_rf(0.10, 0.15),
            xgboost=_mock_calibrated_xgb(0.10, 0.15),
        )
        res_sell = engine_divergent_sell.decide("AAPL", data)
        assert res_sell.recommendation.verdict == "sell"
        assert res_sell.divergence_flag is True
        assert any("bearish" in w and "positive" in w for w in res_sell.advisory_warnings)
        assert res_sell.recommendation.verdict != "hold"

    # ------------------------------------------------------------------------
    # J. MISSING-MODEL HANDLING
    # ------------------------------------------------------------------------
    def test_j_missing_model_handling(self) -> None:
        """
        Verify unavailable models are never fabricated.
        Weights renormalize strictly over genuinely available calibrated models.
        """
        data = _ohlcv(150)
        curr = float(data["close"].iloc[-1])

        # Omit LSTM (None)
        engine = DecisionEngine(
            lstm=None,
            arima=_mock_arima(curr),
            random_forest=_mock_calibrated_rf(0.60, 0.60),
            xgboost=_mock_calibrated_xgb(0.60, 0.60),
        )
        res = engine.decide("AAPL", data)

        assert "lstm" in res.excluded_models
        assert "lstm" not in res.calibrated_probabilities
        assert res.recommendation.data_quality == "partialEnsemble"

        # Available weights: ARIMA (0.15), RF (0.30), XGB (0.35) => Total = 0.80
        # Renormalized: 0.15/0.80 = 0.1875, 0.30/0.80 = 0.375, 0.35/0.80 = 0.4375
        signal_weights = {s.model_family: s.weight for s in res.member_signals}
        assert signal_weights["arima"] == pytest.approx(0.15 / 0.80, abs=1e-5)
        assert signal_weights["random_forest"] == pytest.approx(0.30 / 0.80, abs=1e-5)
        assert signal_weights["xgboost"] == pytest.approx(0.35 / 0.80, abs=1e-5)

    # ------------------------------------------------------------------------
    # K. PROPHET ISOLATION
    # ------------------------------------------------------------------------
    def test_k_prophet_isolation(self) -> None:
        """
        Verify Prophet cannot enter the DecisionEngine consensus or price forecast.
        """
        data = _ohlcv(150)
        prophet_mock = MagicMock(name="Prophet")
        prophet_mock.predict_next.return_value = [200.0] * 30

        engine = DecisionEngine(
            lstm=_mock_lstm(100.0),
            arima=_mock_arima(100.0),
            prophet=prophet_mock,
            random_forest=_mock_calibrated_rf(0.50, 0.50),
            xgboost=_mock_calibrated_xgb(0.50, 0.50),
        )
        res = engine.decide("AAPL", data)

        assert "prophet" in res.excluded_models
        assert "prophet" not in res.calibrated_probabilities
        assert "prophet" not in [s.model_family for s in res.member_signals]
        assert "prophet" not in [f.model_family for f in res.member_forecasts]
        assert "prophet" not in res.recommendation.contributing_models

    # ------------------------------------------------------------------------
    # L. FINBERT ISOLATION
    # ------------------------------------------------------------------------
    def test_l_finbert_isolation(self) -> None:
        """
        FinBERT remains auxiliary sentiment metadata and cannot enter numerical consensus.
        Its weight on consensus is 0.0.
        """
        data = _ohlcv(150)
        curr = float(data["close"].iloc[-1])

        # Positive FinBERT
        engine_pos = DecisionEngine(
            lstm=_mock_lstm(curr),
            arima=_mock_arima(curr),
            random_forest=_mock_calibrated_rf(0.50, 0.50),
            xgboost=_mock_calibrated_xgb(0.50, 0.50),
            finbert=_mock_finbert(+1.0, 0.99),
        )
        res_pos = engine_pos.decide("AAPL", data, news_texts=["Record earnings"])

        # Negative FinBERT
        engine_neg = DecisionEngine(
            lstm=_mock_lstm(curr),
            arima=_mock_arima(curr),
            random_forest=_mock_calibrated_rf(0.50, 0.50),
            xgboost=_mock_calibrated_xgb(0.50, 0.50),
            finbert=_mock_finbert(-1.0, 0.99),
        )
        res_neg = engine_neg.decide("AAPL", data, news_texts=["Bankruptcy risk"])

        # Consensus probability MUST BE IDENTICAL regardless of FinBERT
        assert res_pos.consensus_probability == res_neg.consensus_probability
        assert res_pos.delta == res_neg.delta
        assert res_pos.recommendation.verdict == res_neg.recommendation.verdict

        # FinBERT weight in consensus must be 0.0
        finbert_signals = [s for s in res_pos.member_signals if s.model_family == "finbert"]
        assert len(finbert_signals) == 1
        assert finbert_signals[0].weight == 0.0
        assert finbert_signals[0].calibrated_probability is None

        # But sentiment score is still captured as auxiliary metadata
        assert res_pos.recommendation.sentiment_score > 0
        assert res_neg.recommendation.sentiment_score < 0

    # ------------------------------------------------------------------------
    # M. RETURN-LSTM VERIFICATION
    # ------------------------------------------------------------------------
    def test_m_return_lstm_architecture(self) -> None:
        """
        Verify production LSTM model architecture is the return-based model,
        which operates on return sequences rather than raw price levels.
        """
        assert TARGET_TYPE == "log_return"
        model = LstmModel()
        assert hasattr(model, "predict_next")
        assert hasattr(model, "train")
        assert model.target_type == "log_return"
