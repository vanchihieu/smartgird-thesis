"""
Prediction endpoints — real-time and batch inference.
"""
import time
import numpy as np
import joblib
import torch
from fastapi import APIRouter, HTTPException
from pathlib import Path

from api.schemas.predict import PredictRequest, PredictResponse, BatchPredictRequest, BatchPredictResponse
from src.utils.config import MODELS_DIR, ATTACK_LABELS, SEVERITY_MAP
from src.utils.logger import get_logger

router = APIRouter()
logger = get_logger("api.predict")

# --- Load models at startup (cached in module scope) ---
_models = {}

def _load_model(name: str):
    if name not in _models:
        path = MODELS_DIR / f"{name}.joblib"
        if not path.exists():
            raise FileNotFoundError(f"Model {name} not found at {path}")
        _models[name] = joblib.load(path)
        logger.info(f"Loaded model: {name}")
    return _models[name]


@router.post("/predict", response_model=PredictResponse)
def predict_single(request: PredictRequest):
    """
    Real-time intrusion detection for a single network sample.
    """
    t0 = time.perf_counter()
    try:
        model = _load_model(request.model_name)
        X = np.array(request.features, dtype=np.float32).reshape(1, -1)
        pred = int(model.predict(X)[0])
        proba = model.predict_proba(X)[0].tolist() if hasattr(model, "predict_proba") else None
        latency_ms = (time.perf_counter() - t0) * 1000

        label = ATTACK_LABELS.get(pred, "UNKNOWN")
        severity = SEVERITY_MAP.get(label, "MEDIUM")

        return PredictResponse(
            label=label,
            label_id=pred,
            confidence=max(proba) if proba else None,
            probabilities=proba,
            severity=severity,
            latency_ms=round(latency_ms, 2),
            model_used=request.model_name,
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict/batch", response_model=BatchPredictResponse)
def predict_batch(request: BatchPredictRequest):
    """
    Batch prediction for multiple samples.
    """
    t0 = time.perf_counter()
    try:
        model = _load_model(request.model_name)
        X = np.array(request.samples, dtype=np.float32)
        preds = model.predict(X).tolist()
        probas = model.predict_proba(X).tolist() if hasattr(model, "predict_proba") else None
        latency_ms = (time.perf_counter() - t0) * 1000

        results = []
        for i, pred in enumerate(preds):
            label = ATTACK_LABELS.get(int(pred), "UNKNOWN")
            results.append({
                "label": label,
                "label_id": int(pred),
                "severity": SEVERITY_MAP.get(label, "MEDIUM"),
                "confidence": max(probas[i]) if probas else None,
            })

        attack_count = sum(1 for r in results if r["label"] != "NORMAL")
        return BatchPredictResponse(
            results=results,
            total=len(preds),
            attack_count=attack_count,
            latency_ms=round(latency_ms, 2),
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/model/status")
def model_status():
    """List available trained models."""
    available = [p.stem for p in MODELS_DIR.glob("*.joblib")]
    return {"available_models": available, "loaded_in_memory": list(_models.keys())}
