"""
Hybrid Decision Engine.

Combines the six required model families:

    LSTM
    ARIMA
    Prophet
    Random Forest
    XGBoost
    FinBERT

Responsibilities:

    - Execute inference only.
    - Combine model signals.
    - Produce BUY / HOLD / SELL recommendation.
    - Produce 1d / 7d / 30d price forecasts.
    - Produce Forecast domain entities for price-forecasting models.
    - Produce model-level signals.
    - Produce explainability.
    - Explicitly report excluded/unavailable models.

IMPORTANT:

Training is NOT performed inside this class.

Models must be trained offline by TrainModelUseCase and loaded
through ModelLoader before being injected into this engine.

FinBERT is pretrained and performs inference directly.
"""

from __future__ import annotations

import math
import uuid
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.domain.ml.entities import (
    Forecast,
    HorizonPoint,
    Recommendation,
)
from src.domain.ml.exceptions import InsufficientDataError
from src.domain.ml.value_objects import (
    Confidence,
    DataQuality,
    ExplainabilityPayload,
    FeatureContribution,
    ModelFamily,
    ModelVersionId,
    Verdict,
)

from src.infrastructure.ml.explainability.shap_explainer import (
    ShapExplainerService,
)
from src.infrastructure.ml.features.engineer import FeatureEngineer

from src.infrastructure.ml.models.arima_model import (
    MINIMUM_HISTORY_DAYS as ARIMA_MIN_DAYS,
    ArimaModel,
)
from src.infrastructure.ml.models.finbert_model import FinBertModel
from src.infrastructure.ml.models.lstm_model import (
    MINIMUM_HISTORY_DAYS as LSTM_MIN_DAYS,
    LstmModel,
)
from src.infrastructure.ml.models.prophet_model import (
    MINIMUM_HISTORY_DAYS as PROPHET_MIN_DAYS,
    ProphetModel,
)
from src.infrastructure.ml.models.random_forest_model import (
    MINIMUM_HISTORY_DAYS as RF_MIN_DAYS,
    RandomForestModel,
)
from src.infrastructure.ml.models.xgboost_model import (
    MINIMUM_HISTORY_DAYS as XGB_MIN_DAYS,
    XgboostModel,
)


# ============================================================================
# GLOBAL ENGINE REQUIREMENTS
# ============================================================================

# ARIMA / tree-based models require at least this much history.
# The DecisionEngine itself must reject obviously insufficient datasets
# instead of silently producing a fake HOLD prediction.
MINIMUM_DECISION_HISTORY_DAYS = min(
    ARIMA_MIN_DAYS,
    RF_MIN_DAYS,
    XGB_MIN_DAYS,
)


# ============================================================================
# SHORT-TERM PRICE FORECAST ENSEMBLE WEIGHTS (Phase 7B)
# ============================================================================
# Renormalized from empirical existing domain weights (ARIMA = 0.14, LSTM = 0.20):
#   w_arima = 0.14 / (0.14 + 0.20) = 0.41176470588... -> 0.4117647
#   w_lstm  = 0.20 / (0.14 + 0.20) = 0.58823529411... -> 0.5882353
#
# IMPORTANT:
# These are normalized existing weights, NOT newly optimized weights.
# As required by Phase 7B, do NOT optimize weights using the 180-day test results.
PRICE_ENSEMBLE_WEIGHT_LSTM: float = 0.5882353
PRICE_ENSEMBLE_WEIGHT_ARIMA: float = 0.4117647

# ============================================================================
# ============================================================================
# TARGET PRODUCTION NUMERICAL CONSENSUS WEIGHTS (Phase 12)
# ============================================================================
# The production numerical consensus contains exactly:
#   LSTM          = 0.20
#   ARIMA         = 0.15
#   Random Forest = 0.30
#   XGBoost       = 0.35
# Sum: 0.20 + 0.15 + 0.30 + 0.35 == 1.00
#
# Prophet: isolated from price forecasts and probability consensus.
# FinBERT: auxiliary sentiment metadata only, excluded from numerical probability consensus.
_CONSENSUS_WEIGHTS: dict[ModelFamily, float] = {
    "lstm": 0.20,
    "arima": 0.15,
    "random_forest": 0.30,
    "xgboost": 0.35,
}

_BASE_WEIGHTS = _CONSENSUS_WEIGHTS

_BUY_THRESHOLD_DELTA = 0.10
_SELL_THRESHOLD_DELTA = -0.10

# Deprecated old thresholds - replaced by +-0.10 probability delta rule
_BUY_THRESHOLD = _BUY_THRESHOLD_DELTA
_SELL_THRESHOLD = _SELL_THRESHOLD_DELTA


# ============================================================================
# MEMBER SIGNAL
# ============================================================================


@dataclass(frozen=True, slots=True)
class MemberSignal:
    """
    Normalized contribution from one model family.

    signal:
        [-1, +1]

        -1 = strongly bearish
         0 = neutral
        +1 = strongly bullish

    confidence:
        [0, 1]

    weight:
        Normalized ensemble weight for this prediction run.

    raw_probability:
        Raw model probability before calibration (for classifiers) or
        transformed time-series probability (for LSTM/ARIMA).

    calibrated_probability:
        Production calibrated probability P_model in [0, 1].
    """

    model_family: ModelFamily
    signal: float
    confidence: float
    weight: float
    raw_probability: float | None = None
    calibrated_probability: float | None = None


# ============================================================================
# ENGINE RESULT
# ============================================================================


@dataclass(frozen=True, slots=True)
class DecisionEngineResult:
    """
    Complete output of the DecisionEngine.

    member_forecasts:

        Actual Forecast domain entities produced by:

            LSTM
            ARIMA

    RF/XGBoost/FinBERT contribute through MemberSignal.
    """

    recommendation: Recommendation

    member_signals: tuple[MemberSignal, ...]

    member_forecasts: tuple[Forecast, ...]

    excluded_models: tuple[ModelFamily, ...]

    price_forecast_1d: float

    price_forecast_7d: float

    price_forecast_30d: float

    consensus_probability: float = 0.50

    delta: float = 0.0

    calibrated_probabilities: dict[str, float] = field(default_factory=dict)

    raw_probabilities: dict[str, float] = field(default_factory=dict)

    advisory_warnings: tuple[str, ...] = ()

    divergence_flag: bool = False

    exclusion_reasons: dict[str, str] = field(default_factory=dict)

    shap_metadata: dict[str, Any] = field(default_factory=dict)

    risk_metrics: dict[str, Any] = field(default_factory=dict)


# ============================================================================
# DECISION ENGINE
# ============================================================================


class DecisionEngine:
    """
    Six-model hybrid inference engine.

    IMPORTANT:

    Model instances supplied to this class must already be ready for
    inference.

    Training is intentionally outside this class.

    No model is fabricated when a model is unavailable.
    """

    def __init__(
        self,
        lstm: LstmModel | None = None,
        arima: ArimaModel | None = None,
        prophet: ProphetModel | None = None,
        random_forest: RandomForestModel | None = None,
        xgboost: XgboostModel | None = None,
        finbert: FinBertModel | None = None,
        model_version_ids: dict[
            ModelFamily,
            ModelVersionId,
        ]
        | None = None,
    ) -> None:

        self._lstm = lstm
        self._arima = arima
        self._prophet = prophet
        self._random_forest = random_forest
        self._xgboost = xgboost
        self._finbert = finbert

        self._model_version_ids = (
            model_version_ids or {}
        )

    # ========================================================================
    # MODEL VERSION
    # ========================================================================

    def _model_version_id(
        self,
        model_family: ModelFamily,
    ) -> ModelVersionId:

        configured = self._model_version_ids.get(
            model_family
        )

        if configured is not None:
            return configured

        namespace = uuid.uuid5(
            uuid.NAMESPACE_URL,
            "https://invest-iq.local/runtime-model-versions",
        )

        deterministic_id = uuid.uuid5(
            namespace,
            f"invest-iq:{model_family}:runtime-v1",
        )

        return ModelVersionId(deterministic_id)

    # ========================================================================
    # MAIN DECISION
    # ========================================================================

    def decide(
        self,
        symbol: str,
        ohlcv: pd.DataFrame,
        news_texts: list[str] | None = None,
    ) -> DecisionEngineResult:

        # --------------------------------------------------------------------
        # SYMBOL
        # --------------------------------------------------------------------

        if not isinstance(symbol, str):
            raise TypeError(
                "symbol must be a string."
            )

        symbol = symbol.strip().upper()

        if not symbol:
            raise ValueError(
                "symbol cannot be empty."
            )

        # --------------------------------------------------------------------
        # BASIC INPUT VALIDATION
        # --------------------------------------------------------------------

        if not isinstance(
            ohlcv,
            pd.DataFrame,
        ):
            raise TypeError(
                "ohlcv must be a pandas DataFrame."
            )

        if ohlcv.empty:
            raise ValueError(
                "OHLCV dataframe cannot be empty."
            )

        required_columns = {
            "open",
            "high",
            "low",
            "close",
            "volume",
        }

        missing_columns = (
            required_columns
            - set(ohlcv.columns)
        )

        if missing_columns:
            raise ValueError(
                "OHLCV dataframe missing required columns: "
                f"{sorted(missing_columns)}"
            )

        ohlcv = ohlcv.copy()

        # --------------------------------------------------------------------
        # DATETIME INDEX
        # --------------------------------------------------------------------

        if not isinstance(
            ohlcv.index,
            pd.DatetimeIndex,
        ):
            try:
                ohlcv.index = pd.to_datetime(
                    ohlcv.index,
                    errors="raise",
                )
            except Exception as exc:
                raise ValueError(
                    "OHLCV index must contain valid datetime values."
                ) from exc

        if ohlcv.index.tz is not None:
            ohlcv.index = (
                ohlcv.index
                .tz_convert(None)
            )

        ohlcv = ohlcv.sort_index()

        if ohlcv.index.has_duplicates:
            raise ValueError(
                "OHLCV dataframe contains duplicate timestamps."
            )

        # --------------------------------------------------------------------
        # GLOBAL MINIMUM HISTORY
        # --------------------------------------------------------------------

        n_rows = len(ohlcv)

        if n_rows < MINIMUM_DECISION_HISTORY_DAYS:
            raise InsufficientDataError(
                "DecisionEngine requires at least "
                f"{MINIMUM_DECISION_HISTORY_DAYS} rows of OHLCV data; "
                f"received {n_rows}."
            )

        print("=" * 78)
        print("🚀 DECISION ENGINE START")
        print(f"📌 SYMBOL: {symbol}")
        print(f"📌 OHLCV ROWS: {n_rows}")
        print(
            f"📌 NEWS ITEMS: "
            f"{len(news_texts or [])}"
        )
        print("=" * 78)

        # --------------------------------------------------------------------
        # NUMERIC CLOSE
        # --------------------------------------------------------------------

        close = pd.to_numeric(
            ohlcv["close"],
            errors="coerce",
        )

        if close.isna().any():
            raise ValueError(
                f"Close price data for {symbol} "
                "contains missing or non-numeric values."
            )

        close_values = close.to_numpy(
            dtype=float
        )

        if not np.isfinite(
            close_values
        ).all():
            raise ValueError(
                f"Close price data for {symbol} "
                "contains NaN or infinite values."
            )

        if (close_values <= 0).any():
            raise ValueError(
                f"Close prices for {symbol} "
                "must be strictly positive."
            )

        current_price = float(
            close_values[-1]
        )

        if not math.isfinite(
            current_price
        ):
            raise ValueError(
                f"Current price for {symbol} is not finite."
            )

        print(
            f"💰 CURRENT PRICE: "
            f"{current_price:.4f}"
        )

        # --------------------------------------------------------------------
        # TIME-SERIES VOLATILITY (Trailing 20 days, Phase 12)
        # --------------------------------------------------------------------
        daily_returns = np.diff(close_values) / close_values[:-1]
        trailing_returns = daily_returns[-20:] if len(daily_returns) >= 20 else daily_returns
        sigma20 = float(np.std(trailing_returns)) if len(trailing_returns) >= 2 else 0.015
        sigma_eff = max(sigma20, 0.0001)

        # ====================================================================
        # FEATURE ENGINEERING
        # ====================================================================

        print("⚙️ FEATURE ENGINEERING START")

        engineer = FeatureEngineer()

        feature_matrix = engineer.build(
            ohlcv
        )

        clean_features = (
            FeatureEngineer.handle_missing_values(
                feature_matrix.raw
            )
        )

        if clean_features.empty:
            raise ValueError(
                "Feature engineering produced "
                "an empty feature matrix."
            )

        last_row = clean_features.tail(1)

        print(
            "✅ FEATURE ENGINEERING COMPLETE:",
            f"shape={clean_features.shape}",
        )

        print(
            "📊 FEATURES:",
            list(clean_features.columns),
        )

        # ====================================================================
        # COLLECTIONS
        # ====================================================================

        signals: list[MemberSignal] = []

        forecasts: list[Forecast] = []

        excluded: list[ModelFamily] = []
        exclusion_reasons: dict[str, str] = {}
        rf_shap_result: tuple[list[FeatureContribution], float | None] = ([], None)
        xgb_shap_result: tuple[list[FeatureContribution], float | None] = ([], None)

        contributions: list[
            FeatureContribution
        ] = []

        # ====================================================================
        # DEFAULT FORECASTS & PREDICTION CONTAINERS
        # ====================================================================

        price_forecast_1d = current_price
        price_forecast_7d = current_price
        price_forecast_30d = current_price

        lstm_predictions: list[float] | None = None
        arima_predictions: list[float] | None = None

        # ====================================================================
        # LSTM
        # ====================================================================

        print("=" * 78)
        print("🟢 LSTM CHECK")

        if self._lstm is None:

            print(
                "⚠️ LSTM unavailable: "
                "no loaded model"
            )

            excluded.append("lstm")
            exclusion_reasons["lstm"] = "No active model version loaded"

        elif not LstmModel.has_sufficient_history(
            n_rows
        ):

            print(
                "⚠️ LSTM excluded: "
                f"insufficient history "
                f"({n_rows} rows, "
                f"requires {LSTM_MIN_DAYS})"
            )

            excluded.append("lstm")
            exclusion_reasons["lstm"] = f"Insufficient history ({n_rows} rows, requires {LSTM_MIN_DAYS})"

        else:

            try:

                print("🟢 LSTM START")

                # The model is already trained.
                # Only inference happens here.
                input_window = min(
                    60,
                    n_rows,
                )

                predictions = (
                    self._lstm.predict_next(
                        close_values[
                            -input_window:
                        ],
                        steps_ahead=30,
                    )
                )

                predictions = [
                    float(value)
                    for value in predictions
                ]

                if not predictions:
                    raise ValueError(
                        "LSTM returned no predictions."
                    )

                if not np.isfinite(
                    predictions
                ).all():
                    raise ValueError(
                        "LSTM returned non-finite predictions."
                    )

                lstm_predictions = predictions

                # Phase 12 Time-series probability transformation
                pred_1d = float(predictions[0])
                predicted_return = (pred_1d - current_price) / current_price
                z_lstm = predicted_return / sigma_eff
                p_lstm = float(0.5 * (1.0 + math.erf(z_lstm / math.sqrt(2.0))))
                p_lstm = max(0.0, min(1.0, p_lstm))

                confidence = float(min(1.0, max(0.0, 2.0 * abs(p_lstm - 0.5))))
                signal = float(np.clip((p_lstm - 0.5) * 2.0, -1.0, 1.0))

                signals.append(
                    MemberSignal(
                        model_family="lstm",
                        signal=signal,
                        confidence=confidence,
                        weight=_CONSENSUS_WEIGHTS["lstm"],
                        raw_probability=p_lstm,
                        calibrated_probability=p_lstm,
                    )
                )

                contributions.append(
                    FeatureContribution(
                        name="lstm_1d_probability",
                        value=float(p_lstm - 0.5),
                    )
                )

                forecasts.append(
                    _build_forecast(
                        symbol=symbol,
                        model_family="lstm",
                        predictions=predictions,
                        confidence=confidence,
                        current_price=current_price,
                        model_version_id=(
                            self._model_version_id(
                                "lstm"
                            )
                        ),
                    )
                )

                print(
                    "🟢 LSTM FINISHED:",
                    f"1d={predictions[0]:.4f},",
                    f"7d={predictions[6] if len(predictions) >= 7 else predictions[-1]:.4f},",
                    f"30d={predictions[-1]:.4f}",
                )

            except Exception as exc:

                print(
                    "🔴 LSTM ERROR:",
                    f"{type(exc).__name__}: {exc}",
                )

                excluded.append("lstm")
                exclusion_reasons["lstm"] = f"Inference failed ({type(exc).__name__}: {exc})"

        # ====================================================================
        # ARIMA
        # ====================================================================

        print("=" * 78)
        print("🟣 ARIMA CHECK")

        if self._arima is None:

            print(
                "⚠️ ARIMA unavailable: "
                "no loaded model"
            )

            excluded.append("arima")
            exclusion_reasons["arima"] = "No active model version loaded"

        elif not ArimaModel.has_sufficient_history(
            n_rows
        ):

            print(
                "⚠️ ARIMA excluded: "
                f"insufficient history "
                f"({n_rows} rows, "
                f"requires {ARIMA_MIN_DAYS})"
            )

            excluded.append("arima")
            exclusion_reasons["arima"] = f"Insufficient history ({n_rows} rows, requires {ARIMA_MIN_DAYS})"

        else:

            try:

                print("🟣 ARIMA START")

                predictions = (
                    self._arima.predict_next(
                        steps_ahead=30
                    )
                )

                predictions = [
                    float(value)
                    for value in predictions
                ]

                if not predictions:
                    raise ValueError(
                        "ARIMA returned no predictions."
                    )

                if not np.isfinite(
                    predictions
                ).all():
                    raise ValueError(
                        "ARIMA returned non-finite predictions."
                    )

                arima_predictions = predictions

                # Phase 12 Time-series probability transformation
                pred_1d = float(predictions[0])
                predicted_return = (pred_1d - current_price) / current_price
                z_arima = predicted_return / sigma_eff
                p_arima = float(0.5 * (1.0 + math.erf(z_arima / math.sqrt(2.0))))
                p_arima = max(0.0, min(1.0, p_arima))

                confidence = float(min(1.0, max(0.0, 2.0 * abs(p_arima - 0.5))))
                signal = float(np.clip((p_arima - 0.5) * 2.0, -1.0, 1.0))

                signals.append(
                    MemberSignal(
                        model_family="arima",
                        signal=signal,
                        confidence=confidence,
                        weight=_CONSENSUS_WEIGHTS["arima"],
                        raw_probability=p_arima,
                        calibrated_probability=p_arima,
                    )
                )

                contributions.append(
                    FeatureContribution(
                        name="arima_1d_probability",
                        value=float(p_arima - 0.5),
                    )
                )

                forecasts.append(
                    _build_forecast(
                        symbol=symbol,
                        model_family="arima",
                        predictions=predictions,
                        confidence=confidence,
                        current_price=current_price,
                        model_version_id=(
                            self._model_version_id(
                                "arima"
                            )
                        ),
                    )
                )

                print(
                    "🟣 ARIMA FINISHED:",
                    f"1d={predictions[0]:.4f},",
                    f"7d={predictions[6] if len(predictions) >= 7 else predictions[-1]:.4f},",
                    f"30d={predictions[-1]:.4f}",
                )

            except Exception as exc:

                print(
                    "🔴 ARIMA ERROR:",
                    f"{type(exc).__name__}: {exc}",
                )

                excluded.append("arima")
                exclusion_reasons["arima"] = f"Inference failed ({type(exc).__name__}: {exc})"

        # ====================================================================
        # TWO-MODEL ENSEMBLE PRICE FORECAST (Phase 7C)
        # ====================================================================
        # Headline price forecasts are generated by the robust 2-model ensemble:
        #   P_ensemble(k) = w_lstm * P_lstm(k) + w_arima * P_arima(k)
        # using the empirically evaluated renormalized weights (Phase 7B):
        #   w_lstm  = 0.5882353 (0.20 / 0.34)
        #   w_arima = 0.4117647 (0.14 / 0.34)
        #
        # If one model is excluded or unavailable, falls back gracefully to
        # 100% of the available model, or current_price if neither is available.
        # ====================================================================
        lstm_p1 = (
            lstm_predictions[0]
            if (lstm_predictions and len(lstm_predictions) >= 1)
            else None
        )
        arima_p1 = (
            arima_predictions[0]
            if (arima_predictions and len(arima_predictions) >= 1)
            else None
        )
        price_forecast_1d = _compute_ensemble_price(
            lstm_p1,
            arima_p1,
            current_price,
            PRICE_ENSEMBLE_WEIGHT_LSTM,
            PRICE_ENSEMBLE_WEIGHT_ARIMA,
        )

        lstm_p7 = (
            lstm_predictions[6]
            if (lstm_predictions and len(lstm_predictions) >= 7)
            else (lstm_predictions[-1] if lstm_predictions else None)
        )
        arima_p7 = (
            arima_predictions[6]
            if (arima_predictions and len(arima_predictions) >= 7)
            else (arima_predictions[-1] if arima_predictions else None)
        )
        price_forecast_7d = _compute_ensemble_price(
            lstm_p7,
            arima_p7,
            current_price,
            PRICE_ENSEMBLE_WEIGHT_LSTM,
            PRICE_ENSEMBLE_WEIGHT_ARIMA,
        )

        lstm_p30 = (
            lstm_predictions[29]
            if (lstm_predictions and len(lstm_predictions) >= 30)
            else (lstm_predictions[-1] if lstm_predictions else None)
        )
        arima_p30 = (
            arima_predictions[29]
            if (arima_predictions and len(arima_predictions) >= 30)
            else (arima_predictions[-1] if arima_predictions else None)
        )
        price_forecast_30d = _compute_ensemble_price(
            lstm_p30,
            arima_p30,
            current_price,
            PRICE_ENSEMBLE_WEIGHT_LSTM,
            PRICE_ENSEMBLE_WEIGHT_ARIMA,
        )

        print(
            "🔮 SHORT-TERM ENSEMBLE FORECAST (LSTM + ARIMA):",
            f"1d={price_forecast_1d:.4f},",
            f"7d={price_forecast_7d:.4f},",
            f"30d={price_forecast_30d:.4f}",
        )

        # ====================================================================
        # PROPHET (PHASE 7 ARCHITECTURE DECISION)
        # ====================================================================
        # Architectural Decision based on 180 out-of-sample trading days
        # across three distinct historical regimes (Phases 4-6):
        # 1. Raw Prophet price levels suffer from structural trend miscalibration
        #    and must NOT be used directly for production price/signal generation.
        # 2. Anchored Prophet was evaluated but exhibited strong regime-dependent
        #    performance (e.g. +11.7% error penalty in volatile/correction regimes).
        # 3. Prophet is therefore excluded from direct production short-term price
        #    forecasting (1d, 7d, 30d), BUY/SELL signal generation, and confidence
        #    calculation.
        # 4. Prophet remains available in the repository and model registry for
        #    potential future secondary macro-trend/context features.
        # ====================================================================

        print("=" * 78)
        print("🔵 PROPHET CHECK")
        print(
            "⚠️ Prophet excluded from direct price forecast and signal path "
            "(Phase 7 robust 2-model ensemble architecture)"
        )
        excluded.append("prophet")
        exclusion_reasons["prophet"] = "Excluded from directional price consensus by architecture (Phase 7 isolated)"

        # ====================================================================
        # RANDOM FOREST
        # ====================================================================

        print("=" * 78)
        print("🟡 RANDOM FOREST CHECK")

        if self._random_forest is None:

            print(
                "⚠️ Random Forest unavailable: "
                "no loaded model"
            )

            excluded.append("random_forest")
            exclusion_reasons["random_forest"] = "No active model version loaded"

        elif not RandomForestModel.has_sufficient_history(
            n_rows
        ):

            print(
                "⚠️ Random Forest excluded: "
                f"insufficient history "
                f"({n_rows} rows, "
                f"requires {RF_MIN_DAYS})"
            )

            excluded.append("random_forest")
            exclusion_reasons["random_forest"] = f"Insufficient history ({n_rows} rows, requires {RF_MIN_DAYS})"

        else:

            try:

                print(
                    "🟡 RANDOM FOREST START"
                )

                p_rf_raw: float | None = None
                p_rf_cal: float | None = None

                rf_features = last_row
                if hasattr(self._random_forest, "feature_names") and self._random_forest.feature_names:
                    expected_cols = [c for c in self._random_forest.feature_names if c in last_row.columns]
                    if len(expected_cols) == len(self._random_forest.feature_names):
                        rf_features = last_row[expected_cols]

                if hasattr(self._random_forest, "predict_calibrated_movement"):
                    try:
                        cal_res = (
                            self._random_forest
                            .predict_calibrated_movement(
                                rf_features
                            )
                        )
                        if (
                            isinstance(cal_res, (tuple, list))
                            and len(cal_res) == 2
                            and len(cal_res[0]) > 0
                            and len(cal_res[1]) > 0
                        ):
                            p_rf_raw = _clamp_probability(float(cal_res[0][0]))
                            p_rf_cal = _clamp_probability(float(cal_res[1][0]))
                    except Exception:
                        p_rf_raw = None
                        p_rf_cal = None

                if p_rf_raw is None or p_rf_cal is None:
                    probability_array = (
                        self._random_forest
                        .predict_movement(
                            rf_features
                        )
                    )
                    if len(probability_array) == 0:
                        raise ValueError(
                            "Random Forest returned no probability."
                        )
                    p_rf_raw = _clamp_probability(float(probability_array[0]))
                    p_rf_cal = p_rf_raw

                confidence = max(
                    p_rf_cal,
                    1.0 - p_rf_cal,
                )

                signal = (
                    p_rf_cal - 0.5
                ) * 2.0

                signals.append(
                    MemberSignal(
                        model_family="random_forest",
                        signal=signal,
                        confidence=confidence,
                        weight=_CONSENSUS_WEIGHTS[
                            "random_forest"
                        ],
                        raw_probability=p_rf_raw,
                        calibrated_probability=p_rf_cal,
                    )
                )

                rf_shap_result = _shap_explain_model(
                    self._random_forest,
                    last_row,
                )

                print(
                    "🟡 RANDOM FOREST FINISHED:",
                    f"raw_prob={p_rf_raw:.4f},",
                    f"cal_prob={p_rf_cal:.4f},",
                    f"signal={signal:+.4f}",
                )

            except Exception as exc:

                print(
                    "🔴 RANDOM FOREST ERROR:",
                    f"{type(exc).__name__}: {exc}",
                )

                excluded.append(
                    "random_forest"
                )
                exclusion_reasons["random_forest"] = f"Inference failed ({type(exc).__name__}: {exc})"

        # ====================================================================
        # XGBOOST
        # ====================================================================

        print("=" * 78)
        print("🔶 XGBOOST CHECK")

        if self._xgboost is None:

            print(
                "⚠️ XGBoost unavailable: "
                "no loaded model"
            )

            excluded.append("xgboost")
            exclusion_reasons["xgboost"] = "No active model version loaded"

        elif not XgboostModel.has_sufficient_history(
            n_rows
        ):

            print(
                "⚠️ XGBoost excluded: "
                f"insufficient history "
                f"({n_rows} rows, "
                f"requires {XGB_MIN_DAYS})"
            )

            excluded.append("xgboost")
            exclusion_reasons["xgboost"] = f"Insufficient history ({n_rows} rows, requires {XGB_MIN_DAYS})"

        else:

            try:

                print("🔶 XGBOOST START")

                p_xgb_raw: float | None = None
                p_xgb_cal: float | None = None

                xgb_features = last_row
                if hasattr(self._xgboost, "feature_names") and self._xgboost.feature_names:
                    expected_cols = [c for c in self._xgboost.feature_names if c in last_row.columns]
                    if len(expected_cols) == len(self._xgboost.feature_names):
                        xgb_features = last_row[expected_cols]

                if hasattr(self._xgboost, "predict_calibrated_movement"):
                    try:
                        cal_res = (
                            self._xgboost
                            .predict_calibrated_movement(
                                xgb_features
                            )
                        )
                        if (
                            isinstance(cal_res, (tuple, list))
                            and len(cal_res) == 2
                            and len(cal_res[0]) > 0
                            and len(cal_res[1]) > 0
                        ):
                            p_xgb_raw = _clamp_probability(float(cal_res[0][0]))
                            p_xgb_cal = _clamp_probability(float(cal_res[1][0]))
                    except Exception:
                        p_xgb_raw = None
                        p_xgb_cal = None

                if p_xgb_raw is None or p_xgb_cal is None:
                    (
                        buy_probability_array,
                        sell_probability_array,
                    ) = (
                        self._xgboost
                        .predict_buy_sell_probabilities(
                            xgb_features
                        )
                    )
                    if (
                        len(buy_probability_array) == 0
                        or len(sell_probability_array) == 0
                    ):
                        raise ValueError(
                            "XGBoost returned no probabilities."
                        )
                    p_xgb_raw = _clamp_probability(float(buy_probability_array[0]))
                    p_xgb_cal = p_xgb_raw

                confidence = max(
                    p_xgb_cal,
                    1.0 - p_xgb_cal,
                )

                signal = (
                    p_xgb_cal - 0.5
                ) * 2.0

                signals.append(
                    MemberSignal(
                        model_family="xgboost",
                        signal=signal,
                        confidence=confidence,
                        weight=_CONSENSUS_WEIGHTS[
                            "xgboost"
                        ],
                        raw_probability=p_xgb_raw,
                        calibrated_probability=p_xgb_cal,
                    )
                )

                xgb_shap_result = _shap_explain_model(
                    self._xgboost,
                    last_row,
                )

                print(
                    "🔶 XGBOOST FINISHED:",
                    f"raw_prob={p_xgb_raw:.4f},",
                    f"cal_prob={p_xgb_cal:.4f},",
                    f"signal={signal:+.4f}",
                )

            except Exception as exc:

                print(
                    "🔴 XGBOOST ERROR:",
                    f"{type(exc).__name__}: {exc}",
                )

                excluded.append("xgboost")
                exclusion_reasons["xgboost"] = f"Inference failed ({type(exc).__name__}: {exc})"

        # ====================================================================
        # FINBERT
        # ====================================================================

        print("=" * 78)
        print("🟠 FINBERT CHECK")

        sentiment_score = 0.0

        if self._finbert is None:

            print(
                "⚠️ FinBERT unavailable: "
                "no loaded model"
            )

            excluded.append("finbert")
            exclusion_reasons["finbert"] = "Pretrained FinBERT model not initialized"

        elif not news_texts:

            print(
                "⚠️ FinBERT excluded: "
                "no news text"
            )

            excluded.append("finbert")
            exclusion_reasons["finbert"] = "No recent news coverage available for sentiment scoring"

        else:

            try:

                print(
                    "🟠 FINBERT START:",
                    f"{len(news_texts)} news items",
                )

                sentiment_results = (
                    self._finbert.analyze_batch(
                        news_texts
                    )
                )

                if not sentiment_results:

                    raise ValueError(
                        "FinBERT returned no sentiment results."
                    )

                label_values = {
                    "positive": 1.0,
                    "neutral": 0.0,
                    "negative": -1.0,
                }

                weighted_sentiments = []

                confidence_values = []

                for result in sentiment_results:

                    confidence = _clamp_probability(
                        float(
                            result.confidence
                        )
                    )

                    sentiment = (
                        label_values.get(
                            str(
                                result.label
                            ).lower(),
                            0.0,
                        )
                    )

                    weighted_sentiments.append(
                        sentiment
                        * confidence
                    )

                    confidence_values.append(
                        confidence
                    )

                sentiment_score = float(
                    np.mean(
                        weighted_sentiments
                    )
                )

                avg_confidence = float(
                    np.mean(
                        confidence_values
                    )
                )

                sentiment_score = max(
                    -1.0,
                    min(
                        1.0,
                        sentiment_score,
                    ),
                )

                signals.append(
                    MemberSignal(
                        model_family="finbert",
                        signal=sentiment_score,
                        confidence=avg_confidence,
                        weight=0.0,
                        raw_probability=None,
                        calibrated_probability=None,
                    )
                )

                contributions.append(
                    FeatureContribution(
                        name="finbert_sentiment",
                        value=sentiment_score,
                    )
                )

                print(
                    "🟠 FINBERT FINISHED:",
                    f"sentiment={sentiment_score:+.4f},",
                    f"confidence={avg_confidence:.4f}",
                )

            except Exception as exc:

                print(
                    "🔴 FINBERT ERROR:",
                    f"{type(exc).__name__}: {exc}",
                )

                excluded.append("finbert")
                exclusion_reasons["finbert"] = f"NLP sentiment analysis failed ({type(exc).__name__}: {exc})"

        # ====================================================================
        # REMOVE DUPLICATE EXCLUSIONS
        # ====================================================================

        excluded = list(
            dict.fromkeys(
                excluded
            )
        )

        # ====================================================================
        # ACTIVE MODEL SET
        # ====================================================================

        active_models = {
            signal.model_family
            for signal in signals
        }

        # A successfully executed model must never appear
        # in excluded_models.
        excluded = [
            model
            for model in excluded
            if model not in active_models
        ]
        for active in active_models:
            exclusion_reasons.pop(active, None)

        # ====================================================================
        # NO MODEL FALLBACK
        # ====================================================================

        # IMPORTANT:
        #
        # We DO NOT create a fake LSTM/HOLD signal here.
        #
        # If all models are unavailable, the engine cannot honestly
        # claim that a model produced a prediction.
        #
        # The engine therefore produces a neutral recommendation
        # with zero contributing models.
        # ====================================================================
        # SAFE SHORT-TERM PRICE FORECASTS (LSTM + ARIMA)
        # ====================================================================

        price_forecast_1d = _safe_forecast(
            price_forecast_1d,
            current_price,
        )

        price_forecast_7d = _safe_forecast(
            price_forecast_7d,
            current_price,
        )

        price_forecast_30d = _safe_forecast(
            price_forecast_30d,
            current_price,
        )

        # Ensemble 1-day predicted return for soft divergence check
        ensemble_return_1d = (
            (price_forecast_1d - current_price) / current_price
            if current_price > 0
            else 0.0
        )

        # ====================================================================
        # CALIBRATED PROBABILITY CONSENSUS (Phase 11 Audited Architecture)
        # ====================================================================

        # Collect raw and calibrated probability mappings
        calibrated_probs_dict: dict[str, float] = {}
        raw_probs_dict: dict[str, float] = {}
        for s in signals:
            if s.calibrated_probability is not None:
                calibrated_probs_dict[s.model_family] = float(s.calibrated_probability)
            if s.raw_probability is not None:
                raw_probs_dict[s.model_family] = float(s.raw_probability)

        # Active consensus models: {lstm, arima, random_forest, xgboost}
        consensus_signals = [
            s
            for s in signals
            if s.model_family in _CONSENSUS_WEIGHTS
            and s.calibrated_probability is not None
        ]

        advisory_warnings: list[str] = []
        divergence_flag: bool = False

        if not consensus_signals:
            print(
                "⚠️ NO CONSENSUS MODELS PRODUCED CALIBRATED PROBABILITIES"
            )
            consensus_prob = 0.5
            delta = 0.0
            overall_confidence = 0.0
            verdict = "hold"
            weighted_signal = 0.0
            advisory_warnings.append(
                "No active or fresh models produced signals. Defaulting to neutral HOLD."
            )
        else:
            # Check available base weights
            total_consensus_weight = sum(
                _CONSENSUS_WEIGHTS[s.model_family]
                for s in consensus_signals
            )

            if total_consensus_weight <= 0:
                raise RuntimeError(
                    "Active consensus model weights must sum to a positive value."
                )

            # Renormalize weights strictly over available models
            renormalized_weights = {
                s.model_family: _CONSENSUS_WEIGHTS[s.model_family] / total_consensus_weight
                for s in consensus_signals
            }

            # Update weights on member signals for explainability/reporting
            signals = [
                MemberSignal(
                    model_family=s.model_family,
                    signal=s.signal,
                    confidence=s.confidence,
                    weight=renormalized_weights.get(s.model_family, 0.0),
                    raw_probability=s.raw_probability,
                    calibrated_probability=s.calibrated_probability,
                )
                for s in signals
            ]

            # Consensus Probability: P_consensus = sum(w_i' * P_i)
            consensus_prob = sum(
                renormalized_weights[s.model_family] * float(s.calibrated_probability)
                for s in consensus_signals
            )
            consensus_prob = _clamp_probability(consensus_prob)

            # Decision threshold: delta = P_consensus - 0.50
            delta = consensus_prob - 0.50

            # Decision rule:
            # if delta > 0.10: BUY
            # elif delta < -0.10: SELL
            # else: HOLD
            if delta > _BUY_THRESHOLD_DELTA:
                verdict = "buy"
            elif delta < _SELL_THRESHOLD_DELTA:
                verdict = "sell"
            else:
                verdict = "hold"

            # Model-Consensus Dispersion Confidence:
            # C = 2 * abs(P_consensus - 0.50) * (1 - sqrt(sum(w_i' * (P_i - P_consensus)^2)))
            # Clamped in [0, 1]
            dispersion_sq = sum(
                renormalized_weights[s.model_family]
                * ((float(s.calibrated_probability) - consensus_prob) ** 2)
                for s in consensus_signals
            )
            dispersion = math.sqrt(max(0.0, dispersion_sq))
            raw_confidence = 2.0 * abs(delta) * (1.0 - dispersion)
            overall_confidence = max(0.0, min(1.0, raw_confidence))

            # Legacy weighted signal representation
            weighted_signal = float(delta * 2.0)

            # ================================================================
            # SOFT DIVERGENCE WARNING (Advisory only - does NOT alter verdict)
            # ================================================================
            if verdict == "buy" and ensemble_return_1d < 0:
                divergence_flag = True
                advisory_warnings.append(
                    "Model consensus is bullish while the short-term price forecast remains negative."
                )
            elif verdict == "sell" and ensemble_return_1d > 0:
                divergence_flag = True
                advisory_warnings.append(
                    "Model consensus is bearish while the short-term price forecast remains positive."
                )

        # ====================================================================
        # DATA QUALITY
        # ====================================================================

        data_quality = _determine_data_quality(
            n_rows=n_rows,
            excluded=excluded,
            active_models=active_models,
        )

        # ====================================================================
        # EXPLAINABILITY (Single Named Tree Explainer — Never Mix Scales)
        # ====================================================================

        if xgb_shap_result[0]:
            selected_contributions = list(xgb_shap_result[0])
            explained_model_name = "xgboost"
            shap_base_val = xgb_shap_result[1]
            shap_output_scale = "log-odds (XGBoost TreeSHAP margin)"
        elif rf_shap_result[0]:
            selected_contributions = list(rf_shap_result[0])
            explained_model_name = "random_forest"
            shap_base_val = rf_shap_result[1]
            shap_output_scale = "class-1 probability (Random Forest TreeSHAP)"
        else:
            selected_contributions = list(contributions)
            explained_model_name = "unavailable"
            shap_base_val = None
            shap_output_scale = "unavailable"

        selected_contributions.sort(
            key=lambda contribution: abs(
                contribution.value
            ),
            reverse=True,
        )

        shap_metadata: dict[str, Any] = {
            "explained_model": explained_model_name,
            "shap_base_value": (
                round(float(shap_base_val), 4)
                if shap_base_val is not None and math.isfinite(float(shap_base_val))
                else None
            ),
            "output_scale": shap_output_scale,
            "attribution_scope": (
                f"TreeSHAP explains the individual {explained_model_name.upper()} tree classifier only "
                f"({shap_output_scale}). It is not an exact additive attribution of the 4-model hybrid ensemble."
                if explained_model_name != "unavailable"
                else "TreeSHAP attribution unavailable for this run."
            ),
        }

        risk_metrics = _compute_risk_metrics(
            ohlcv=ohlcv,
            calibrated_probabilities=calibrated_probs_dict,
            symbol=symbol,
        )

        explainability = ExplainabilityPayload(
            top_contributions=tuple(
                selected_contributions[:8]
            ),
            base_value=current_price,
            method=(
                "shap_tree_explainer"
                if explained_model_name != "unavailable"
                else "calibrated_probability_consensus"
            ),
            reasoning=_build_reasoning(
                verdict=verdict,
                signals=signals,
                excluded=excluded,
                consensus_probability=consensus_prob,
                delta=delta,
                exclusion_reasons=exclusion_reasons,
            ),
        )

        # ====================================================================
        # RECOMMENDATION
        # ====================================================================

        recommendation = Recommendation.create(
            symbol=symbol,
            verdict=verdict,
            confidence=Confidence(
                round(
                    overall_confidence,
                    4,
                )
            ),
            price_forecast=price_forecast_1d,
            sentiment_score=round(
                sentiment_score,
                4,
            ),
            explainability=explainability,
            data_quality=data_quality,
            contributing_models=tuple(
                signal.model_family
                for signal in signals
            ),
            consensus_probability=round(consensus_prob, 4),
            delta=round(delta, 4),
            calibrated_probabilities={
                k: round(v, 4) for k, v in calibrated_probs_dict.items()
            },
            advisory_warnings=tuple(advisory_warnings),
            divergence_flag=divergence_flag,
        )

        # ====================================================================
        # FINAL LOGGING
        # ====================================================================

        print("=" * 78)
        print("🏁 DECISION ENGINE COMPLETE")

        print(
            f"📌 VERDICT: "
            f"{verdict.upper()}"
        )

        print(
            f"📌 CONSENSUS PROBABILITY: "
            f"{consensus_prob:.4f}"
        )

        print(
            f"📌 DELTA: "
            f"{delta:+.4f}"
        )

        print(
            f"📌 CONFIDENCE: "
            f"{overall_confidence:.4f}"
        )

        print(
            f"📌 WEIGHTED SIGNAL: "
            f"{weighted_signal:+.4f}"
        )

        print(
            f"📌 1D FORECAST: "
            f"{price_forecast_1d:.4f}"
        )

        print(
            f"📌 7D FORECAST: "
            f"{price_forecast_7d:.4f}"
        )

        print(
            f"📌 30D FORECAST: "
            f"{price_forecast_30d:.4f}"
        )

        print(
            "📌 ACTIVE MODELS:",
            [
                signal.model_family
                for signal in signals
            ],
        )

        print(
            "📌 EXCLUDED MODELS:",
            excluded,
        )

        print(
            f"📌 DATA QUALITY: "
            f"{data_quality}"
        )

        if advisory_warnings:
            print(
                "📌 ADVISORY WARNINGS:",
                advisory_warnings,
            )

        print("=" * 78)

        return DecisionEngineResult(
            recommendation=recommendation,
            member_signals=tuple(
                signals
            ),
            member_forecasts=tuple(
                forecasts
            ),
            excluded_models=tuple(
                excluded
            ),
            price_forecast_1d=price_forecast_1d,
            price_forecast_7d=price_forecast_7d,
            price_forecast_30d=price_forecast_30d,
            consensus_probability=round(consensus_prob, 4),
            delta=round(delta, 4),
            calibrated_probabilities={
                k: round(v, 4) for k, v in calibrated_probs_dict.items()
            },
            raw_probabilities={
                k: round(v, 4) for k, v in raw_probs_dict.items()
            },
            advisory_warnings=tuple(advisory_warnings),
            divergence_flag=divergence_flag,
            exclusion_reasons=exclusion_reasons,
            shap_metadata=shap_metadata,
            risk_metrics=risk_metrics,
        )


# ============================================================================
# FORECAST CONSTRUCTION
# ============================================================================


def _build_forecast(
    *,
    symbol: str,
    model_family: ModelFamily,
    predictions: list[float],
    confidence: float,
    current_price: float,
    model_version_id: ModelVersionId,
) -> Forecast:

    if not predictions:
        predictions = [
            current_price
        ]

    points: list[HorizonPoint] = []

    horizons = {
        1: 0,
        7: min(
            6,
            len(predictions) - 1,
        ),
        30: min(
            29,
            len(predictions) - 1,
        ),
    }

    confidence = max(
        0.0,
        min(
            1.0,
            float(confidence),
        ),
    )

    uncertainty_fraction = max(
        0.01,
        min(
            0.25,
            0.20
            * (
                1.0
                - confidence
            ),
        ),
    )

    for (
        horizon_days,
        index,
    ) in horizons.items():

        predicted_price = float(
            predictions[index]
        )

        if not math.isfinite(
            predicted_price
        ):
            predicted_price = (
                current_price
            )

        uncertainty = (
            abs(
                predicted_price
            )
            * uncertainty_fraction
        )

        if uncertainty <= 0:
            uncertainty = max(
                abs(
                    current_price
                )
                * 0.01,
                0.01,
            )

        lower_bound = max(
            0.0,
            predicted_price
            - uncertainty,
        )

        upper_bound = (
            predicted_price
            + uncertainty
        )

        points.append(
            HorizonPoint(
                horizon_days=horizon_days,
                predicted_price=predicted_price,
                lower_bound=float(
                    lower_bound
                ),
                upper_bound=float(
                    upper_bound
                ),
            )
        )

    return Forecast.create(
        symbol=symbol,
        model_family=model_family,
        model_version_id=model_version_id,
        points=tuple(points),
        confidence=Confidence(
            round(
                confidence,
                4,
            )
        ),
        data_quality="full",
    )


# ============================================================================
# TWO-MODEL ENSEMBLE PRICE (Phase 7C)
# ============================================================================


def _compute_ensemble_price(
    lstm_price: float | None,
    arima_price: float | None,
    fallback_price: float,
    w_lstm: float = PRICE_ENSEMBLE_WEIGHT_LSTM,
    w_arima: float = PRICE_ENSEMBLE_WEIGHT_ARIMA,
) -> float:
    """
    Compute two-model ensemble price forecast using renormalized weights (Phase 7B).

    P_ensemble(k) = w_lstm * P_lstm(k) + w_arima * P_arima(k)

    If both models are available:
        P_ensemble = (w_lstm * P_lstm + w_arima * P_arima) / (w_lstm + w_arima)
    If only LSTM is available:
        Falls back to 100% LSTM.
    If only ARIMA is available:
        Falls back to 100% ARIMA.
    If neither is available:
        Falls back to fallback_price (latest actual close price).
    """
    has_lstm = (
        lstm_price is not None
        and math.isfinite(lstm_price)
        and lstm_price > 0
    )
    has_arima = (
        arima_price is not None
        and math.isfinite(arima_price)
        and arima_price > 0
    )

    if has_lstm and has_arima:
        total_w = w_lstm + w_arima
        return float((w_lstm * lstm_price + w_arima * arima_price) / total_w)
    elif has_lstm:
        return float(lstm_price)
    elif has_arima:
        return float(arima_price)
    else:
        return float(fallback_price)


# ============================================================================
# SAFE FORECAST
# ============================================================================


def _safe_forecast(
    value: float,
    fallback: float,
) -> float:

    try:
        numeric_value = float(
            value
        )
    except (
        TypeError,
        ValueError,
    ):
        return float(
            fallback
        )

    if not math.isfinite(
        numeric_value
    ):
        return float(
            fallback
        )

    if numeric_value <= 0:
        return float(
            fallback
        )

    return numeric_value


# ============================================================================
# PROBABILITY
# ============================================================================


def _clamp_probability(
    probability: float,
) -> float:

    try:
        probability = float(
            probability
        )
    except (
        TypeError,
        ValueError,
    ):
        return 0.5

    if not math.isfinite(
        probability
    ):
        return 0.5

    return max(
        0.0,
        min(
            1.0,
            probability,
        ),
    )


# ============================================================================
# SHAP
# ============================================================================


def _shap_explain_model(
    model: object,
    feature_row: pd.DataFrame,
) -> tuple[list[FeatureContribution], float | None]:
    """Run genuine ShapExplainerService on one named tree model and return (contributions, base_value)."""
    try:
        aligned_row = feature_row
        expected_names = getattr(model, "feature_names", None) or getattr(
            model, "_feature_names", None
        )
        if expected_names:
            valid_cols = [c for c in expected_names if c in feature_row.columns]
            if len(valid_cols) == len(expected_names):
                aligned_row = feature_row[valid_cols]

        service = ShapExplainerService(model)
        payload = service.explain(aligned_row)
        return list(payload.top_contributions), float(payload.base_value)
    except Exception as exc:
        print(
            "⚠️ SHAP unavailable:",
            f"{type(exc).__name__}: {exc}",
        )
        return [], None


def _shap_contributions(
    model: object,
    feature_row: pd.DataFrame,
) -> list[FeatureContribution]:
    contribs, _ = _shap_explain_model(model, feature_row)
    return contribs


def _compute_risk_metrics(
    *,
    ohlcv: pd.DataFrame,
    calibrated_probabilities: dict[str, float],
    symbol: str,
) -> dict[str, Any]:
    """Compute genuine quantitative risk metrics from trailing OHLCV bars and model votes."""
    closes = pd.to_numeric(ohlcv["close"], errors="coerce").dropna()
    window = closes.tail(252)
    n_bars = int(len(window))
    if n_bars < 5:
        return {}

    daily_returns = window.pct_change().dropna()
    daily_std = float(daily_returns.std(ddof=1)) if len(daily_returns) > 1 else 0.0
    daily_mean = float(daily_returns.mean()) if len(daily_returns) > 0 else 0.0

    ann_vol_pct = round(daily_std * math.sqrt(252) * 100.0, 2)
    rolling_max = window.cummax()
    drawdowns = (window - rolling_max) / rolling_max
    max_dd_pct = round(float(drawdowns.min()) * 100.0, 2) if not drawdowns.empty else 0.0

    # 1-day 95% Parametric VaR (positive loss magnitude in %)
    var_95_param = round(max(0.0, (1.64485 * daily_std - daily_mean) * 100.0), 2)
    # 1-day 95% Historical VaR (5th percentile loss magnitude in %)
    var_95_hist = (
        round(max(0.0, float(-np.percentile(daily_returns.to_numpy(dtype=float), 5)) * 100.0), 2)
        if len(daily_returns) >= 5
        else var_95_param
    )

    prob_vals = [float(v) for v in calibrated_probabilities.values() if math.isfinite(float(v))]
    model_disagreement = round(float(np.std(prob_vals)), 4) if len(prob_vals) >= 2 else 0.0

    if ann_vol_pct >= 30.0:
        gating_status = "elevated"
    elif ann_vol_pct >= 22.0 or model_disagreement >= 0.18:
        gating_status = "caution"
    else:
        gating_status = "passed"

    idx = window.index
    def _fmt_date(ts: Any) -> str:
        try:
            t = pd.Timestamp(ts)
            if symbol.upper().endswith((".NS", ".BO")) and t.tzinfo is not None:
                t = t.tz_convert("Asia/Kolkata")
            return t.strftime("%Y-%m-%d")
        except Exception:
            return str(ts)[:10]

    window_start = _fmt_date(idx[0]) if len(idx) > 0 else ""
    window_end = _fmt_date(idx[-1]) if len(idx) > 0 else ""

    return {
        "annualized_volatility_pct": ann_vol_pct,
        "max_drawdown_pct": max_dd_pct,
        "var_95_parametric_pct": var_95_param,
        "var_95_historical_pct": var_95_hist,
        "model_disagreement": model_disagreement,
        "risk_gating_status": gating_status,
        "calculation_window_bars": n_bars,
        "window_start": window_start,
        "window_end": window_end,
        "data_cutoff": window_end,
    }


# ============================================================================
# DIRECTION SIGNAL
# ============================================================================


def _direction_signal(
    current_price: float,
    forecast_price: float,
) -> float:

    if (
        not math.isfinite(
            current_price
        )
        or not math.isfinite(
            forecast_price
        )
        or current_price <= 0
    ):
        return 0.0

    pct_change = (
        forecast_price
        - current_price
    ) / current_price

    return float(
        np.tanh(
            pct_change * 10.0
        )
    )


# ============================================================================
# SIGNAL COMBINATION
# ============================================================================


def _combine_signals(
    signals: list[MemberSignal],
) -> tuple[float, float]:

    if not signals:
        return (
            0.0,
            0.0,
        )

    confidence_adjusted_weights = [
        signal.weight
        * signal.confidence
        for signal in signals
    ]

    total_weight = sum(
        confidence_adjusted_weights
    )

    if total_weight <= 0:

        weighted_signal = float(
            np.mean(
                [
                    signal.signal
                    for signal in signals
                ]
            )
        )

        average_confidence = float(
            np.mean(
                [
                    signal.confidence
                    for signal in signals
                ]
            )
        )

        return (
            average_confidence,
            weighted_signal,
        )

    weighted_signal = (
        sum(
            signal.signal
            * adjusted_weight
            for (
                signal,
                adjusted_weight,
            ) in zip(
                signals,
                confidence_adjusted_weights,
                strict=True,
            )
        )
        / total_weight
    )

    average_confidence = float(
        np.mean(
            [
                signal.confidence
                for signal in signals
            ]
        )
    )

    signal_values = [
        signal.signal
        for signal in signals
    ]

    agreement_penalty = (
        float(
            np.std(
                signal_values
            )
        )
        if len(signal_values) > 1
        else 0.0
    )

    agreement_factor = max(
        0.2,
        1.0
        - agreement_penalty,
    )

    overall_confidence = min(
        1.0,
        max(
            0.0,
            average_confidence
            * agreement_factor,
        ),
    )

    return (
        float(
            overall_confidence
        ),
        float(
            weighted_signal
        ),
    )


# ============================================================================
# VERDICT
# ============================================================================


def _signal_to_verdict(
    weighted_signal: float,
) -> Verdict:

    if weighted_signal > _BUY_THRESHOLD:
        return "buy"

    if weighted_signal < _SELL_THRESHOLD:
        return "sell"

    return "hold"


# ============================================================================
# DATA QUALITY
# ============================================================================


def _determine_data_quality(
    *,
    n_rows: int,
    excluded: list[ModelFamily],
    active_models: set[ModelFamily],
) -> DataQuality:

    # This should normally be unreachable because decide()
    # rejects datasets below this threshold.
    if n_rows < MINIMUM_DECISION_HISTORY_DAYS:
        return "insufficientHistory"

    # All 4 intended directional price consensus models successfully participated.
    # FinBERT is auxiliary sentiment analysis (not a price model).
    # Prophet is an independent experimental forecast (Phase 7 isolated).
    # Intentional architectural exclusions must never trigger Partial Ensemble.
    price_consensus_models = {
        "random_forest",
        "xgboost",
        "lstm",
        "arima",
    }
    if price_consensus_models.issubset(active_models):
        return "full"

    # At least one model executed, but some models were excluded.
    if active_models:
        return "partialEnsemble"

    # Sufficient market history exists, but no model was available.
    return "insufficientHistory"


# ============================================================================
# REASONING
# ============================================================================


def _build_reasoning(
    verdict: Verdict,
    signals: list[MemberSignal],
    excluded: list[ModelFamily],
    consensus_probability: float | None = None,
    delta: float | None = None,
    exclusion_reasons: dict[str, str] | None = None,
) -> str:

    if signals:

        contributing = ", ".join(
            (
                f"{signal.model_family}"
                f"(signal={signal.signal:+.2f}, "
                f"confidence={signal.confidence:.2f}, "
                f"weight={signal.weight:.2f}"
                + (
                    f", cal_prob={signal.calibrated_probability:.4f}"
                    if signal.calibrated_probability is not None
                    else ""
                )
                + ")"
            )
            for signal in signals
        )

        if consensus_probability is not None and delta is not None:
            reasoning = (
                f"Verdict '{verdict}' derived from calibrated probability consensus ensemble "
                f"(P_consensus={consensus_probability:.4f}, delta={delta:+.4f}) "
                f"across model votes: {contributing}."
            )
        else:
            reasoning = (
                f"Verdict '{verdict}' derived from "
                "calibrated probability consensus ensemble "
                f"votes: {contributing}."
            )

    else:

        reasoning = (
            f"Verdict '{verdict}' produced because "
            "no model family successfully produced "
            "an inference signal."
        )

    if excluded:
        if exclusion_reasons:
            reasons_parts = [
                f"{model} ({exclusion_reasons[model]})" if model in exclusion_reasons else model
                for model in excluded
            ]
            reasoning += (
                " Excluded model families: "
                f"{', '.join(reasons_parts)}."
            )
        else:
            reasoning += (
                " Excluded model families: "
                f"{', '.join(excluded)}."
            )

    return reasoning