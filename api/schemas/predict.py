"""Pydantic schemas for prediction API."""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class PredictRequest(BaseModel):
    features: List[float] = Field(..., description="Feature vector (preprocessed)")
    model_name: str = Field("random_forest", description="Model to use for inference")

    model_config = {
        "json_schema_extra": {
            "example": {
                "features": [0.1, 0.5, -0.2, 1.3, 0.0, 0.8],
                "model_name": "random_forest",
            }
        }
    }


class PredictResponse(BaseModel):
    label: str
    label_id: int
    severity: str                         # INFO | MEDIUM | HIGH | CRITICAL
    confidence: Optional[float] = None
    probabilities: Optional[List[float]] = None
    latency_ms: float
    model_used: str


class BatchPredictRequest(BaseModel):
    samples: List[List[float]] = Field(..., description="List of feature vectors")
    model_name: str = Field("random_forest")


class BatchResultItem(BaseModel):
    label: str
    label_id: int
    severity: str
    confidence: Optional[float] = None


class BatchPredictResponse(BaseModel):
    results: List[BatchResultItem]
    total: int
    attack_count: int
    latency_ms: float
