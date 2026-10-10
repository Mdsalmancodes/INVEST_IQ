"""Unit tests for PortfolioRecommendationUseCase."""

from __future__ import annotations

import pytest

from src.application.ml.portfolio_recommendation_use_case import (
    PortfolioHolding,
    PortfolioRecommendationCommand,
    PortfolioRecommendationUseCase,
)
from src.domain.ml.exceptions import InsufficientDataError
from tests.unit.application.ml._fixtures import FakeMarketDataRepository, synthetic_bars


from unittest.mock import AsyncMock, MagicMock

class TestPortfolioRecommendationUseCase:
    async def test_raises_when_no_holdings_provided(self) -> None:
        predict_mock = MagicMock()
        use_case = PortfolioRecommendationUseCase(predict_mock)

        with pytest.raises(InsufficientDataError, match="at least one holding"):
            await use_case.execute(PortfolioRecommendationCommand(holdings=[]))

    async def test_raises_when_no_holding_has_data(self) -> None:
        predict_mock = MagicMock()
        predict_mock.execute = AsyncMock(side_effect=InsufficientDataError("No data available"))
        use_case = PortfolioRecommendationUseCase(predict_mock)

        with pytest.raises(InsufficientDataError, match="could be evaluated"):
            await use_case.execute(
                PortfolioRecommendationCommand(
                    holdings=[PortfolioHolding(symbol="AAPL", quantity=10)]
                )
            )

    async def test_evaluates_all_holdings_with_data(self) -> None:
        def make_decision():
            rec = MagicMock(verdict="buy", confidence=MagicMock(value=0.8), price_forecast=150.0, sentiment_score=0.5)
            return MagicMock(
                recommendation=rec,
                verdict="buy",
                confidence=0.8,
                price_forecast_1d=150.0,
                sentiment_score=0.5,
            )

        predict_mock = MagicMock()
        predict_mock.execute = AsyncMock(return_value=make_decision())
        use_case = PortfolioRecommendationUseCase(predict_mock)

        result = await use_case.execute(
            PortfolioRecommendationCommand(
                holdings=[
                    PortfolioHolding(symbol="AAPL", quantity=10),
                    PortfolioHolding(symbol="MSFT", quantity=5),
                ]
            )
        )

        assert len(result.items) == 2
        assert result.overall_verdict in {"buy", "sell", "hold"}
        assert -1.0 <= result.overall_sentiment_score <= 1.0

    async def test_skips_holdings_without_market_data(self) -> None:
        async def fake_predict(symbol, **kwargs):
            if symbol == "UNKNOWN":
                raise InsufficientDataError("No market data")
            rec = MagicMock(verdict="buy", confidence=MagicMock(value=0.8), price_forecast=150.0, sentiment_score=0.5)
            return MagicMock(
                recommendation=rec,
                verdict="buy",
                confidence=0.8,
                price_forecast_1d=150.0,
                sentiment_score=0.5,
            )

        predict_mock = MagicMock()
        predict_mock.execute = AsyncMock(side_effect=fake_predict)
        use_case = PortfolioRecommendationUseCase(predict_mock)

        result = await use_case.execute(
            PortfolioRecommendationCommand(
                holdings=[
                    PortfolioHolding(symbol="AAPL", quantity=10),
                    PortfolioHolding(symbol="UNKNOWN", quantity=5),
                ]
            )
        )

        assert len(result.items) == 1
        assert result.items[0].symbol == "AAPL"
