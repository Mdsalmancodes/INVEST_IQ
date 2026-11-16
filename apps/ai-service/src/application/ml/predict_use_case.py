"""
PredictUseCase.

Application orchestration for one live INVEST IQ prediction.

Responsibilities
----------------
1. Validate prediction input.
2. Fetch real OHLCV market data.
3. Fetch real company news when news is not explicitly supplied.
4. Build the OHLCV DataFrame.
5. Load the active trained models for the requested symbol.
6. Preserve the exact ModelVersion IDs used by those models.
7. Configure the inference-only DecisionEngine.
8. Execute the DecisionEngine.
9. Create a PredictionRun domain entity.
10. Persist the PredictionRun.
11. Return the DecisionEngineResult.

Architecture
------------

    API
      ↓
    PredictUseCase
      ├── MarketDataRepository
      │       ↓
      │   real OHLCV
      │
      ├── YahooFinanceNewsRepository
      │       ↓
      │   real company news
      │
      ├── ModelLoader
      │       ↓
      │   LoadedModels
      │       ├── model instances
      │       └── real ModelVersion IDs
      │
      └── DecisionEngine
              ↓
        Recommendation + Forecasts
              ↓
        PredictionRun
              ↓
        PredictionRunRepository


Important
---------

Training is NOT performed here.

Model loading is NOT performed inside DecisionEngine.

DecisionEngine performs inference only.

The ModelLoader is responsible for:

    Model Registry
          ↓
    active ModelVersion
          ↓
    trained artifact
          ↓
    loaded model instance

PredictUseCase is responsible for connecting:

    loaded model instance
              +
    real ModelVersion ID
              ↓
        DecisionEngine

Real news flow:

    Yahoo Finance
          ↓
    YahooFinanceNewsRepository
          ↓
    real news text
          ↓
    FinBERT
          ↓
    sentiment signal
          ↓
    DecisionEngine ensemble
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import pandas as pd

from src.application.ml.decision_engine import DecisionEngine
from src.domain.ml.entities import PredictionRun
from src.domain.ml.value_objects import ModelVersionId
from src.infrastructure.http.news_repository import (
    YahooFinanceNewsRepository,
)
from src.infrastructure.ml.model_registry.model_loader import (
    LoadedModels,
)


class PredictUseCase:
    """
    Application service responsible for executing one live prediction.

    This class deliberately contains orchestration logic only.

    It does NOT:

        - train models
        - implement model algorithms
        - calculate technical indicators
        - perform ensemble mathematics
        - perform sentiment inference directly
        - create fake model versions
        - generate fake news

    It delegates:

        Market data
            → MarketDataRepository

        News data
            → YahooFinanceNewsRepository

        Model loading
            → ModelLoader

        Model inference
            → DecisionEngine

        Prediction persistence
            → PredictionRunRepository
    """

    def __init__(
        self,
        market_data_repository: Any,
        prediction_run_repository: Any,
        decision_engine: DecisionEngine,
        model_loader: Any,
        news_repository: YahooFinanceNewsRepository | None = None,
    ) -> None:
        """
        Initialize PredictUseCase.
        """

        self._market_data_repository = (
            market_data_repository
        )

        self._prediction_run_repository = (
            prediction_run_repository
        )

        self._decision_engine = (
            decision_engine
        )

        self._model_loader = (
            model_loader
        )

        # ====================================================================
        # REAL NEWS PROVIDER
        # ====================================================================
        #
        # No mock or synthetic news is created.
        #
        # The default provider uses Yahoo Finance through yfinance.
        # ====================================================================

        self._news_repository = (
            news_repository
            if news_repository is not None
            else YahooFinanceNewsRepository()
        )

    # ========================================================================
    # EXECUTE
    # ========================================================================

    async def execute(
        self,
        symbol: str,
        news_texts: list[str] | None = None,
        lookback_days: int = 400,
        is_test: bool = False,
    ):
        """
        Execute one complete live prediction.

        Parameters
        ----------
        symbol:
            Stock ticker.

        news_texts:
            Optional real financial news text.

            If usable news is supplied, it is used directly.

            If no usable news is supplied, real recent Yahoo Finance
            company news is fetched automatically.

        lookback_days:
            Number of calendar days of historical market data requested.

        Returns
        -------
        DecisionEngineResult
            Complete prediction result generated by DecisionEngine.
        """

        # ====================================================================
        # 1. INPUT NORMALIZATION
        # ====================================================================

        if not isinstance(
            symbol,
            str,
        ):
            raise TypeError(
                "symbol must be a string."
            )

        symbol = (
            symbol
            .strip()
            .upper()
        )

        if not symbol:
            raise ValueError(
                "symbol must not be empty."
            )

        # ====================================================================
        # LOOKBACK VALIDATION
        # ====================================================================

        if not isinstance(
            lookback_days,
            int,
        ):
            raise TypeError(
                "lookback_days must be an integer."
            )

        if lookback_days <= 0:
            raise ValueError(
                "lookback_days must be greater than zero."
            )

        # ====================================================================
        # 1A. NEWS VALIDATION + REAL NEWS FETCH
        # ====================================================================

        if news_texts is not None:

            if not isinstance(
                news_texts,
                list,
            ):
                raise TypeError(
                    "news_texts must be a list of strings."
                )

            clean_news_texts = [
                text.strip()
                for text in news_texts
                if isinstance(text, str)
                and text.strip()
            ]

        else:

            clean_news_texts = []

        # ====================================================================
        # FETCH REAL NEWS WHEN NO NEWS WAS SUPPLIED
        # ====================================================================

        if not clean_news_texts:

            try:

                fetched_news = (
                    self._news_repository.get_news_texts(
                        symbol
                    )
                )

                if not isinstance(
                    fetched_news,
                    list,
                ):
                    raise RuntimeError(
                        "YahooFinanceNewsRepository "
                        "must return a list of strings."
                    )

                clean_news_texts = [
                    text.strip()
                    for text in fetched_news
                    if isinstance(text, str)
                    and text.strip()
                ]

                print(
                    "📰 REAL NEWS FETCH:",
                    f"{len(clean_news_texts)} articles "
                    f"for {symbol}",
                )

            except Exception as exc:

                # Never fabricate news.
                # DecisionEngine will exclude FinBERT if no real news exists.

                clean_news_texts = []

                print(
                    "⚠️ REAL NEWS FETCH FAILED:",
                    f"{type(exc).__name__}: {exc}",
                )

        else:

            print(
                "📰 USING PROVIDED NEWS:",
                f"{len(clean_news_texts)} articles "
                f"for {symbol}",
            )

        # ====================================================================
        # 2. DATE RANGE
        # ====================================================================

        end_date = date.today()

        start_date = (
            end_date
            - timedelta(
                days=lookback_days
            )
        )

        # ====================================================================
        # 3. FETCH REAL MARKET DATA
        # ====================================================================

        market_data = (
            await self._market_data_repository.get_ohlcv_bars(
                symbol,
                start_date,
                end_date,
            )
        )

        if not market_data:

            raise ValueError(
                f"No OHLCV market data available "
                f"for {symbol} between "
                f"{start_date} and {end_date}."
            )

        # ====================================================================
        # 4. BUILD OHLCV DATAFRAME
        # ====================================================================

        rows: list[dict[str, Any]] = []

        timestamps: list[Any] = []

        for bar in market_data:

            rows.append(
                {
                    "open": float(
                        bar.open
                    ),
                    "high": float(
                        bar.high
                    ),
                    "low": float(
                        bar.low
                    ),
                    "close": float(
                        bar.close
                    ),
                    "volume": float(
                        bar.volume
                    ),
                }
            )

            timestamps.append(
                bar.bar_time
            )

        ohlcv = pd.DataFrame(
            rows,
            columns=[
                "open",
                "high",
                "low",
                "close",
                "volume",
            ],
        )

        # ====================================================================
        # DATETIME INDEX
        # ====================================================================

        ohlcv.index = pd.to_datetime(
            timestamps
        )

        # ====================================================================
        # SORT CHRONOLOGICALLY
        # ====================================================================

        ohlcv = (
            ohlcv
            .sort_index()
        )

        # ====================================================================
        # REMOVE DUPLICATE TIMESTAMPS
        # ====================================================================

        ohlcv = ohlcv[
            ~ohlcv.index.duplicated(
                keep="last"
            )
        ]

        # ====================================================================
        # 5. DATA VALIDATION
        # ====================================================================

        if ohlcv.empty:

            raise ValueError(
                f"OHLCV dataframe for {symbol} "
                "is empty after normalization."
            )

        required_columns = {
            "open",
            "high",
            "low",
            "close",
            "volume",
        }

        # ====================================================================
        # REQUIRED COLUMNS
        # ====================================================================

        if not required_columns.issubset(
            ohlcv.columns
        ):

            missing = (
                required_columns
                - set(ohlcv.columns)
            )

            raise ValueError(
                "OHLCV dataframe is missing "
                f"required columns: {sorted(missing)}"
            )

        # ====================================================================
        # NUMERIC CONVERSION
        # ====================================================================

        for column in required_columns:

            ohlcv[column] = pd.to_numeric(
                ohlcv[column],
                errors="coerce",
            )

        # ====================================================================
        # NaN VALIDATION
        # ====================================================================

        if (
            ohlcv[
                list(required_columns)
            ]
            .isna()
            .any()
            .any()
        ):

            raise ValueError(
                f"OHLCV data for {symbol} "
                "contains missing or non-numeric values."
            )

        # ====================================================================
        # PRICE POSITIVITY
        # ====================================================================

        if (
            ohlcv[
                [
                    "open",
                    "high",
                    "low",
                    "close",
                ]
            ]
            <= 0
        ).any().any():

            raise ValueError(
                f"OHLCV price values for "
                f"{symbol} must be positive."
            )

        # ====================================================================
        # VOLUME VALIDATION
        # ====================================================================

        if (
            ohlcv["volume"]
            < 0
        ).any():

            raise ValueError(
                f"OHLCV volume for {symbol} "
                "cannot be negative."
            )

        # ====================================================================
        # HIGH VALIDATION
        # ====================================================================

        invalid_high = (
            ohlcv["high"]
            < ohlcv[
                [
                    "open",
                    "close",
                ]
            ].max(axis=1)
        )

        # ====================================================================
        # LOW VALIDATION
        # ====================================================================

        invalid_low = (
            ohlcv["low"]
            > ohlcv[
                [
                    "open",
                    "close",
                ]
            ].min(axis=1)
        )

        if (
            invalid_high.any()
            or invalid_low.any()
        ):

            raise ValueError(
                f"Invalid OHLC relationships "
                f"detected for {symbol}."
            )

        # ====================================================================
        # 6. LOAD ACTIVE TRAINED MODELS WITH FRESHNESS PROTECTION
        # ====================================================================

        latest_market_bar = ohlcv.index[-1]

        try:
            loaded_models = await self._model_loader.load_all_models(
                symbol=symbol,
                latest_market_date=latest_market_bar,
            )
        except TypeError:
            loaded_models = await self._model_loader.load_all_models(
                symbol=symbol,
            )

        # ====================================================================
        # LOADER RESULT VALIDATION
        # ====================================================================

        if loaded_models is None:

            raise RuntimeError(
                f"ModelLoader returned None "
                f"for {symbol}."
            )

        if isinstance(loaded_models, LoadedModels):
            models = loaded_models.models
            model_version_ids = loaded_models.model_version_ids
        elif isinstance(loaded_models, dict):
            models = loaded_models
            model_version_ids = {}
        else:
            raise RuntimeError(
                "ModelLoader.load_all_models() "
                "must return a LoadedModels instance."
            )

        if not isinstance(
            models,
            dict,
        ):

            raise RuntimeError(
                "LoadedModels.models must be a dictionary."
            )

        if not isinstance(
            model_version_ids,
            dict,
        ):

            raise RuntimeError(
                "LoadedModels.model_version_ids "
                "must be a dictionary."
            )

        # ====================================================================
        # 8. LOG MODEL LINEAGE & FRESHNESS GATE
        # ====================================================================

        staleness_days_map = (
            getattr(loaded_models, "staleness_days", {}) or {}
        )
        training_ends_map = (
            getattr(loaded_models, "training_data_range_ends", {}) or {}
        )

        print(
            "=============================================================================="
        )

        print(
            "🧬 MODEL LINEAGE & FRESHNESS GATE"
        )

        print(
            f"📌 SYMBOL: {symbol} | LATEST MARKET BAR: {latest_market_bar}"
        )

        print(
            "📌 MODEL STATUS & FRESHNESS:"
        )

        all_families = (
            "lstm",
            "arima",
            "prophet",
            "random_forest",
            "xgboost",
            "finbert",
        )

        for family in all_families:
            model = models.get(family)
            version_id = model_version_ids.get(family)
            s_days = staleness_days_map.get(family)
            t_end = training_ends_map.get(family)

            if model is not None:
                status_label = "ACTIVE (FRESH)"
            else:
                status_label = "EXCLUDED (STALE/UNAVAILABLE)"

            vid_str = str(version_id.value) if version_id else "NONE"
            s_str = f"{s_days}d" if s_days is not None else "N/A"
            t_str = str(t_end) if t_end else "N/A"

            print(
                f"   ├── {family:14s}: {status_label:<28s} | "
                f"training_end: {t_str:<26s} | staleness: {s_str:<6s} | version: {vid_str}"
            )

        print(
            "=============================================================================="
        )

        # ====================================================================
        # 9. CONFIGURE DECISION ENGINE
        # ====================================================================

        self._configure_decision_engine(
            models=models,
            model_version_ids=model_version_ids,
        )

        # ====================================================================
        # 10. EXECUTE DECISION ENGINE
        # ====================================================================

        result = (
            self._decision_engine.decide(
                symbol=symbol,
                ohlcv=ohlcv,
                news_texts=clean_news_texts,
            )
        )

        if result is None:

            raise RuntimeError(
                "DecisionEngine returned None."
            )

        # ====================================================================
        # RECOMMENDATION VALIDATION
        # ====================================================================

        recommendation = (
            result.recommendation
        )

        if recommendation is None:

            raise RuntimeError(
                "DecisionEngine returned "
                "recommendation=None."
            )

        # ====================================================================
        # 11. VERIFY FORECAST ENTITIES
        # ====================================================================

        member_forecasts = (
            result.member_forecasts
        )

        if not member_forecasts:

            raise RuntimeError(
                "DecisionEngine produced no "
                "member Forecast entities. "
                "PredictionRun cannot be persisted."
            )

        # ====================================================================
        # 12. VERIFY FORECAST MODEL LINEAGE
        # ====================================================================

        for forecast in member_forecasts:

            family = (
                forecast.model_family
            )

            expected_version_id = (
                model_version_ids.get(
                    family
                )
            )

            if expected_version_id is not None:

                actual_version_id = (
                    forecast.model_version_id
                )

                if (
                    actual_version_id
                    != expected_version_id
                ):

                    raise RuntimeError(
                        "Model lineage mismatch for "
                        f"{family} on {symbol}. "
                        f"Expected ModelVersion "
                        f"{expected_version_id.value}, "
                        f"but Forecast contains "
                        f"{actual_version_id.value}."
                    )

        # ====================================================================
        # 13. CREATE PREDICTION RUN
        # ====================================================================

        prediction_run = (
            PredictionRun.create(
                symbol=symbol,

                member_forecasts=(
                    member_forecasts
                ),

                ensemble_price=float(
                    result.price_forecast_1d
                ),

                ensemble_confidence=(
                    recommendation.confidence
                ),

                data_quality=(
                    recommendation.data_quality
                ),

                explainability=(
                    recommendation.explainability
                ),

                is_test=is_test,
            )
        )

        # ====================================================================
        # 14. PERSIST PREDICTION RUN
        # ====================================================================

        await (
            self._prediction_run_repository.save(
                prediction_run
            )
        )

        # ====================================================================
        # 15. RETURN
        # ====================================================================

        return result

    # ========================================================================
    # DECISION ENGINE CONFIGURATION
    # ========================================================================

    def _configure_decision_engine(
        self,
        models: dict[str, Any],
        model_version_ids: dict[
            str,
            ModelVersionId,
        ],
    ) -> None:
        """
        Configure DecisionEngine with:

            1. already-loaded trained model instances
            2. real ModelVersion IDs from the registry
        """

        # ====================================================================
        # MODEL INSTANCE MAPPING
        # ====================================================================

        model_mapping = {
            "lstm": models.get(
                "lstm"
            ),

            "arima": models.get(
                "arima"
            ),

            "prophet": models.get(
                "prophet"
            ),

            "random_forest": models.get(
                "random_forest"
            ),

            "xgboost": models.get(
                "xgboost"
            ),

            "finbert": models.get(
                "finbert"
            ),
        }

        # ====================================================================
        # LSTM
        # ====================================================================

        if hasattr(
            self._decision_engine,
            "_lstm",
        ):

            self._decision_engine._lstm = (
                model_mapping["lstm"]
            )

        # ====================================================================
        # ARIMA
        # ====================================================================

        if hasattr(
            self._decision_engine,
            "_arima",
        ):

            self._decision_engine._arima = (
                model_mapping["arima"]
            )

        # ====================================================================
        # PROPHET
        # ====================================================================

        if hasattr(
            self._decision_engine,
            "_prophet",
        ):

            self._decision_engine._prophet = (
                model_mapping["prophet"]
            )

        # ====================================================================
        # RANDOM FOREST
        # ====================================================================

        if hasattr(
            self._decision_engine,
            "_random_forest",
        ):

            self._decision_engine._random_forest = (
                model_mapping["random_forest"]
            )

        # ====================================================================
        # XGBOOST
        # ====================================================================

        if hasattr(
            self._decision_engine,
            "_xgboost",
        ):

            self._decision_engine._xgboost = (
                model_mapping["xgboost"]
            )

        # ====================================================================
        # FINBERT
        # ====================================================================

        if hasattr(
            self._decision_engine,
            "_finbert",
        ):

            self._decision_engine._finbert = (
                model_mapping["finbert"]
            )

        # ====================================================================
        # REAL MODEL VERSION ID INJECTION
        # ====================================================================

        if hasattr(
            self._decision_engine,
            "_model_version_ids",
        ):

            self._decision_engine._model_version_ids = (
                dict(
                    model_version_ids
                )
            )

        else:

            raise RuntimeError(
                "DecisionEngine does not expose "
                "_model_version_ids. "
                "Real model lineage cannot be configured."
            )

        # ====================================================================
        # FINAL CONFIGURATION LOG
        # ====================================================================

        print(
            "🧩 DECISION ENGINE CONFIGURED"
        )

        print(
            "📌 MODEL INSTANCES:"
        )

        for (
            family,
            model,
        ) in model_mapping.items():

            print(
                f"   ├── {family}: "
                f"{'LOADED' if model is not None else 'UNAVAILABLE'}"
            )

        print(
            "📌 REAL MODEL VERSION IDS:"
        )

        if model_version_ids:

            for (
                family,
                version_id,
            ) in model_version_ids.items():

                if version_id is None:

                    print(
                        f"   ├── {family}: NONE"
                    )

                    continue

                print(
                    f"   ├── {family}: "
                    f"{version_id.value}"
                )

        else:

            print(
                "   └── NONE"
            )