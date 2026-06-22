from pydantic import BaseModel, field_validator
from typing import List, Optional
from app.core.constants import SUPPORTED_MODELS


class ModelTrainingRequest(BaseModel):
    dataset_id: str
    target_column: str
    model_type: str = "random_forest"
    sensitive_columns: List[str] = []
    test_size: float = 0.2

    @field_validator("model_type")
    @classmethod
    def validate_model_type(cls, v: str) -> str:
        if v not in SUPPORTED_MODELS:
            raise ValueError(f"model_type must be one of {SUPPORTED_MODELS}")
        return v

    @field_validator("test_size")
    @classmethod
    def validate_test_size(cls, v: float) -> float:
        if not 0.1 <= v <= 0.5:
            raise ValueError("test_size must be between 0.1 and 0.5")
        return v


class PerformanceMetrics(BaseModel):
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    roc_auc: float
    confusion_matrix: dict


class ModelTrainingResponse(BaseModel):
    model_run_id: str
    model_type: str
    status: str
    metrics: PerformanceMetrics

    class Config:
        from_attributes = True
