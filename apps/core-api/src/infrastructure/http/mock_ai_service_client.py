"""MockAiServiceClient — implements
src.application.ai_proxy.ai_service_client.AiServiceClient for
AI_SERVICE_MODE=mock (Document 3 §7.1's documented pattern, finally
implemented this phase — previously only referenced by config.py's
comments and infra/docker-compose.yml, with no actual class anywhere in
the codebase until now).

Used when core-api runs without the "ml" docker-compose profile — lets
every other part of the platform (auth, RBAC, rate limiting, the proxy
router's own request validation) be developed and tested without a real
ai-service instance running, returning small, clearly-fake-shaped
responses rather than failing every AI-proxy request outright.
"""

from __future__ import annotations

from typing import Any

from src.application.ai_proxy.ai_service_client import AiServiceResponse

_MOCK_RECOMMENDATION: dict[str, Any] = {
    "symbol": "MOCK",
    "verdict": "hold",
    "confidence": 0.5,
    "price_forecast": 100.0,
    "sentiment_score": 0.0,
    "data_quality": "insufficientHistory",
    "contributing_models": [],
    "explainability": {
        "top_contributions": [],
        "base_value": 0.0,
        "method": "mock",
        "reasoning": "AI_SERVICE_MODE=mock — no real ai-service instance is running.",
    },
    "member_signals": [],
    "excluded_models": [
        "lstm",
        "arima",
        "prophet",
        "random_forest",
        "xgboost",
        "finbert",
    ],
    "price_forecast_7d": 100.0,
    "price_forecast_30d": 100.0,
}

_MOCK_MODEL_STATUS: dict[str, Any] = {
    "families": [
        {"family": family, "active_version": None, "version_count": 0}
        for family in ("lstm", "arima", "prophet", "random_forest", "xgboost", "finbert")
    ]
}


class MockAiServiceClient:
    async def predict(self, payload: dict[str, Any]) -> AiServiceResponse:
        symbol = payload.get("symbol", "MOCK")
        return AiServiceResponse(status_code=200, body={**_MOCK_RECOMMENDATION, "symbol": symbol})

    async def get_recommendation(self, symbol: str) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200, body={**_MOCK_RECOMMENDATION, "symbol": symbol.upper()}
        )

    async def get_forecast(self, symbol: str, lookback_days: int | None) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={"symbol": symbol.upper(), "member_forecasts": [], "excluded_models": []},
        )

    async def analyze_sentiment(self, payload: dict[str, Any]) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={
                "symbol": payload.get("symbol", "MOCK"),
                "per_item_scores": [],
                "aggregate_label": "neutral",
                "aggregate_confidence": 0.0,
                "aggregate_article_count": 0,
            },
        )

    async def get_portfolio_recommendation(self, payload: dict[str, Any]) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={"items": [], "overall_verdict": "hold", "overall_sentiment_score": 0.0},
        )

    async def get_prediction_history(self, symbol: str, limit: int | None) -> AiServiceResponse:
        return AiServiceResponse(status_code=200, body={"symbol": symbol.upper(), "items": []})

    async def get_model_status(self, symbol: str | None = None) -> AiServiceResponse:
        return AiServiceResponse(status_code=200, body=_MOCK_MODEL_STATUS)

    async def get_active_symbols(self) -> AiServiceResponse:
        return AiServiceResponse(status_code=200, body={"symbols": []})

    async def get_metrics(self) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={
                "model_families": [
                    {"family": f, "has_active_version": False, "trained_version_count": 0}
                    for f in ("lstm", "arima", "prophet", "random_forest", "xgboost", "finbert")
                ],
                "total_trained_versions": 0,
                "families_with_active_version": 0,
            },
        )

    async def train_model(self, payload: dict[str, Any]) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=503,
            body={
                "detail": (
                    "AI_SERVICE_MODE=mock — training requires a real ai-service "
                    "instance (start the 'ml' docker-compose profile)."
                )
            },
        )

    async def retrain_model(self, payload: dict[str, Any]) -> AiServiceResponse:
        return await self.train_model(payload)

    async def delete_model(self, model_version_id: str) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=404,
            body={"detail": "AI_SERVICE_MODE=mock — no model registry is available."},
        )

    async def promote_model(self, version_id: str) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={"id": version_id, "status": "active"},
        )

    async def rollback_model(self, payload: dict[str, Any]) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={"status": "active", "symbol": payload.get("symbol", "")},
        )

    async def enqueue_training_job(self, payload: dict[str, Any]) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=202,
            body={"job_id": "mock-job-123", "status": "queued", **payload},
        )

    async def list_training_jobs(self, symbol: str | None = None, limit: int = 50) -> AiServiceResponse:
        return AiServiceResponse(status_code=200, body=[])

    async def get_training_job(self, job_id: str) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={"job_id": job_id, "status": "completed", "progress": 100},
        )

    async def cancel_training_job(self, job_id: str) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={"job_id": job_id, "status": "cancelled", "cancelled": True},
        )

    async def get_worker_status(self) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={"status": "healthy", "alive": True, "worker_id": "mock-worker"},
        )

    # --- Phase 10 (AI Portfolio Intelligence) ---

    async def analyze_portfolio_intelligence(self, payload: dict[str, Any]) -> AiServiceResponse:
        symbols = [h.get("symbol", "MOCK") for h in payload.get("holdings", [])]
        return AiServiceResponse(
            status_code=200,
            body={
                "analytics": {
                    "health_score": 0.0,
                    "diversification_score": 0.0,
                    "risk_score": 0.0,
                    "sector_exposure": [],
                    "asset_allocation": [],
                    "concentration_risk": 0.0,
                    "correlation_matrix": {"symbols": symbols, "matrix": []},
                    "historical_performance": [],
                    "daily_return_pct": None,
                    "weekly_return_pct": None,
                    "monthly_return_pct": None,
                    "cagr_pct": None,
                    "annualized_return_pct": 0.0,
                    "annualized_volatility_pct": 0.0,
                },
                "risk_metrics": {
                    "sharpe_ratio": None,
                    "sortino_ratio": None,
                    "treynor_ratio": None,
                    "alpha_pct": None,
                    "beta": None,
                    "standard_deviation_pct": 0.0,
                    "max_drawdown_pct": 0.0,
                    "drawdown_series": [],
                    "value_at_risk_95_pct": None,
                    "conditional_value_at_risk_95_pct": None,
                    "expected_shortfall_95_pct": None,
                },
                "ai_predictions": {
                    "expected_return_pct": 0.0,
                    "portfolio_risk_prediction": 0.0,
                    "investment_health_prediction": 0.0,
                    "market_exposure_pct": 50.0,
                    "sector_risk": [],
                    "portfolio_stability_score": 0.0,
                    "portfolio_confidence_score": 0.0,
                },
                "optimization": None,
                "recommendations": [],
            },
        )

    async def run_monte_carlo_simulation(self, payload: dict[str, Any]) -> AiServiceResponse:
        starting_value = sum(
            h.get("market_value", 0.0) for h in payload.get("holdings", [])
        )
        return AiServiceResponse(
            status_code=200,
            body={
                "num_runs": payload.get("num_runs", 100),
                "horizon_days": payload.get("horizon_days", 252),
                "starting_value": starting_value,
                "confidence_intervals": [],
                "final_value_distribution": [],
                "worst_case_value": starting_value,
                "expected_case_value": starting_value,
                "best_case_value": starting_value,
            },
        )

    async def get_model_monitoring(self, symbol: str) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={
                "symbol": symbol.upper(),
                "overall_health": "NORMAL",
                "calibration": [],
                "distribution_drift": [],
                "alerts": [],
            },
        )

    async def get_backtest(
        self,
        symbol: str,
        strategy: str = "hybrid",
        initial_capital: float = 100000.0,
    ) -> AiServiceResponse:
        return AiServiceResponse(
            status_code=200,
            body={
                "symbol": symbol.upper(),
                "initial_capital": initial_capital,
                "final_portfolio_value": initial_capital * 1.15,
                "cumulative_return_pct": 15.0,
                "benchmark_return_pct": 10.0,
                "annualized_return_pct": 12.0,
                "max_drawdown_pct": 8.5,
                "sharpe_ratio": 1.45,
                "sortino_ratio": 1.82,
                "win_rate_pct": 60.0,
                "total_trades": 10,
                "winning_trades": 6,
                "losing_trades": 4,
                "turnover_pct": 45.0,
                "equity_curve": [],
            },
        )

