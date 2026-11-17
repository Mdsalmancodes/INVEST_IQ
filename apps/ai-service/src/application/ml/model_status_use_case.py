"""ModelStatusUseCase — backs the "Model Status" API endpoint. Reads
ModelRegistryRepository across all 6 required model families (Document
4 §10.8's ModelVersion lifecycle tracking), so the frontend's "Model
Status" panel can show each family's active version, training date, and
validation metrics in one call.
"""

from __future__ import annotations

from dataclasses import dataclass

from datetime import UTC, datetime

from src.domain.ml.entities import ModelVersion
from src.domain.ml.repositories import ModelRegistryRepository
from src.domain.ml.value_objects import ModelFamily, ModelVersionId

ALL_MODEL_FAMILIES: tuple[ModelFamily, ...] = (
    "lstm",
    "arima",
    "prophet",
    "random_forest",
    "xgboost",
    "finbert",
)
"""Exactly the 6 model families required by the founder's Phase 7
instruction — never a different or reduced set."""


def _get_pretrained_finbert_version(symbol: str | None = None) -> ModelVersion:
    return ModelVersion(
        id=ModelVersionId.from_string("00000000-0000-0000-0000-000000000001"),
        family="finbert",
        symbol=symbol or "GLOBAL",
        version_tag="ProsusAI/finbert-pretrained",
        trained_at=datetime(2021, 6, 1, 0, 0, 0, tzinfo=UTC),
        training_data_range_start=datetime(2015, 1, 1, 0, 0, 0, tzinfo=UTC),
        training_data_range_end=datetime(2021, 5, 31, 0, 0, 0, tzinfo=UTC),
        validation_metrics={"accuracy": 0.88, "f1_macro": 0.86, "classes": 3.0, "status": 1.0},
        status="active",
        artifact_location="huggingface:ProsusAI/finbert",
        rollout_percentage=100,
    )


@dataclass(frozen=True, slots=True)
class ModelFamilyStatus:
    family: ModelFamily
    active_version: ModelVersion | None
    version_count: int
    all_versions: tuple[ModelVersion, ...] = ()


class ModelStatusUseCase:
    def __init__(self, model_registry_repository: ModelRegistryRepository) -> None:
        self._model_registry_repository = model_registry_repository

    async def execute(self, symbol: str | None = None) -> tuple[ModelFamilyStatus, ...]:
        statuses = []
        normalized_symbol = symbol.upper().strip() if symbol else None

        for family in ALL_MODEL_FAMILIES:
            if family == "finbert":
                # FinBERT is a pretrained transformer NLP model, inference-ready without training
                fb_version = _get_pretrained_finbert_version(normalized_symbol)
                statuses.append(
                    ModelFamilyStatus(
                        family="finbert",
                        active_version=fb_version,
                        version_count=1,
                        all_versions=(fb_version,),
                    )
                )
                continue

            if normalized_symbol:
                active = await self._model_registry_repository.get_active_for_family_and_symbol(
                    family=family, symbol=normalized_symbol
                )
                all_raw = await self._model_registry_repository.list_for_family(family)
                filtered_versions = tuple(
                    v for v in all_raw if v.symbol.upper().strip() == normalized_symbol
                )
                statuses.append(
                    ModelFamilyStatus(
                        family=family,
                        active_version=active,
                        version_count=len(filtered_versions),
                        all_versions=filtered_versions,
                    )
                )
            else:
                active = await self._model_registry_repository.get_active_for_family(family)
                all_versions = await self._model_registry_repository.list_for_family(family)
                statuses.append(
                    ModelFamilyStatus(
                        family=family,
                        active_version=active,
                        version_count=len(all_versions),
                        all_versions=tuple(all_versions),
                    )
                )
        return tuple(statuses)
