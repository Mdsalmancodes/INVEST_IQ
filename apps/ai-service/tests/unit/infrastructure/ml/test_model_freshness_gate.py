"""
Unit tests for Model Freshness Protection Gate (Phase 2 & Phase 3).

Verifies:
1. Date normalization (UTC vs IST, Timestamp, ISO strings, naive vs aware).
2. Staleness calculation: staleness_days = latest_market_date - model_training_end_date.
3. Gate enforcement:
   - staleness <= 7 days -> fresh (usable)
   - staleness > 7 days -> stale (excluded)
4. Integration with ModelLoader.load_model and load_all_models.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pandas as pd
import pytest

from src.domain.ml.entities import ModelVersion
from src.domain.ml.value_objects import ModelVersionId
from src.infrastructure.ml.model_registry.model_loader import (
    LoadedModels,
    ModelLoader,
    normalize_to_trading_date,
)


class TestTradingDateNormalization:
    """Verifies Phase 3: No accidental exclusions due to date formatting or timezone."""

    def test_normalize_naive_datetime(self):
        dt = datetime(2026, 9, 30, 18, 30, 0)
        assert normalize_to_trading_date(dt) == date(2026, 9, 30)

    def test_normalize_utc_datetime(self):
        dt = datetime(2026, 9, 30, 18, 30, 0, tzinfo=timezone.utc)
        assert normalize_to_trading_date(dt) == date(2026, 9, 30)

    def test_normalize_ist_datetime(self):
        ist = timezone(timedelta(hours=5, minutes=30))
        # 2026-10-01 00:00:00 IST is 2026-09-30 18:30:00 UTC
        dt = datetime(2026, 10, 1, 0, 0, 0, tzinfo=ist)
        assert normalize_to_trading_date(dt) == date(2026, 9, 30)

    def test_normalize_pandas_timestamp_naive(self):
        ts = pd.Timestamp("2026-09-30 18:30:00")
        assert normalize_to_trading_date(ts) == date(2026, 9, 30)

    def test_normalize_pandas_timestamp_utc(self):
        ts = pd.Timestamp("2026-09-30 18:30:00+00:00")
        assert normalize_to_trading_date(ts) == date(2026, 9, 30)

    def test_normalize_iso_string_naive(self):
        s = "2026-09-30T18:30:00"
        assert normalize_to_trading_date(s) == date(2026, 9, 30)

    def test_normalize_iso_string_utc(self):
        s = "2026-09-30T18:30:00+00:00"
        assert normalize_to_trading_date(s) == date(2026, 9, 30)

    def test_normalize_date_object(self):
        d = date(2026, 9, 30)
        assert normalize_to_trading_date(d) == date(2026, 9, 30)

    def test_normalize_none_raises(self):
        with pytest.raises(ValueError):
            normalize_to_trading_date(None)

    def test_normalize_invalid_type_raises(self):
        with pytest.raises(TypeError):
            normalize_to_trading_date(12345)


class TestModelStalenessGate:
    """Verifies Phase 2: Freshness gate calculation and exclusion."""

    @pytest.fixture
    def mock_repo(self):
        repo = MagicMock()
        repo.get_active_for_family_and_symbol = AsyncMock()
        return repo

    @pytest.fixture
    def loader(self, mock_repo, tmp_path):
        return ModelLoader(
            model_registry_repository=mock_repo,
            artifact_root=tmp_path,
            max_staleness_days=7,
        )

    def test_staleness_zero_days(self, loader):
        latest_market = "2026-09-30T18:30:00"
        training_end = "2026-09-30T18:30:00"
        is_stale, days = loader._is_model_stale(
            "lstm", "RELIANCE.NS", training_end, latest_market
        )
        assert not is_stale
        assert days == 0

    def test_staleness_six_days_usable(self, loader):
        latest_market = date(2026, 10, 6)
        training_end = date(2026, 9, 30)
        is_stale, days = loader._is_model_stale(
            "lstm", "RELIANCE.NS", training_end, latest_market
        )
        assert not is_stale
        assert days == 6

    def test_staleness_seven_days_boundary_usable(self, loader):
        latest_market = date(2026, 10, 7)
        training_end = date(2026, 9, 30)
        is_stale, days = loader._is_model_stale(
            "lstm", "RELIANCE.NS", training_end, latest_market
        )
        assert not is_stale
        assert days == 7

    def test_staleness_eight_days_excluded(self, loader):
        latest_market = date(2026, 10, 8)
        training_end = date(2026, 9, 30)
        is_stale, days = loader._is_model_stale(
            "lstm", "RELIANCE.NS", training_end, latest_market
        )
        assert is_stale
        assert days == 8

    def test_staleness_ten_days_excluded(self, loader):
        latest_market = "2026-10-10T18:30:00"
        training_end = "2026-09-30T18:30:00"
        is_stale, days = loader._is_model_stale(
            "lstm", "RELIANCE.NS", training_end, latest_market
        )
        assert is_stale
        assert days == 10

    @pytest.mark.asyncio
    async def test_load_model_excludes_stale_model(self, loader, mock_repo, tmp_path):
        # Create a mock active ModelVersion with stale training date
        artifact_file = tmp_path / "lstm" / "RELIANCE.NS" / "model.pt"
        artifact_file.parent.mkdir(parents=True, exist_ok=True)
        artifact_file.write_text("dummy")

        stale_version = ModelVersion(
            id=ModelVersionId.new(),
            family="lstm",
            symbol="RELIANCE.NS",
            version_tag="v1",
            trained_at=datetime(2026, 9, 20, 12, 0, 0),
            training_data_range_start=datetime(2025, 9, 20, 0, 0, 0),
            training_data_range_end=datetime(2026, 9, 20, 18, 30, 0),
            validation_metrics={"rmse": 10.0},
            status="active",
            artifact_location=str(artifact_file),
        )

        mock_repo.get_active_for_family_and_symbol.return_value = stale_version

        # Market date is 2026-09-30 -> staleness is 10 days (> 7)
        latest_market_bar = pd.Timestamp("2026-09-30 18:30:00")
        model = await loader.load_model(
            family="lstm",
            symbol="RELIANCE.NS",
            latest_market_date=latest_market_bar,
        )

        assert model is None, "Stale model must not be loaded"

    @pytest.mark.asyncio
    async def test_load_all_models_separates_fresh_and_stale(self, loader, mock_repo, tmp_path):
        fresh_artifact = tmp_path / "arima.pkl"
        fresh_artifact.write_text("dummy")
        stale_artifact = tmp_path / "lstm.pt"
        stale_artifact.write_text("dummy")

        fresh_version = ModelVersion(
            id=ModelVersionId.new(),
            family="arima",
            symbol="RELIANCE.NS",
            version_tag="v_fresh",
            trained_at=datetime(2026, 9, 30, 12, 0, 0),
            training_data_range_start=datetime(2025, 9, 30, 0, 0, 0),
            training_data_range_end=datetime(2026, 9, 30, 18, 30, 0),
            validation_metrics={"rmse": 5.0},
            status="active",
            artifact_location=str(fresh_artifact),
        )

        stale_version = ModelVersion(
            id=ModelVersionId.new(),
            family="lstm",
            symbol="RELIANCE.NS",
            version_tag="v_stale",
            trained_at=datetime(2026, 9, 10, 12, 0, 0),
            training_data_range_start=datetime(2025, 9, 10, 0, 0, 0),
            training_data_range_end=datetime(2026, 9, 10, 18, 30, 0),
            validation_metrics={"rmse": 15.0},
            status="active",
            artifact_location=str(stale_artifact),
        )

        async def get_active(family, symbol):
            if family == "arima":
                return fresh_version
            if family == "lstm":
                return stale_version
            return None

        mock_repo.get_active_for_family_and_symbol.side_effect = get_active

        with patch("src.infrastructure.ml.models.arima_model.ArimaModel.load", return_value="arima_instance"):
            result = await loader.load_all_models(
                symbol="RELIANCE.NS",
                latest_market_date=pd.Timestamp("2026-09-30 18:30:00"),
            )

        assert isinstance(result, LoadedModels)
        assert result.models["arima"] == "arima_instance"
        assert result.models["lstm"] is None  # Stale: excluded
        assert result.staleness_days["lstm"] == 20
        assert result.staleness_days["arima"] == 0
