"""Unit tests for FeatureEngineer."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.infrastructure.ml.features.engineer import (
    FeatureEngineer,
    classification_labels_from_returns,
)


def _ohlcv(n: int) -> pd.DataFrame:
    rng = np.random.default_rng(7)
    steps = rng.normal(loc=0.05, scale=1.0, size=n)
    close_arr = 100.0 + np.cumsum(steps)
    open_arr = np.empty(n, dtype=float)
    open_arr[0] = close_arr[0]
    open_arr[1:] = close_arr[:-1]
    high_arr = np.maximum(open_arr, close_arr) + rng.uniform(0.1, 1.0, size=n)
    low_arr = np.minimum(open_arr, close_arr) - rng.uniform(0.1, 1.0, size=n)
    volume_arr = np.full(n, 500_000.0)
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    return pd.DataFrame(
        {"open": open_arr, "high": high_arr, "low": low_arr, "close": close_arr, "volume": volume_arr},
        index=dates,
    )


class TestFeatureEngineerBuild:
    def test_omits_indicators_below_minimum_window(self) -> None:
        engineer = FeatureEngineer()
        matrix = engineer.build(_ohlcv(30))
        assert "sma_200" in matrix.omitted_columns
        assert "sma_20" in matrix.included_columns

    def test_includes_all_indicators_with_enough_history(self) -> None:
        engineer = FeatureEngineer()
        matrix = engineer.build(_ohlcv(250))
        assert matrix.omitted_columns == ()
        assert "sma_200" in matrix.included_columns
        assert "adx_14" in matrix.included_columns

    def test_raw_and_scaled_share_the_same_columns(self) -> None:
        engineer = FeatureEngineer()
        matrix = engineer.build(_ohlcv(250))
        assert list(matrix.raw.columns) == list(matrix.scaled.columns)

    def test_scaled_columns_are_roughly_zero_mean(self) -> None:
        engineer = FeatureEngineer()
        matrix = engineer.build(_ohlcv(250))
        # Per-column mean over that column's own valid values — a joint
        # dropna() across all columns would bias the subset toward rows
        # where every indicator happens to be defined, which is a test
        # artifact, not a property of the scaler itself.
        means = matrix.scaled.apply(lambda col: col.dropna().mean())
        assert (means.abs() < 0.5).all()


class TestHandleMissingValues:
    def test_forward_fills_nans_and_drops_unfilled(self) -> None:
        df = pd.DataFrame({"a": [np.nan, np.nan, 1.0, np.nan, 2.0]})
        result = FeatureEngineer.handle_missing_values(df)
        assert not result["a"].isna().any()
        assert len(result) == 3
        assert list(result["a"]) == [1.0, 1.0, 2.0]


class TestToSupervisedDataset:
    def test_drops_rows_without_a_future_target(self) -> None:
        engineer = FeatureEngineer()
        ohlcv = _ohlcv(250)
        matrix = engineer.build(ohlcv)
        clean_features = FeatureEngineer.handle_missing_values(matrix.raw)
        aligned_close = ohlcv["close"].loc[clean_features.index]
        x, y = FeatureEngineer.to_supervised_dataset(clean_features, aligned_close, horizon_days=5)
        assert len(x) == len(y)
        assert len(x) < len(clean_features)


class TestClassificationLabelsFromReturns:
    def test_labels_up_movement_as_one(self) -> None:
        close = pd.Series([100.0, 105.0])
        labels = classification_labels_from_returns(close, horizon_days=1)
        assert labels.iloc[0] == 1

    def test_labels_down_movement_as_zero(self) -> None:
        close = pd.Series([100.0, 95.0])
        labels = classification_labels_from_returns(close, horizon_days=1)
        assert labels.iloc[0] == 0

    def test_last_rows_are_nan_without_a_future_price(self) -> None:
        close = pd.Series([100.0, 105.0])
        labels = classification_labels_from_returns(close, horizon_days=1)
        assert pd.isna(labels.iloc[-1])
