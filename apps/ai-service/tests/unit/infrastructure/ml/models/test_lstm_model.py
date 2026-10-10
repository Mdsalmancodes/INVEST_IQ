"""
Unit tests for return-based LstmModel.

Covers:
- Requirement 11.A: Log-return calculation
- Requirement 11.B: Return normalization (strictly from training partition)
- Requirement 11.C: Return inverse transformation
- Requirement 11.D: Price reconstruction
- Requirement 11.E: Recursive multi-step forecast
- Requirement 11.F: Old price-level checkpoint rejection
- Requirement 11.G: Zero/negative/NaN price handling
- Requirement 11.H: Extreme return safety handling (no NaN/Inf)
- History requirements, train result structure, save/load round-trip
"""

from __future__ import annotations

import numpy as np
import pytest
import torch

from src.infrastructure.ml.models.lstm_model import (
    LOOKBACK_WINDOW,
    TARGET_TYPE,
    LstmModel,
)


def _synthetic_prices(n: int = 100, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    # Log returns ~ Normal(0.0005, 0.015)
    returns = rng.normal(loc=0.0005, scale=0.015, size=n - 1)
    prices = [100.0]
    for r in returns:
        prices.append(prices[-1] * np.exp(r))
    return np.array(prices, dtype=np.float64)


# ============================================================================
# REQUIREMENT 11.A: LOG-RETURN CALCULATION
# ============================================================================


class TestLogReturnCalculation:
    def test_log_return_formula(self) -> None:
        """P_t = 100, P_{t+1} = 110 -> expected ln(110/100)."""
        prices = np.array([100.0, 110.0])
        returns = LstmModel.calculate_log_returns(prices)
        assert len(returns) == 1
        expected = np.log(110.0 / 100.0)
        assert returns[0] == pytest.approx(expected, rel=1e-6)

    def test_log_return_multi_step(self) -> None:
        prices = np.array([100.0, 105.0, 102.0])
        returns = LstmModel.calculate_log_returns(prices)
        assert len(returns) == 2
        assert returns[0] == pytest.approx(np.log(105.0 / 100.0), rel=1e-6)
        assert returns[1] == pytest.approx(np.log(102.0 / 105.0), rel=1e-6)


# ============================================================================
# REQUIREMENT 11.B: NORMALIZATION ON TRAINING PARTITION ONLY
# ============================================================================


class TestReturnNormalizationPartition:
    def test_normalization_fitted_only_on_training(self) -> None:
        """Verify normalization statistics are calculated strictly on the training partition."""
        model = LstmModel(hidden_size=4)
        prices = _synthetic_prices(100)
        all_returns = LstmModel.calculate_log_returns(prices)

        # In train(), validation_ratio = 0.20
        # 99 returns -> split_index = max(int(99 * 0.8), 80) = 80
        train_returns = all_returns[:80]
        expected_mean = float(np.mean(train_returns))
        expected_std = float(np.std(train_returns))

        result = model.train(prices, epochs=1, validation_ratio=0.20)

        assert model.return_mean == pytest.approx(expected_mean, rel=1e-5)
        assert model.return_std == pytest.approx(expected_std, rel=1e-5)
        assert result.return_mean == pytest.approx(expected_mean, rel=1e-5)
        assert result.return_std == pytest.approx(expected_std, rel=1e-5)

        # Ensure validation statistics differ from training statistics
        val_returns = all_returns[80:]
        assert model.return_mean != pytest.approx(float(np.mean(val_returns)), abs=1e-4)


# ============================================================================
# REQUIREMENT 11.C: RETURN INVERSE TRANSFORMATION
# ============================================================================


class TestReturnInverseTransformation:
    def test_normalize_and_denormalize_roundtrip(self) -> None:
        series = np.array([-0.02, -0.01, 0.0, 0.01, 0.025], dtype=np.float64)
        mean, std = LstmModel._fit_normalization(series)
        normalized = LstmModel._normalize(series, mean, std)
        denormalized = LstmModel._denormalize(normalized, mean, std)
        assert denormalized == pytest.approx(series, rel=1e-6)


# ============================================================================
# REQUIREMENT 11.D: PRICE RECONSTRUCTION
# ============================================================================


class TestPriceReconstruction:
    def test_price_reconstruction_example(self) -> None:
        """current_price = 100, predicted_return = ln(1.05) -> expected ≈ 105."""
        current_price = 100.0
        predicted_return = float(np.log(1.05))
        forecast = LstmModel.reconstruct_price(current_price, predicted_return)
        assert forecast == pytest.approx(105.0, rel=1e-6)

    def test_price_reconstruction_negative_return(self) -> None:
        current_price = 100.0
        predicted_return = float(np.log(0.95))
        forecast = LstmModel.reconstruct_price(current_price, predicted_return)
        assert forecast == pytest.approx(95.0, rel=1e-6)


# ============================================================================
# REQUIREMENT 11.E: RECURSIVE MULTI-STEP FORECAST
# ============================================================================


class TestRecursiveMultiStepForecast:
    def test_multi_step_predictions_evolve(self) -> None:
        model = LstmModel(hidden_size=4)
        prices = _synthetic_prices(100)
        model.train(prices, epochs=3)

        steps = 5
        predictions = model.predict_next(prices[-LOOKBACK_WINDOW:], steps_ahead=steps)
        assert len(predictions) == steps
        assert all(isinstance(p, float) for p in predictions)
        assert all(p > 0 for p in predictions)

        # Multi-step predictions must not be all identical
        diffs = [predictions[i] - predictions[i - 1] for i in range(1, steps)]
        assert any(abs(d) > 1e-6 for d in diffs), "Predictions should not be identical constants"

    def test_single_step_anchored_to_latest_price(self) -> None:
        model = LstmModel(hidden_size=4)
        prices = _synthetic_prices(100)
        model.train(prices, epochs=3)

        pred = model.predict_next(prices[-LOOKBACK_WINDOW:], steps_ahead=1)
        latest_price = prices[-1]
        # 1-day prediction should be reasonably close to latest price (within 15%)
        pct_change = abs(pred[0] - latest_price) / latest_price
        assert pct_change < 0.15


# ============================================================================
# REQUIREMENT 11.F: OLD PRICE-LEVEL CHECKPOINT REJECTION
# ============================================================================


class TestOldCheckpointRejection:
    def test_rejects_checkpoint_without_target_type(self, tmp_path) -> None:  # type: ignore[no-untyped-def]
        """Legacy checkpoints had price_mean/price_std and no target_type."""
        legacy_path = tmp_path / "legacy_lstm.pt"
        legacy_checkpoint = {
            "artifact_version": 1,
            "model_type": "lstm",
            "state_dict": {},
            "price_mean": 1411.78,
            "price_std": 82.38,
            "hidden_size": 64,
            "num_layers": 1,
            "lookback_window": LOOKBACK_WINDOW,
            "random_seed": 42,
        }
        torch.save(legacy_checkpoint, legacy_path)

        with pytest.raises(ValueError, match="Incompatible LSTM artifact target_type"):
            LstmModel.load(legacy_path)

    def test_rejects_checkpoint_with_price_level_target_type(self, tmp_path) -> None:  # type: ignore[no-untyped-def]
        legacy_path = tmp_path / "legacy_price_level.pt"
        legacy_checkpoint = {
            "artifact_version": 1,
            "model_type": "lstm",
            "target_type": "price_level",
            "state_dict": {},
            "price_mean": 1411.78,
            "price_std": 82.38,
            "hidden_size": 64,
            "num_layers": 1,
            "lookback_window": LOOKBACK_WINDOW,
            "random_seed": 42,
        }
        torch.save(legacy_checkpoint, legacy_path)

        with pytest.raises(ValueError, match="Incompatible LSTM artifact target_type"):
            LstmModel.load(legacy_path)


# ============================================================================
# REQUIREMENT 11.G: ZERO / NEGATIVE / NAN PRICE HANDLING
# ============================================================================


class TestInvalidPriceHandling:
    def test_zero_price_rejected(self) -> None:
        with pytest.raises(ValueError, match="strictly positive"):
            LstmModel.calculate_log_returns(np.array([100.0, 0.0, 105.0]))

    def test_negative_price_rejected(self) -> None:
        with pytest.raises(ValueError, match="strictly positive"):
            LstmModel.calculate_log_returns(np.array([100.0, -10.0, 105.0]))

    def test_nan_price_rejected(self) -> None:
        with pytest.raises(ValueError, match="NaN or infinite"):
            LstmModel.calculate_log_returns(np.array([100.0, np.nan, 105.0]))

    def test_inf_price_rejected(self) -> None:
        with pytest.raises(ValueError, match="NaN or infinite"):
            LstmModel.calculate_log_returns(np.array([100.0, np.inf, 105.0]))

    def test_train_rejects_negative_prices(self) -> None:
        model = LstmModel(hidden_size=4)
        prices = _synthetic_prices(100)
        prices[50] = -1.0
        with pytest.raises(ValueError, match="strictly positive"):
            model.train(prices, epochs=1)


# ============================================================================
# REQUIREMENT 11.H: VERY LARGE PREDICTED RETURNS SAFETY
# ============================================================================


class TestLargeReturnSafety:
    def test_reconstruct_price_with_extreme_returns(self) -> None:
        """Verify extreme returns are clamped and produce finite positive prices without overflow."""
        current_price = 100.0
        # Positive extreme return
        price_huge = LstmModel.reconstruct_price(current_price, 1000.0)
        assert np.isfinite(price_huge)
        assert price_huge > 0

        # Negative extreme return
        price_tiny = LstmModel.reconstruct_price(current_price, -1000.0)
        assert np.isfinite(price_tiny)
        assert price_tiny > 0

    def test_reconstruct_price_rejects_nan_return(self) -> None:
        with pytest.raises(ValueError, match="log_return must be finite"):
            LstmModel.reconstruct_price(100.0, float(np.nan))


# ============================================================================
# CONTRACT AND INTEGRATION TESTS
# ============================================================================


class TestHasSufficientHistory:
    def test_below_minimum_is_false(self) -> None:
        assert LstmModel.has_sufficient_history(89) is False

    def test_at_minimum_is_true(self) -> None:
        assert LstmModel.has_sufficient_history(90) is True


class TestLstmTrain:
    def test_rejects_too_little_data(self) -> None:
        model = LstmModel(hidden_size=4)
        with pytest.raises(ValueError, match="requires at least"):
            model.train(np.array([1.0, 2.0, 3.0]), epochs=1)

    def test_trains_and_returns_regression_metrics(self) -> None:
        model = LstmModel(hidden_size=4)
        prices = _synthetic_prices(100)
        result = model.train(prices, epochs=3)
        assert result.metrics.rmse >= 0
        assert result.metrics.mae >= 0
        assert result.return_std > 0
        assert result.target_type == TARGET_TYPE


class TestLstmPredictNext:
    def test_rejects_insufficient_window(self) -> None:
        model = LstmModel(hidden_size=4)
        model.train(_synthetic_prices(100), epochs=1)
        with pytest.raises(ValueError, match="requires at least"):
            model.predict_next(np.array([1.0, 2.0]))

    def test_returns_requested_number_of_steps(self) -> None:
        model = LstmModel(hidden_size=4)
        prices = _synthetic_prices(100)
        model.train(prices, epochs=3)
        predictions = model.predict_next(prices[-LOOKBACK_WINDOW:], steps_ahead=7)
        assert len(predictions) == 7
        assert all(isinstance(p, float) for p in predictions)


class TestLstmSaveLoad:
    def test_round_trips_and_predicts_identically(self, tmp_path) -> None:  # type: ignore[no-untyped-def]
        model = LstmModel(hidden_size=4)
        prices = _synthetic_prices(100)
        model.train(prices, epochs=3)
        before = model.predict_next(prices[-LOOKBACK_WINDOW:], steps_ahead=3)

        artifact_path = tmp_path / "lstm_test.pt"
        model.save(artifact_path)
        loaded = LstmModel.load(artifact_path)
        assert loaded.target_type == TARGET_TYPE
        after = loaded.predict_next(prices[-LOOKBACK_WINDOW:], steps_ahead=3)

        assert before == pytest.approx(after)
