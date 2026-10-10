"""
LSTM log-return forecasting model for INVEST IQ.

Responsibilities
----------------
- Learn stationary temporal patterns from historical log returns.
- Use a 60-observation lookback window of log returns.
- Target: next-day log return r_t = ln(P_t / P_{t-1}).
- Produce recursive multi-step price forecasts anchored to current price:
    P_{t+1} = P_t * exp(r_{t+1})
- Perform chronological train/validation splitting.
- Prevent normalization leakage from validation or test data.
- Persist model weights and log-return normalization metadata.
- Reject incompatible legacy price-level checkpoints.
- Support CUDA when available, with CPU fallback.
- Provide validation metrics for model registry tracking.

Important
---------
This model consumes log returns derived from closing-price history.
By predicting stationary returns instead of raw price levels, the model
avoids the systematic level bias and mean-reversion drift inherent in
standardizing non-stationary price series.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt
import torch
from torch import nn

from src.infrastructure.ml.models.metrics import RegressionMetrics


# ============================================================================
# CONFIGURATION
# ============================================================================

LOOKBACK_WINDOW = 60

# Minimum history required by the current INVEST IQ test suite and model
# contract.
#
# With 90 observations and a 60-observation lookback on log returns (89 returns):
#     80 training returns
#     - 60 lookback
#     = 20 training windows
# This satisfies MINIMUM_TRAINING_WINDOWS.
MINIMUM_HISTORY_DAYS = 90

DEFAULT_EPOCHS = 50

DEFAULT_LEARNING_RATE = 0.001

DEFAULT_HIDDEN_SIZE = 64

DEFAULT_NUM_LAYERS = 1

DEFAULT_VALIDATION_RATIO = 0.20

EARLY_STOPPING_PATIENCE = 8

MINIMUM_TRAINING_WINDOWS = 20

RANDOM_SEED = 42

TARGET_TYPE = "log_return"

# Numerical safety clamp for individual 1-day predicted log returns.
# Prevents exp() overflow/underflow while accommodating large real market moves.
MAX_PREDICTED_LOG_RETURN = 0.5   # ~ +64.8%
MIN_PREDICTED_LOG_RETURN = -0.5  # ~ -39.3%


# ============================================================================
# REPRODUCIBILITY
# ============================================================================


def _set_random_seed() -> None:
    """
    Configure deterministic random seeds.

    The seed controls NumPy and PyTorch initialization.
    """
    np.random.seed(RANDOM_SEED)

    torch.manual_seed(RANDOM_SEED)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(RANDOM_SEED)


# ============================================================================
# DEVICE
# ============================================================================


def _get_device() -> torch.device:
    """
    Select CUDA when available, otherwise CPU.
    """
    if torch.cuda.is_available():
        return torch.device("cuda")

    return torch.device("cpu")


# ============================================================================
# NETWORK
# ============================================================================


class _LstmNet(nn.Module):
    """
    Small LSTM regression network for return forecasting.

    Input shape:
        [batch, sequence_length, 1]

    Output shape:
        [batch, 1]
    """

    def __init__(
        self,
        hidden_size: int = DEFAULT_HIDDEN_SIZE,
        num_layers: int = DEFAULT_NUM_LAYERS,
    ) -> None:
        super().__init__()

        self.lstm = nn.LSTM(
            input_size=1,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=(0.0 if num_layers == 1 else 0.1),
        )

        self.head = nn.Linear(
            hidden_size,
            1,
        )

    def forward(
        self,
        x: torch.Tensor,
    ) -> torch.Tensor:
        output, _ = self.lstm(x)
        last_step = output[:, -1, :]
        return self.head(last_step)


# ============================================================================
# TRAIN RESULT
# ============================================================================


@dataclass(frozen=True, slots=True)
class LstmTrainResult:
    """
    Result returned by LSTM training.
    """

    metrics: RegressionMetrics
    artifact_path: str
    return_mean: float
    return_std: float
    training_windows: int
    validation_windows: int
    epochs_completed: int
    device: str
    target_type: str = TARGET_TYPE

    # Backward-compatible aliases for callers that inspect price_mean/price_std
    @property
    def price_mean(self) -> float:
        return self.return_mean

    @property
    def price_std(self) -> float:
        return self.return_std


# ============================================================================
# MODEL
# ============================================================================


class LstmModel:
    """
    Production-oriented wrapper around the return-based LSTM network.

    The wrapper owns:
        - log-return target calculation: r_t = ln(P_t / P_{t-1})
        - return normalization (z-score on training returns)
        - window creation
        - training with early stopping
        - chronological validation
        - recursive multi-step price inference anchored to latest market price:
            P_{t+1} = P_t * exp(r_{t+1})
        - persistence with target-type schema enforcement
        - device management
    """

    def __init__(
        self,
        hidden_size: int = DEFAULT_HIDDEN_SIZE,
        num_layers: int = DEFAULT_NUM_LAYERS,
    ) -> None:
        if not isinstance(hidden_size, int):
            raise TypeError("hidden_size must be an integer.")

        if hidden_size <= 0:
            raise ValueError("hidden_size must be greater than zero.")

        if not isinstance(num_layers, int):
            raise TypeError("num_layers must be an integer.")

        if num_layers <= 0:
            raise ValueError("num_layers must be greater than zero.")

        self._hidden_size = hidden_size
        self._num_layers = num_layers

        self._net = _LstmNet(
            hidden_size=hidden_size,
            num_layers=num_layers,
        )

        self._device = _get_device()
        self._net.to(self._device)

        self._return_mean = 0.0
        self._return_std = 1.0
        self._is_fitted = False

    # ========================================================================
    # HISTORY REQUIREMENT
    # ========================================================================

    @staticmethod
    def has_sufficient_history(
        n_rows: int,
    ) -> bool:
        """
        Return whether enough observations are available for training.
        """
        return n_rows >= MINIMUM_HISTORY_DAYS

    # ========================================================================
    # INPUT VALIDATION
    # ========================================================================

    @staticmethod
    def _validate_prices(
        close_prices: npt.NDArray[np.float64],
    ) -> npt.NDArray[np.float64]:
        """
        Validate closing-price input.
        """
        prices = np.asarray(
            close_prices,
            dtype=np.float64,
        )

        if prices.ndim != 1:
            raise ValueError("close_prices must be a one-dimensional array.")

        if len(prices) == 0:
            raise ValueError("close_prices cannot be empty.")

        if not np.isfinite(prices).all():
            raise ValueError("close_prices contains NaN or infinite values.")

        if (prices <= 0).any():
            raise ValueError("close_prices must contain strictly positive prices.")

        return prices

    # ========================================================================
    # LOG RETURNS & PRICE RECONSTRUCTION
    # ========================================================================

    @staticmethod
    def calculate_log_returns(
        prices: npt.NDArray[np.float64],
    ) -> npt.NDArray[np.float64]:
        """
        Calculate log returns from a price series:
            r_t = ln(P_t / P_{t-1})
        """
        validated_prices = LstmModel._validate_prices(prices)

        if len(validated_prices) < 2:
            raise ValueError("Calculating log returns requires at least 2 prices.")

        log_prices = np.log(validated_prices)
        returns = np.diff(log_prices)

        if not np.isfinite(returns).all():
            raise ValueError("Log-return calculation produced non-finite values.")

        return np.asarray(returns, dtype=np.float64)

    @staticmethod
    def reconstruct_price(
        current_price: float,
        log_return: float,
    ) -> float:
        """
        Reconstruct next price from current price and log return:
            P_{t+1} = P_t * exp(r_{t+1})
        """
        if not np.isfinite(current_price) or current_price <= 0:
            raise ValueError("current_price must be strictly positive and finite.")

        if not np.isfinite(log_return):
            raise ValueError("log_return must be finite.")

        safe_return = float(np.clip(log_return, -5.0, 5.0))
        predicted_price = float(current_price * np.exp(safe_return))

        if not np.isfinite(predicted_price) or predicted_price <= 0:
            raise ValueError("Price reconstruction produced an invalid price.")

        return predicted_price

    # ========================================================================
    # WINDOW CREATION
    # ========================================================================

    @staticmethod
    def _build_windows(
        series: npt.NDArray[np.float64],
    ) -> tuple[
        npt.NDArray[np.float64],
        npt.NDArray[np.float64],
    ]:
        """
        Convert a normalized return series into supervised LSTM sequences.

        For every time t:
            X = series[t-60:t]
            y = series[t]
        """
        if len(series) <= LOOKBACK_WINDOW:
            raise ValueError(
                "Not enough observations to construct an LSTM training window."
            )

        x_windows: list[npt.NDArray[np.float64]] = []
        y_targets: list[float] = []

        for index in range(
            LOOKBACK_WINDOW,
            len(series),
        ):
            x_windows.append(
                series[index - LOOKBACK_WINDOW : index]
            )
            y_targets.append(
                float(series[index])
            )

        return (
            np.asarray(x_windows, dtype=np.float64),
            np.asarray(y_targets, dtype=np.float64),
        )

    # ========================================================================
    # NORMALIZATION
    # ========================================================================

    @staticmethod
    def _fit_normalization(
        training_returns: npt.NDArray[np.float64],
    ) -> tuple[float, float]:
        """
        Fit normalization ONLY on the training portion.

        Validation observations are never used to calculate mean/std.
        """
        mean = float(np.mean(training_returns))
        std = float(np.std(training_returns))

        if not np.isfinite(mean):
            raise ValueError("Unable to calculate a finite return mean.")

        if not np.isfinite(std) or std <= 1e-12:
            std = 1.0

        return mean, std

    @staticmethod
    def _normalize(
        series: npt.NDArray[np.float64],
        mean: float,
        std: float,
    ) -> npt.NDArray[np.float64]:
        if not np.isfinite(mean):
            raise ValueError("Normalization mean must be finite.")

        if not np.isfinite(std) or std <= 0:
            raise ValueError("Normalization standard deviation must be positive.")

        return (series - mean) / std

    @staticmethod
    def _denormalize(
        series: npt.NDArray[np.float64],
        mean: float,
        std: float,
    ) -> npt.NDArray[np.float64]:
        return (series * std) + mean

    # ========================================================================
    # PROPERTIES
    # ========================================================================

    @property
    def target_type(self) -> str:
        """Return the target representation type."""
        return TARGET_TYPE

    @property
    def return_mean(self) -> float:
        """Mean of training log returns."""
        return self._return_mean

    @property
    def return_std(self) -> float:
        """Standard deviation of training log returns."""
        return self._return_std

    @property
    def price_mean(self) -> float:
        """Alias for backward compatibility."""
        return self._return_mean

    @property
    def price_std(self) -> float:
        """Alias for backward compatibility."""
        return self._return_std

    @property
    def is_fitted(self) -> bool:
        """Return whether the model has been trained or loaded."""
        return self._is_fitted

    # ========================================================================
    # TRAIN
    # ========================================================================

    def train(
        self,
        close_prices: npt.NDArray[np.float64],
        epochs: int = DEFAULT_EPOCHS,
        learning_rate: float = DEFAULT_LEARNING_RATE,
        validation_ratio: float = DEFAULT_VALIDATION_RATIO,
        patience: int = EARLY_STOPPING_PATIENCE,
    ) -> LstmTrainResult:
        """
        Train the return-based LSTM using chronological validation.

        Log returns are calculated from raw closing prices:
            r_t = ln(P_t / P_{t-1})

        Normalization statistics (mean, std) are calculated ONLY from the
        training portion of log returns to prevent data leakage.
        """
        prices = self._validate_prices(close_prices)

        if len(prices) < MINIMUM_HISTORY_DAYS:
            raise ValueError(
                f"LSTM training requires at least {MINIMUM_HISTORY_DAYS} rows, "
                f"got {len(prices)}."
            )

        if not isinstance(epochs, int):
            raise TypeError("epochs must be an integer.")

        if epochs <= 0:
            raise ValueError("epochs must be greater than zero.")

        if learning_rate <= 0:
            raise ValueError("learning_rate must be greater than zero.")

        if not (0.05 <= validation_ratio < 0.5):
            raise ValueError("validation_ratio must be between 0.05 and 0.49.")

        if not isinstance(patience, int):
            raise TypeError("patience must be an integer.")

        if patience <= 0:
            raise ValueError("patience must be greater than zero.")

        _set_random_seed()

        # --------------------------------------------------------------------
        # COMPUTE LOG RETURNS
        # --------------------------------------------------------------------
        log_returns = self.calculate_log_returns(prices)

        # --------------------------------------------------------------------
        # CHRONOLOGICAL SPLIT ON RETURNS
        # --------------------------------------------------------------------
        split_index = int(len(log_returns) * (1.0 - validation_ratio))

        # We need at least LOOKBACK_WINDOW + MINIMUM_TRAINING_WINDOWS observations
        # in the training section.
        minimum_split_index = LOOKBACK_WINDOW + MINIMUM_TRAINING_WINDOWS

        if split_index < minimum_split_index:
            split_index = minimum_split_index

        # Leave at least one validation return observation.
        split_index = min(split_index, len(log_returns) - 1)

        if split_index <= LOOKBACK_WINDOW:
            raise ValueError(
                "Training portion is too small for the configured LSTM lookback window."
            )

        training_returns = log_returns[:split_index]
        validation_returns = log_returns[split_index:]

        if len(validation_returns) == 0:
            raise ValueError(
                "LSTM training requires at least one validation observation."
            )

        # --------------------------------------------------------------------
        # NORMALIZATION (Fitted ONLY on training returns)
        # --------------------------------------------------------------------
        self._return_mean, self._return_std = self._fit_normalization(
            training_returns
        )

        normalized_training_returns = self._normalize(
            training_returns,
            self._return_mean,
            self._return_std,
        )

        # --------------------------------------------------------------------
        # TRAINING WINDOWS
        # --------------------------------------------------------------------
        x_train, y_train = self._build_windows(normalized_training_returns)

        if len(x_train) < MINIMUM_TRAINING_WINDOWS:
            raise ValueError(
                f"LSTM training produced too few training windows: {len(x_train)}. "
                f"Need at least {MINIMUM_TRAINING_WINDOWS}."
            )

        # --------------------------------------------------------------------
        # VALIDATION WINDOWS
        # Include last 60 training returns as context, strictly without leakage.
        # --------------------------------------------------------------------
        validation_context = np.concatenate(
            [
                training_returns[-LOOKBACK_WINDOW:],
                validation_returns,
            ]
        )

        normalized_validation_context = self._normalize(
            validation_context,
            self._return_mean,
            self._return_std,
        )

        x_val, y_val = self._build_windows(normalized_validation_context)

        if len(x_val) == 0:
            raise ValueError("LSTM validation produced no validation windows.")

        # --------------------------------------------------------------------
        # TENSORS
        # --------------------------------------------------------------------
        x_train_tensor = torch.tensor(
            x_train,
            dtype=torch.float32,
            device=self._device,
        ).unsqueeze(-1)

        y_train_tensor = torch.tensor(
            y_train,
            dtype=torch.float32,
            device=self._device,
        ).unsqueeze(-1)

        x_val_tensor = torch.tensor(
            x_val,
            dtype=torch.float32,
            device=self._device,
        ).unsqueeze(-1)

        y_val_tensor = torch.tensor(
            y_val,
            dtype=torch.float32,
            device=self._device,
        ).unsqueeze(-1)

        # --------------------------------------------------------------------
        # RESET NETWORK & OPTIMIZER
        # --------------------------------------------------------------------
        self._net = _LstmNet(
            hidden_size=self._hidden_size,
            num_layers=self._num_layers,
        ).to(self._device)

        optimizer = torch.optim.Adam(
            self._net.parameters(),
            lr=learning_rate,
        )

        loss_fn = nn.MSELoss()

        # --------------------------------------------------------------------
        # EARLY STOPPING LOOP
        # --------------------------------------------------------------------
        best_validation_loss = float("inf")
        best_state_dict: dict[str, torch.Tensor] | None = None
        epochs_without_improvement = 0
        epochs_completed = 0

        for epoch in range(epochs):
            epochs_completed = epoch + 1

            self._net.train()
            optimizer.zero_grad(set_to_none=True)

            train_predictions = self._net(x_train_tensor)
            train_loss = loss_fn(train_predictions, y_train_tensor)

            train_loss.backward()
            torch.nn.utils.clip_grad_norm_(
                self._net.parameters(),
                max_norm=1.0,
            )
            optimizer.step()

            # Validation
            self._net.eval()
            with torch.no_grad():
                validation_predictions = self._net(x_val_tensor)
                validation_loss = loss_fn(validation_predictions, y_val_tensor)

            validation_loss_value = float(validation_loss.item())

            if validation_loss_value < best_validation_loss:
                best_validation_loss = validation_loss_value
                best_state_dict = {
                    key: value.detach().cpu().clone()
                    for key, value in self._net.state_dict().items()
                }
                epochs_without_improvement = 0
            else:
                epochs_without_improvement += 1

            if epochs_without_improvement >= patience:
                break

        # --------------------------------------------------------------------
        # RESTORE BEST MODEL
        # --------------------------------------------------------------------
        if best_state_dict is None:
            raise RuntimeError(
                "LSTM training failed to produce a valid model checkpoint."
            )

        self._net.load_state_dict(best_state_dict)
        self._net.to(self._device)
        self._net.eval()

        # --------------------------------------------------------------------
        # FINAL VALIDATION METRICS (Price-space evaluation)
        # Reconstruct actual and predicted prices on validation period
        # --------------------------------------------------------------------
        with torch.no_grad():
            val_preds_norm = (
                self._net(x_val_tensor)
                .squeeze(-1)
                .detach()
                .cpu()
                .numpy()
            )

        val_pred_returns = self._denormalize(
            val_preds_norm,
            self._return_mean,
            self._return_std,
        )

        # In validation windows:
        # Each window j corresponds to predicting return log_returns[split_index + j].
        # The base price is prices[split_index + j], and actual price is prices[split_index + j + 1].
        val_count = len(y_val)
        val_base_prices = prices[split_index : split_index + val_count]
        val_actual_prices = prices[split_index + 1 : split_index + 1 + val_count]

        # Reconstruct predicted prices: P_hat = P_base * exp(r_hat)
        safe_val_pred_returns = np.clip(
            val_pred_returns,
            MIN_PREDICTED_LOG_RETURN,
            MAX_PREDICTED_LOG_RETURN,
        )
        val_predicted_prices = val_base_prices * np.exp(safe_val_pred_returns)

        metrics = RegressionMetrics.compute(
            val_actual_prices,
            val_predicted_prices,
        )

        self._is_fitted = True

        return LstmTrainResult(
            metrics=metrics,
            artifact_path="",
            return_mean=self._return_mean,
            return_std=self._return_std,
            training_windows=len(x_train),
            validation_windows=len(x_val),
            epochs_completed=epochs_completed,
            device=str(self._device),
            target_type=TARGET_TYPE,
        )

    # ========================================================================
    # PREDICTION
    # ========================================================================

    def predict_next(
        self,
        recent_close_prices: npt.NDArray[np.float64],
        steps_ahead: int = 1,
    ) -> list[float]:
        """
        Produce recursive multi-step price forecasts using the return-based LSTM.

        Recursive Strategy
        ------------------
        For step k = 1:
            1. Form a 60-observation window of normalized historical log returns:
                   r_t = ln(P_t / P_{t-1})
            2. Run LSTM forward pass to predict next normalized return: hat{z}_{t+1}
            3. Denormalize return: hat{r}_{t+1} = hat{z}_{t+1} * return_std + return_mean
            4. Anchor next price to current actual price:
                   P_{t+1} = current_price * exp(hat{r}_{t+1})

        For subsequent steps k > 1:
            5. Shift the return window by appending hat{z}_{t+k-1} and dropping the oldest.
            6. Run LSTM forward pass to predict next normalized return hat{z}_{t+k}.
            7. Denormalize and recursively update price:
                   P_{t+k} = P_{t+k-1} * exp(hat{r}_{t+k})
        """
        if not self._is_fitted:
            raise RuntimeError(
                "LstmModel must be trained or loaded before predict_next()."
            )

        if not isinstance(steps_ahead, int):
            raise TypeError("steps_ahead must be an integer.")

        if steps_ahead <= 0:
            raise ValueError("steps_ahead must be greater than zero.")

        prices = self._validate_prices(recent_close_prices)

        if len(prices) < LOOKBACK_WINDOW:
            raise ValueError(
                f"predict_next requires at least {LOOKBACK_WINDOW} recent prices, "
                f"got {len(prices)}."
            )

        current_price = float(prices[-1])

        # Compute log returns
        raw_returns = self.calculate_log_returns(prices)

        # We require a window of exactly LOOKBACK_WINDOW normalized log returns.
        if len(raw_returns) >= LOOKBACK_WINDOW:
            returns_window = raw_returns[-LOOKBACK_WINDOW:]
        else:
            # If exactly LOOKBACK_WINDOW prices were provided, there are LOOKBACK_WINDOW - 1 returns.
            # Pad the single oldest boundary element with 0.0 (neutral return 60 days ago).
            returns_window = np.pad(
                raw_returns,
                (LOOKBACK_WINDOW - len(raw_returns), 0),
                constant_values=0.0,
            )

        # Normalize returns using training statistics
        normalized_window = self._normalize(
            returns_window,
            self._return_mean,
            self._return_std,
        )

        window = list(normalized_window.astype(np.float64))

        self._net.eval()
        predictions: list[float] = []
        running_price = current_price

        with torch.no_grad():
            for _ in range(steps_ahead):
                x = torch.tensor(
                    [window],
                    dtype=torch.float32,
                    device=self._device,
                ).unsqueeze(-1)

                next_normalized = float(self._net(x).item())

                if not np.isfinite(next_normalized):
                    raise RuntimeError(
                        "LSTM produced a non-finite normalized prediction."
                    )

                # Denormalize predicted return
                pred_log_return = (
                    next_normalized * self._return_std + self._return_mean
                )

                # Clamp return for numerical safety against extreme model outputs
                pred_log_return = float(
                    np.clip(
                        pred_log_return,
                        MIN_PREDICTED_LOG_RETURN,
                        MAX_PREDICTED_LOG_RETURN,
                    )
                )

                # Reconstruct price: P_{t+k} = P_{t+k-1} * exp(hat{r}_{t+k})
                next_price = running_price * np.exp(pred_log_return)

                if not np.isfinite(next_price) or next_price <= 0:
                    raise RuntimeError(
                        "LSTM produced a non-finite or non-positive price prediction."
                    )

                predictions.append(float(next_price))

                # Update recursive state:
                # 1. Update return sequence with newly predicted normalized return
                window = window[1:] + [next_normalized]
                # 2. Update price anchor for next step
                running_price = float(next_price)

        return predictions

    # ========================================================================
    # SAVE
    # ========================================================================

    def save(
        self,
        path: str | Path,
    ) -> None:
        """
        Persist the trained return-based LSTM artifact.
        """
        if not self._is_fitted:
            raise RuntimeError("train() must be called before save().")

        artifact_path = Path(path)
        artifact_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        checkpoint = {
            "artifact_version": 2,
            "model_type": "lstm",
            "target_type": TARGET_TYPE,
            "state_dict": {
                key: value.detach().cpu()
                for key, value in self._net.state_dict().items()
            },
            "return_mean": self._return_mean,
            "return_std": self._return_std,
            "hidden_size": self._hidden_size,
            "num_layers": self._num_layers,
            "lookback_window": LOOKBACK_WINDOW,
            "random_seed": RANDOM_SEED,
        }

        torch.save(
            checkpoint,
            artifact_path,
        )

    # ========================================================================
    # LOAD
    # ========================================================================

    @classmethod
    def load(
        cls,
        path: str | Path,
    ) -> LstmModel:
        """
        Load a previously trained return-based LSTM artifact.

        Rejects legacy price-level checkpoints.
        """
        artifact_path = Path(path)

        if not artifact_path.exists():
            raise FileNotFoundError(
                f"LSTM artifact does not exist: {artifact_path}"
            )

        if not artifact_path.is_file():
            raise ValueError(
                f"LSTM artifact path is not a file: {artifact_path}"
            )

        checkpoint = torch.load(
            artifact_path,
            map_location="cpu",
            weights_only=False,
        )

        if not isinstance(checkpoint, dict):
            raise ValueError("Invalid LSTM artifact format.")

        if checkpoint.get("model_type") != "lstm":
            raise ValueError("Artifact is not an LSTM model.")

        # Schema & target-type compatibility check
        target_type = checkpoint.get("target_type")
        if target_type != TARGET_TYPE:
            raise ValueError(
                f"Incompatible LSTM artifact target_type: {target_type!r}. "
                f"The current implementation requires {TARGET_TYPE!r}. "
                "Legacy 'price_level' checkpoints cannot be loaded and must be retrained."
            )

        artifact_lookback = checkpoint.get("lookback_window")
        if artifact_lookback != LOOKBACK_WINDOW:
            raise ValueError(
                f"LSTM artifact lookback window {artifact_lookback} does not match "
                f"runtime configuration {LOOKBACK_WINDOW}."
            )

        if "hidden_size" not in checkpoint:
            raise ValueError("LSTM artifact is missing hidden_size.")

        if "num_layers" not in checkpoint:
            raise ValueError("LSTM artifact is missing num_layers.")

        if "state_dict" not in checkpoint:
            raise ValueError("LSTM artifact is missing state_dict.")

        if "return_mean" not in checkpoint:
            raise ValueError("LSTM artifact is missing return_mean.")

        if "return_std" not in checkpoint:
            raise ValueError("LSTM artifact is missing return_std.")

        model = cls(
            hidden_size=int(checkpoint["hidden_size"]),
            num_layers=int(checkpoint["num_layers"]),
        )

        model._return_mean = float(checkpoint["return_mean"])
        model._return_std = float(checkpoint["return_std"])

        if not np.isfinite(model._return_mean):
            raise ValueError("Invalid LSTM return mean.")

        if not np.isfinite(model._return_std) or model._return_std <= 0:
            raise ValueError("Invalid LSTM return standard deviation.")

        state_dict = checkpoint["state_dict"]
        if not isinstance(state_dict, dict):
            raise ValueError("Invalid LSTM state_dict.")

        try:
            model._net.load_state_dict(state_dict)
        except RuntimeError as exc:
            raise ValueError(
                "LSTM artifact weights do not match the stored architecture."
            ) from exc

        model._net.to(model._device)
        model._net.eval()
        model._is_fitted = True

        return model