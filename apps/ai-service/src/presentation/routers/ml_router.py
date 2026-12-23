from __future__ import annotations

import asyncio
import traceback
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

# ============================================================================
# APPLICATION - USE CASES
# ============================================================================

from src.application.ml.delete_model_use_case import (
    DeleteModelCommand,
    DeleteModelUseCase,
)

from src.application.ml.forecast_use_case import (
    ForecastCommand,
    ForecastUseCase,
)

from src.application.ml.model_status_use_case import (
    ModelStatusUseCase,
)

from src.application.ml.portfolio_recommendation_use_case import (
    PortfolioHolding,
    PortfolioRecommendationCommand,
    PortfolioRecommendationUseCase,
)

from src.application.ml.predict_use_case import (
    PredictUseCase,
)

from src.application.ml.prediction_history_use_case import (
    PredictionHistoryQuery,
    PredictionHistoryUseCase,
)

from src.application.ml.sentiment_analysis_use_case import (
    SentimentAnalysisCommand,
    SentimentAnalysisUseCase,
)

from src.application.ml.train_model_use_case import (
    RetrainModelUseCase,
    TrainModelCommand,
    TrainModelResult,
    TrainModelUseCase,
)

# ============================================================================
# DOMAIN
# ============================================================================

from src.domain.ml.exceptions import (
    MlDomainError,
    ModelVersionNotFoundError,
)

from src.domain.ml.value_objects import (
    ExplainabilityPayload,
)

# ============================================================================
# INFRASTRUCTURE
# ============================================================================

from src.infrastructure.http.market_data_repository import (
    MarketDataUnavailableError,
)

# ============================================================================
# DEPENDENCIES
# ============================================================================

from src.presentation.dependencies.ml_use_cases import (
    get_delete_model_use_case,
    get_forecast_use_case,
    get_model_registry_repository,
    get_model_status_use_case,
    get_portfolio_recommendation_use_case,
    get_predict_use_case,
    get_prediction_history_use_case,
    get_retrain_model_use_case,
    get_sentiment_analysis_use_case,
    get_train_model_use_case,
)

from src.application.ml.training_job_queue import TrainingJobQueue
from src.domain.ml.repositories import ModelRegistryRepository

# ============================================================================
# DTOs
# ============================================================================

from src.presentation.dto.ml_dto import (
    EnqueueTrainingJobRequest,
    ExplainabilityResponse,
    FeatureContributionResponse,
    ForecastResponse,
    HorizonPointResponse,
    MemberForecastResponse,
    MemberSignalResponse,
    ModelFamilyStatusResponse,
    ModelStatusResponse,
    ModelVersionResponse,
    PortfolioRecommendationItemResponse,
    PortfolioRecommendationRequest,
    PortfolioRecommendationResponse,
    PredictRequest,
    PredictionHistoryResponse,
    PredictionRunResponse,
    RecommendationResponse,
    RollbackModelRequest,
    SentimentAnalysisRequest,
    SentimentAnalysisResponse,
    SentimentItemResponse,
    TrainingJobListResponse,
    TrainingJobResponse,
    TrainModelRequest,
    TrainModelResponse,
    WorkerHeartbeatResponse,
)

# ============================================================================
# EXCEPTION HANDLER
# ============================================================================

from src.presentation.ml_exception_handlers import (
    raise_ml_exception_as_http,
)


# ============================================================================
# ROUTER
# ============================================================================

router = APIRouter(
    prefix="/api/v1/ml",
    tags=["ml"],
)


# ============================================================================
# HELPERS
# ============================================================================


def _enum_value(value):
    """
    Safely extract the underlying value from an Enum.

    If the object is not an Enum, return it unchanged.
    """

    return (
        value.value
        if hasattr(value, "value")
        else value
    )


def _raise_domain_exception_as_http(
    exc: Exception,
) -> None:
    """
    Convert known ML domain exceptions into HTTP exceptions.

    Unknown exceptions are re-raised unchanged.
    """

    if isinstance(exc, MlDomainError):
        raise_ml_exception_as_http(exc)

    raise exc


def _explainability_to_response(
    explainability: ExplainabilityPayload,
    shap_metadata: dict | None = None,
) -> ExplainabilityResponse:
    """
    Convert domain ExplainabilityPayload into
    the presentation/API response DTO.
    """
    meta = shap_metadata or {}
    return ExplainabilityResponse(
        top_contributions=[
            FeatureContributionResponse(
                name=contribution.name,
                value=float(contribution.value),
                direction=contribution.direction,
            )
            for contribution in explainability.top_contributions
        ],
        base_value=float(
            explainability.base_value
        ),
        method=explainability.method,
        reasoning=explainability.reasoning,
        explained_model=meta.get("explained_model"),
        shap_base_value=meta.get("shap_base_value"),
        output_scale=meta.get("output_scale"),
        attribution_scope=meta.get("attribution_scope"),
    )


def _decision_result_to_response(
    result,
) -> RecommendationResponse:
    """
    Convert PredictUseCase / DecisionEngine result
    into the public API response.
    """

    rec = result.recommendation

    confidence_value = (
        rec.confidence.value
        if hasattr(
            rec.confidence,
            "value",
        )
        else rec.confidence
    )

    consensus_prob = getattr(
        result,
        "consensus_probability",
        getattr(rec, "consensus_probability", None),
    )
    delta_val = getattr(
        result,
        "delta",
        getattr(rec, "delta", None),
    )
    cal_probs = getattr(
        result,
        "calibrated_probabilities",
        getattr(rec, "calibrated_probabilities", {}),
    )
    warnings_list = list(
        getattr(
            result,
            "advisory_warnings",
            getattr(rec, "advisory_warnings", ()),
        )
    )
    div_flag = bool(
        getattr(
            result,
            "divergence_flag",
            getattr(rec, "divergence_flag", False),
        )
    )

    contributing_list = [
        _enum_value(model)
        for model in rec.contributing_models
    ]
    price_consensus_order = ("xgboost", "random_forest", "lstm", "arima")
    active_price_models = [
        m for m in price_consensus_order if m in contributing_list
    ]
    auxiliary_models = [m for m in ("finbert",) if m in contributing_list]
    experimental_models = ["prophet"]
    unexpected_exclusions = [
        m for m in price_consensus_order if m not in active_price_models
    ]
    ensemble_status = "full" if len(active_price_models) == 4 else "partial"

    return RecommendationResponse(
        symbol=rec.symbol,
        verdict=_enum_value(
            rec.verdict
        ),
        confidence=float(
            confidence_value
        ),
        price_forecast=float(
            rec.price_forecast
        ),
        sentiment_score=float(
            rec.sentiment_score
        ),
        data_quality=_enum_value(
            rec.data_quality
        ),
        contributing_models=contributing_list,
        explainability=_explainability_to_response(
            rec.explainability,
            shap_metadata=getattr(result, "shap_metadata", None),
        ),
        member_signals=[
            MemberSignalResponse(
                model_family=_enum_value(
                    signal.model_family
                ),
                signal=float(
                    signal.signal
                ),
                confidence=float(
                    signal.confidence
                ),
                weight=float(
                    signal.weight
                ),
                raw_probability=(
                    float(signal.raw_probability)
                    if getattr(signal, "raw_probability", None) is not None
                    else None
                ),
                calibrated_probability=(
                    float(signal.calibrated_probability)
                    if getattr(signal, "calibrated_probability", None) is not None
                    else None
                ),
            )
            for signal in result.member_signals
        ],
        excluded_models=[
            _enum_value(model)
            for model in result.excluded_models
        ],
        price_forecast_7d=float(
            result.price_forecast_7d
        ),
        price_forecast_30d=float(
            result.price_forecast_30d
        ),
        consensus_probability=(
            float(consensus_prob)
            if consensus_prob is not None
            else None
        ),
        delta=(
            float(delta_val)
            if delta_val is not None
            else None
        ),
        calibrated_probabilities={
            str(k): float(v)
            for k, v in cal_probs.items()
        },
        advisory_warnings=warnings_list,
        divergence_flag=div_flag,
        exclusion_reasons=getattr(result, "exclusion_reasons", {}),
        active_price_models=active_price_models,
        expected_price_models_count=4,
        ensemble_status=ensemble_status,
        auxiliary_models=auxiliary_models,
        experimental_models=experimental_models,
        unexpected_exclusions=unexpected_exclusions,
        reference_price=float(rec.explainability.base_value),
        risk_metrics=getattr(result, "risk_metrics", {}),
    )


def _model_version_to_response(
    model_version,
) -> ModelVersionResponse:
    """
    Convert a domain ModelVersion entity into
    the public ModelVersionResponse DTO.
    """

    start_dt = getattr(model_version, "training_data_range_start", None)
    end_dt = getattr(model_version, "training_data_range_end", None)
    raw_metrics = getattr(model_version, "validation_metrics", None) or {}
    clean_metrics = {
        str(k): float(v)
        for k, v in raw_metrics.items()
        if isinstance(v, (int, float))
    }

    return ModelVersionResponse(
        id=str(
            model_version.id.value
        ),
        version_tag=model_version.version_tag,
        trained_at=model_version.trained_at.isoformat(),
        status=_enum_value(
            model_version.status
        ),
        artifact_location=model_version.artifact_location,
        training_data_range_start=(
            start_dt.isoformat() if hasattr(start_dt, "isoformat") else None
        ),
        training_data_range_end=(
            end_dt.isoformat() if hasattr(end_dt, "isoformat") else None
        ),
        validation_metrics=clean_metrics,
    )


def _train_result_to_response(
    result: TrainModelResult,
    message: str,
) -> TrainModelResponse:
    """
    Convert TrainModelResult into the public API response.
    """

    model_version = result.model_version

    return TrainModelResponse(
        success=True,
        message=message,
        model_version=_model_version_to_response(
            model_version
        ),
        validation_metrics={
            str(key): float(value)
            for key, value in result.validation_metrics.items()
        },
    )


# ============================================================================
# PREDICT
# ============================================================================


@router.post(
    "/predict",
    response_model=RecommendationResponse,
)
async def predict(
    body: PredictRequest,
    use_case: Annotated[
        PredictUseCase,
        Depends(get_predict_use_case),
    ],
) -> RecommendationResponse:

    try:
        print(
            "=============================================================="
        )
        print("🔥 PREDICT REQUEST")
        print("📌 INPUT:", body)

        clean_symbol = (
            body.symbol
            .upper()
            .strip()
        )

        if not clean_symbol:
            raise ValueError(
                "symbol must not be empty"
            )

        result = await use_case.execute(
            symbol=clean_symbol,
            news_texts=body.news_texts,
            lookback_days=body.lookback_days,
            is_test=bool(getattr(body, "is_test", False)),
        )

        print(
            "🔥 RAW PREDICTION RESULT:",
            result,
        )

        response = _decision_result_to_response(
            result
        )

        print(
            "🔥 FINAL PREDICTION RESPONSE:",
            response,
        )

        print(
            "=============================================================="
        )

        return response

    except ValueError as exc:
        print(
            "❌ PREDICT VALIDATION ERROR:",
            str(exc),
        )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )

    except (
        MlDomainError,
        MarketDataUnavailableError,
    ) as exc:

        print(
            "❌ PREDICT DOMAIN ERROR:",
            str(exc),
        )

        _raise_domain_exception_as_http(exc)
        raise

    except Exception as exc:

        print(
            "💥 PREDICT UNEXPECTED ERROR:",
            str(exc),
        )

        traceback.print_exc()

        raise


# ============================================================================
# RECOMMENDATION
# ============================================================================


@router.get(
    "/recommendation/{symbol}",
    response_model=RecommendationResponse,
)
async def get_recommendation(
    symbol: str,
    use_case: Annotated[
        PredictUseCase,
        Depends(get_predict_use_case),
    ],
) -> RecommendationResponse:

    try:
        print(
            "=============================================================="
        )
        print(
            "🎯 RECOMMENDATION REQUEST:",
            symbol,
        )

        clean_symbol = (
            symbol
            .upper()
            .strip()
        )

        if not clean_symbol:
            raise ValueError(
                "symbol must not be empty"
            )

        result = await use_case.execute(
            symbol=clean_symbol,
            news_texts=[],
            lookback_days=400,
        )

        response = _decision_result_to_response(
            result
        )

        print(
            "🎯 RECOMMENDATION RESPONSE:",
            response,
        )

        print(
            "=============================================================="
        )

        return response

    except (
        MlDomainError,
        MarketDataUnavailableError,
    ) as exc:

        print(
            "❌ RECOMMENDATION DOMAIN ERROR:",
            str(exc),
        )

        _raise_domain_exception_as_http(exc)
        raise

    except Exception as exc:

        print(
            "💥 RECOMMENDATION ERROR:",
            str(exc),
        )

        traceback.print_exc()

        raise


# ============================================================================
# FORECAST
# ============================================================================


@router.get(
    "/forecast/{symbol}",
    response_model=ForecastResponse,
)
async def get_forecast(
    symbol: str,
    lookback_days: int = Query(
        default=400,
        ge=30,
        le=2000,
    ),
    use_case: Annotated[
        ForecastUseCase,
        Depends(get_forecast_use_case),
    ] = None,
) -> ForecastResponse:

    try:
        print(
            "=============================================================="
        )
        print("📈 FORECAST REQUEST")
        print("📌 SYMBOL:", symbol)
        print("📌 LOOKBACK DAYS:", lookback_days)

        clean_symbol = (
            symbol
            .upper()
            .strip()
        )

        if not clean_symbol:
            raise ValueError(
                "symbol must not be empty"
            )

        result = await use_case.execute(
            ForecastCommand(
                symbol=clean_symbol,
                lookback_days=lookback_days,
            )
        )

        print(
            "📈 FORECAST RAW RESULT:",
            result,
        )

        member_forecasts = []

        for forecast in result.member_forecasts:

            confidence_value = (
                forecast.confidence.value
                if hasattr(
                    forecast.confidence,
                    "value",
                )
                else forecast.confidence
            )

            points = []

            for point in forecast.points:

                points.append(
                    HorizonPointResponse(
                        horizon_days=int(
                            point.horizon_days
                        ),
                        predicted_price=float(
                            point.predicted_price
                        ),
                        lower_bound=float(
                            point.lower_bound
                        ),
                        upper_bound=float(
                            point.upper_bound
                        ),
                    )
                )

            member_forecasts.append(
                MemberForecastResponse(
                    model_family=_enum_value(
                        forecast.model_family
                    ),
                    points=points,
                    confidence=float(
                        confidence_value
                    ),
                    data_quality=_enum_value(
                        forecast.data_quality
                    ),
                )
            )

        response = ForecastResponse(
            symbol=result.symbol,
            member_forecasts=member_forecasts,
            excluded_models=[
                _enum_value(model)
                for model in result.excluded_models
            ],
            reference_price=getattr(result, "reference_price", None),
            market_data_cutoff=getattr(result, "market_data_cutoff", None),
            daily_volatility=getattr(result, "daily_volatility", None),
            interval_methodology=getattr(result, "interval_methodology", None),
            prophet_divergence_note=getattr(result, "prophet_divergence_note", None),
        )

        print(
            "📈 FORECAST RESPONSE:",
            response,
        )

        print(
            "=============================================================="
        )

        return response

    except (
        MlDomainError,
        MarketDataUnavailableError,
    ) as exc:

        print(
            "❌ FORECAST DOMAIN ERROR:",
            str(exc),
        )

        _raise_domain_exception_as_http(exc)
        raise

    except Exception as exc:

        print(
            "💥 FORECAST ERROR:",
            str(exc),
        )

        traceback.print_exc()

        raise


# ============================================================================
# SENTIMENT ANALYSIS
# ============================================================================


@router.post(
    "/sentiment",
    response_model=SentimentAnalysisResponse,
)
async def analyze_sentiment(
    body: SentimentAnalysisRequest,
    use_case: Annotated[
        SentimentAnalysisUseCase,
        Depends(get_sentiment_analysis_use_case),
    ],
) -> SentimentAnalysisResponse:
    """
    Analyze financial/news sentiment using FinBERT.

    Flow:

        Request
            ↓
        SentimentAnalysisCommand
            ↓
        SentimentAnalysisUseCase
            ↓
        FinBertModel
            ↓
        per-item sentiment
            ↓
        aggregate sentiment
            ↓
        API response

    FinBERT inference is synchronous, therefore it is executed
    inside asyncio.to_thread() so the FastAPI event loop remains
    responsive.
    """

    try:
        print(
            "=============================================================="
        )
        print(
            "🧠 SENTIMENT ANALYSIS REQUEST:",
            body,
        )

        clean_symbol = (
            body.symbol
            .upper()
            .strip()
        )

        if not clean_symbol:
            raise ValueError(
                "symbol must not be empty"
            )

        command = SentimentAnalysisCommand(
            symbol=clean_symbol,
            texts=body.texts,
        )

        result = await asyncio.to_thread(
            use_case.execute,
            command,
        )

        print(
            "🧠 SENTIMENT ANALYSIS RESULT:",
            result,
        )

        response = SentimentAnalysisResponse(
            symbol=result.symbol,

            per_item_scores=[
                SentimentItemResponse(
                    label=_enum_value(
                        score.label
                    ),
                    confidence=float(
                        score.confidence.value
                    ),
                    source_text=score.source_text,
                )
                for score in result.per_item_scores
            ],

            aggregate_label=_enum_value(
                result.aggregate_score.label
            ),

            aggregate_confidence=float(
                result.aggregate_score.confidence.value
            ),

            aggregate_article_count=len(
                result.per_item_scores
            ),
        )

        print(
            "🧠 SENTIMENT ANALYSIS RESPONSE:",
            response,
        )

        print(
            "=============================================================="
        )

        return response

    except MlDomainError as exc:

        print(
            "❌ SENTIMENT DOMAIN ERROR:",
            str(exc),
        )

        _raise_domain_exception_as_http(exc)
        raise

    except Exception as exc:

        print(
            "💥 SENTIMENT ANALYSIS ERROR:",
            str(exc),
        )

        traceback.print_exc()

        raise


# ============================================================================
# PORTFOLIO RECOMMENDATION
# ============================================================================


@router.post(
    "/portfolio-recommendation",
    response_model=PortfolioRecommendationResponse,
)
async def portfolio_recommendation(
    body: PortfolioRecommendationRequest,
    use_case: Annotated[
        PortfolioRecommendationUseCase,
        Depends(
            get_portfolio_recommendation_use_case
        ),
    ],
) -> PortfolioRecommendationResponse:

    try:
        print(
            "=============================================================="
        )
        print(
            "💼 PORTFOLIO RECOMMENDATION REQUEST"
        )
        print(
            "📌 HOLDINGS:",
            body.holdings,
        )
        print(
            "📌 LOOKBACK DAYS:",
            body.lookback_days,
        )

        holdings = []

        for holding in body.holdings:

            clean_symbol = (
                holding.symbol
                .upper()
                .strip()
            )

            if not clean_symbol:
                raise ValueError(
                    "holding symbol must not be empty"
                )

            holdings.append(
                PortfolioHolding(
                    symbol=clean_symbol,
                    quantity=float(
                        holding.quantity
                    ),
                )
            )

        command = PortfolioRecommendationCommand(
            holdings=holdings,
            lookback_days=body.lookback_days,
        )

        result = await use_case.execute(
            command
        )

        print(
            "💼 PORTFOLIO RAW RESULT:",
            result,
        )

        items = []

        for item in result.items:

            recommendation = (
                item.decision.recommendation
            )

            confidence_value = (
                recommendation.confidence.value
                if hasattr(
                    recommendation.confidence,
                    "value",
                )
                else recommendation.confidence
            )

            items.append(
                PortfolioRecommendationItemResponse(
                    symbol=item.symbol,
                    quantity=float(
                        item.quantity
                    ),
                    verdict=_enum_value(
                        recommendation.verdict
                    ),
                    confidence=float(
                        confidence_value
                    ),
                    price_forecast=float(
                        recommendation.price_forecast
                    ),
                )
            )

        overall_verdict = _enum_value(
            result.overall_verdict
        )

        response = PortfolioRecommendationResponse(
            items=items,
            overall_verdict=overall_verdict,
            overall_sentiment_score=float(
                result.overall_sentiment_score
            ),
        )

        print(
            "💼 PORTFOLIO RECOMMENDATION RESPONSE:",
            response,
        )

        print(
            "=============================================================="
        )

        return response

    except ValueError as exc:
        print(
            "❌ PORTFOLIO RECOMMENDATION VALIDATION ERROR:",
            str(exc),
        )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )

    except (
        MlDomainError,
        MarketDataUnavailableError,
    ) as exc:

        print(
            "❌ PORTFOLIO RECOMMENDATION DOMAIN ERROR:",
            str(exc),
        )

        _raise_domain_exception_as_http(exc)
        raise

    except Exception as exc:

        print(
            "💥 PORTFOLIO RECOMMENDATION ERROR:",
            str(exc),
        )

        traceback.print_exc()

        raise


# ============================================================================
# PREDICTION HISTORY
# ============================================================================


@router.get(
    "/predictions/{symbol}/history",
    response_model=PredictionHistoryResponse,
)
async def get_prediction_history(
    symbol: str,
    use_case: Annotated[
        PredictionHistoryUseCase,
        Depends(get_prediction_history_use_case),
    ],
) -> PredictionHistoryResponse:

    try:
        print(
            "=============================================================="
        )
        print(
            "📜 PREDICTION HISTORY REQUEST:",
            symbol,
        )

        clean_symbol = (
            symbol
            .upper()
            .strip()
        )

        if not clean_symbol:
            raise ValueError(
                "symbol must not be empty"
            )

        query = PredictionHistoryQuery(
            symbol=clean_symbol,
            limit=20,
        )

        if hasattr(use_case, "execute_reconciled"):
            reconciled = await use_case.execute_reconciled(query)
            items = [
                PredictionRunResponse(
                    id=rec.id,
                    symbol=rec.symbol,
                    ensemble_price=rec.ensemble_price,
                    ensemble_confidence=rec.ensemble_confidence,
                    data_quality=rec.data_quality,
                    created_at=rec.created_at,
                    actual_price=rec.actual_price,
                    reference_price=rec.reference_price,
                    target_session_date=rec.target_session_date,
                    forecast_horizon_days=rec.forecast_horizon_days,
                    market_data_cutoff=rec.market_data_cutoff,
                    model_versions=rec.model_versions,
                    absolute_error=rec.absolute_error,
                    percentage_error=rec.percentage_error,
                    direction_correct=rec.direction_correct,
                    reconciliation_status=rec.reconciliation_status,
                )
                for rec in reconciled
            ]
        else:
            runs = await use_case.execute(query)
            items = [
                PredictionRunResponse(
                    id=str(run.id.value),
                    symbol=run.symbol,
                    ensemble_price=float(run.ensemble_price),
                    ensemble_confidence=float(run.ensemble_confidence.value),
                    data_quality=_enum_value(run.data_quality),
                    created_at=run.created_at.isoformat(),
                    actual_price=(
                        float(run.actual_price)
                        if run.actual_price is not None
                        else None
                    ),
                )
                for run in runs
            ]

        print(
            "📜 PREDICTION HISTORY RECORDS:",
            len(items),
        )

        response = PredictionHistoryResponse(
            symbol=clean_symbol,
            items=items,
        )

        print(
            "📜 PREDICTION HISTORY RESPONSE:",
            response,
        )

        print(
            "=============================================================="
        )

        return response

    except (
        MlDomainError,
        MarketDataUnavailableError,
    ) as exc:

        print(
            "❌ PREDICTION HISTORY DOMAIN ERROR:",
            str(exc),
        )

        _raise_domain_exception_as_http(exc)
        raise

    except Exception as exc:

        print(
            "💥 PREDICTION HISTORY ERROR:",
            str(exc),
        )

        traceback.print_exc()

        raise


# ============================================================================
# ACTIVE SYMBOLS (PUBLIC CATALOG READ — VERIFIED REGISTRY STATE)
# ============================================================================


@router.get(
    "/models/active-symbols",
    response_model=dict[str, object],
)
async def get_active_symbols(
    registry: Annotated[
        ModelRegistryRepository,
        Depends(get_model_registry_repository),
    ],
) -> dict[str, object]:
    """Return every symbol that has at least one ACTIVE trained model in the registry.

    Strictly read-only. Excludes candidate, archived, and retired entries so callers
    can verify true AI readiness directly from the model registry rather than guessing
    from database instrument rows.
    """
    trainable_families = ("lstm", "arima", "prophet", "random_forest", "xgboost")
    price_consensus_order = ("xgboost", "random_forest", "lstm", "arima")

    by_symbol: dict[str, dict[str, object]] = {}
    for family in trainable_families:
        versions = await registry.list_for_family(family)
        for version in versions:
            if _enum_value(version.status) != "active":
                continue
            sym = version.symbol.upper().strip()
            if not sym:
                continue
            entry = by_symbol.setdefault(
                sym,
                {
                    "families": set(),
                    "latest_trained_at": None,
                },
            )
            families_set: set[str] = entry["families"]  # type: ignore[assignment]
            families_set.add(family)
            trained_at_iso = (
                version.trained_at.isoformat()
                if hasattr(version.trained_at, "isoformat")
                else str(version.trained_at)
            )
            current_latest = entry["latest_trained_at"]
            if current_latest is None or trained_at_iso > str(current_latest):
                entry["latest_trained_at"] = trained_at_iso

    results: list[dict[str, object]] = []
    for sym in sorted(by_symbol):
        entry = by_symbol[sym]
        families_set = entry["families"]  # type: ignore[assignment]
        active_price_models = [m for m in price_consensus_order if m in families_set]
        price_count = len(active_price_models)
        results.append(
            {
                "symbol": sym,
                "active_families": sorted(families_set),
                "active_price_models": active_price_models,
                "active_price_models_count": price_count,
                "ensemble_status": "full" if price_count == 4 else "partial",
                "is_ai_ready": price_count == 4,
                "latest_trained_at": entry["latest_trained_at"],
            }
        )

    return {"symbols": results}


# ============================================================================
# MODEL STATUS
# ============================================================================


@router.get(
    "/models/status",
    response_model=ModelStatusResponse,
)
async def get_model_status(
    use_case: Annotated[
        ModelStatusUseCase,
        Depends(get_model_status_use_case),
    ],
    symbol: Annotated[
        str | None,
        Query(description="Filter model status by stock symbol"),
    ] = None,
) -> ModelStatusResponse:

    try:
        statuses = await use_case.execute(symbol=symbol)

        families = [
            ModelFamilyStatusResponse(
                family=_enum_value(
                    status.family
                ),
                active_version=(
                    _model_version_to_response(
                        status.active_version
                    )
                    if status.active_version is not None
                    else None
                ),
                version_count=int(
                    status.version_count
                ),
                all_versions=[
                    _model_version_to_response(v)
                    for v in getattr(status, "all_versions", ())
                ],
            )
            for status in statuses
        ]

        from src.application.ml.lifecycle_service import get_lifecycle_schedule_state

        sched_state = get_lifecycle_schedule_state()
        response = ModelStatusResponse(
            families=families,
            symbol=symbol,
            last_evaluation_at=sched_state.get("last_evaluation_at"),
            next_scheduled_evaluation=sched_state.get("next_scheduled_evaluation"),
            auto_training_enabled=bool(sched_state.get("auto_training_enabled", True)),
        )

        return response

    except MlDomainError as exc:

        print(
            "❌ MODEL STATUS DOMAIN ERROR:",
            str(exc),
        )

        _raise_domain_exception_as_http(exc)
        raise

    except Exception as exc:

        print(
            "💥 MODEL STATUS ERROR:",
            str(exc),
        )

        traceback.print_exc()

        raise


# ============================================================================
# TRAIN MODEL
# ============================================================================


@router.post(
    "/models/train",
    response_model=TrainModelResponse,
)
async def train_model(
    body: TrainModelRequest,
    use_case: Annotated[
        TrainModelUseCase,
        Depends(get_train_model_use_case),
    ],
) -> TrainModelResponse:

    try:
        print(
            "=============================================================="
        )
        print(
            "🧠 TRAIN MODEL REQUEST"
        )
        print(
            "📌 FAMILY:",
            body.family,
        )
        print(
            "📌 SYMBOL:",
            body.symbol,
        )
        print(
            "📌 LOOKBACK:",
            body.lookback_days,
        )

        clean_symbol = (
            body.symbol
            .upper()
            .strip()
        )

        if not clean_symbol:
            raise ValueError(
                "symbol must not be empty"
            )

        result: TrainModelResult = (
            await use_case.execute(
                TrainModelCommand(
                    family=body.family,
                    symbol=clean_symbol,
                    lookback_days=body.lookback_days,
                )
            )
        )

        response = _train_result_to_response(
            result=result,
            message="Model trained successfully",
        )

        print(
            "🧠 TRAIN MODEL RESPONSE:",
            response,
        )

        print(
            "=============================================================="
        )

        return response

    except ValueError as exc:
        print(
            "❌ TRAIN MODEL VALIDATION ERROR:",
            str(exc),
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    except (
        MlDomainError,
        MarketDataUnavailableError,
    ) as exc:

        print(
            "❌ TRAIN MODEL DOMAIN ERROR:",
            str(exc),
        )

        _raise_domain_exception_as_http(exc)
        raise

    except Exception as exc:

        print(
            "💥 TRAIN MODEL ERROR:",
            str(exc),
        )

        traceback.print_exc()

        raise


# ============================================================================
# RETRAIN MODEL
# ============================================================================


@router.post(
    "/models/retrain",
    response_model=TrainModelResponse,
)
async def retrain_model(
    body: TrainModelRequest,
    use_case: Annotated[
        RetrainModelUseCase,
        Depends(get_retrain_model_use_case),
    ],
) -> TrainModelResponse:

    try:
        print(
            "=============================================================="
        )
        print(
            "🔄 RETRAIN MODEL REQUEST"
        )
        print(
            "📌 FAMILY:",
            body.family,
        )
        print(
            "📌 SYMBOL:",
            body.symbol,
        )
        print(
            "📌 LOOKBACK:",
            body.lookback_days,
        )

        clean_symbol = (
            body.symbol
            .upper()
            .strip()
        )

        if not clean_symbol:
            raise ValueError(
                "symbol must not be empty"
            )

        result: TrainModelResult = (
            await use_case.execute(
                TrainModelCommand(
                    family=body.family,
                    symbol=clean_symbol,
                    lookback_days=body.lookback_days,
                )
            )
        )

        response = _train_result_to_response(
            result=result,
            message="Model retrained successfully",
        )

        print(
            "🔄 RETRAIN MODEL RESPONSE:",
            response,
        )

        print(
            "=============================================================="
        )

        return response

    except ValueError as exc:
        print(
            "❌ RETRAIN MODEL VALIDATION ERROR:",
            str(exc),
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )

    except (
        MlDomainError,
        MarketDataUnavailableError,
    ) as exc:

        print(
            "❌ RETRAIN MODEL DOMAIN ERROR:",
            str(exc),
        )

        _raise_domain_exception_as_http(exc)
        raise

    except Exception as exc:

        print(
            "💥 RETRAIN MODEL ERROR:",
            str(exc),
        )

        traceback.print_exc()

        raise


# ============================================================================
# DELETE MODEL
# ============================================================================


@router.delete(
    "/models/{model_version_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_model=None,
    response_class=Response,
)
async def delete_model(
    model_version_id: str,
    use_case: Annotated[
        DeleteModelUseCase,
        Depends(get_delete_model_use_case),
    ],
) -> None:
    try:
        await use_case.execute(
            DeleteModelCommand(
                model_version_id=model_version_id
            )
        )
    except ModelVersionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except MlDomainError as exc:
        _raise_domain_exception_as_http(exc)
        raise


# ============================================================================
# CHAMPION-CHALLENGER REGISTRY (PROMOTE & ROLLBACK)
# ============================================================================


@router.post(
    "/models/{version_id}/promote",
    response_model=ModelVersionResponse,
)
async def promote_model_version(
    version_id: str,
    registry: Annotated[
        ModelRegistryRepository,
        Depends(get_model_registry_repository),
    ],
) -> ModelVersionResponse:
    """Promote a candidate or archived model version to active champion."""
    try:
        promoted = await registry.promote(version_id)
        return _model_version_to_response(promoted)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Promotion failed: {exc}",
        )


@router.post(
    "/models/rollback",
    response_model=ModelVersionResponse,
)
async def rollback_model_version(
    body: RollbackModelRequest,
    registry: Annotated[
        ModelRegistryRepository,
        Depends(get_model_registry_repository),
    ],
) -> ModelVersionResponse:
    """Rollback active model for symbol and family to previous version."""
    try:
        rolled_back = await registry.rollback(
            symbol=body.symbol,
            family=body.family,
            target_version_id=body.target_version_id,
        )
        return _model_version_to_response(rolled_back)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Rollback failed: {exc}",
        )


# ============================================================================
# MLOps BACKGROUND TRAINING JOB QUEUE
# ============================================================================


@router.post(
    "/jobs",
    response_model=TrainingJobResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def enqueue_training_job(
    body: EnqueueTrainingJobRequest,
) -> TrainingJobResponse:
    """Enqueue a background model training job."""
    queue = TrainingJobQueue.get_instance()
    job = await queue.enqueue_job(
        symbol=body.symbol,
        family=body.family,
        triggered_by="admin_center",
        lookback_days=body.lookback_days,
    )
    return TrainingJobResponse(**job)


@router.get(
    "/jobs",
    response_model=TrainingJobListResponse,
)
async def list_training_jobs(
    symbol: Annotated[
        str | None,
        Query(description="Filter jobs by stock symbol"),
    ] = None,
    limit: Annotated[
        int,
        Query(ge=1, le=200, description="Max jobs to return"),
    ] = 50,
) -> TrainingJobListResponse:
    """List recent training jobs ordered by creation timestamp."""
    queue = TrainingJobQueue.get_instance()
    jobs = await queue.list_jobs(symbol=symbol, limit=limit)
    return TrainingJobListResponse(jobs=[TrainingJobResponse(**j) for j in jobs])


@router.get(
    "/jobs/{job_id}",
    response_model=TrainingJobResponse,
)
async def get_training_job(
    job_id: str,
) -> TrainingJobResponse:
    """Fetch real-time training job status, progress, and metrics."""
    queue = TrainingJobQueue.get_instance()
    job = await queue.get_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    return TrainingJobResponse(**job)


@router.post(
    "/jobs/{job_id}/cancel",
    response_model=TrainingJobResponse,
)
async def cancel_training_job(
    job_id: str,
) -> TrainingJobResponse:
    """Cancel an active or queued background training job."""
    queue = TrainingJobQueue.get_instance()
    try:
        updated = await queue.cancel_job(job_id)
        return TrainingJobResponse(**updated)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        )


@router.get(
    "/worker/status",
    response_model=WorkerHeartbeatResponse,
)
async def get_worker_status() -> WorkerHeartbeatResponse:
    """Return worker heartbeat status and liveness badge."""
    queue = TrainingJobQueue.get_instance()
    hb = await queue.get_heartbeat()
    return WorkerHeartbeatResponse(**hb)


# ============================================================================
# LEGACY ALIAS ROUTES
# ============================================================================


@router.post(
    "/train",
    response_model=TrainModelResponse,
    include_in_schema=False,
)
async def train_model_alias(
    body: TrainModelRequest,
    use_case: Annotated[
        TrainModelUseCase,
        Depends(get_train_model_use_case),
    ],
) -> TrainModelResponse:
    return await train_model(body=body, use_case=use_case)


@router.post(
    "/retrain",
    response_model=TrainModelResponse,
    include_in_schema=False,
)
async def retrain_model_alias(
    body: TrainModelRequest,
    use_case: Annotated[
        RetrainModelUseCase,
        Depends(get_retrain_model_use_case),
    ],
) -> TrainModelResponse:
    return await retrain_model(body=body, use_case=use_case)


@router.get(
    "/history/{symbol}",
    response_model=PredictionHistoryResponse,
    include_in_schema=False,
)
async def get_prediction_history_alias(
    symbol: str,
    use_case: Annotated[
        PredictionHistoryUseCase,
        Depends(get_prediction_history_use_case),
    ],
) -> PredictionHistoryResponse:
    return await get_prediction_history(symbol=symbol, use_case=use_case)