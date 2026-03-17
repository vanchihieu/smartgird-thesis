"""
Classical ML models: Random Forest, XGBoost, Isolation Forest, SVM.
Each model wraps sklearn/xgboost with save/load and MLflow logging.
"""
import numpy as np
import joblib
from pathlib import Path
from typing import Optional

import mlflow
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.svm import SVC
from xgboost import XGBClassifier
from sklearn.metrics import classification_report

from src.utils.config import MODELS_DIR, MLFLOW_TRACKING_URI, MLFLOW_EXPERIMENT, RANDOM_SEED
from src.utils.logger import get_logger

logger = get_logger("models.classical")

mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)


def _save_model(model, name: str) -> Path:
    path = MODELS_DIR / f"{name}.joblib"
    joblib.dump(model, path)
    logger.info(f"Model saved → {path}")
    return path


def _load_model(name: str):
    path = MODELS_DIR / f"{name}.joblib"
    if not path.exists():
        raise FileNotFoundError(f"Model not found: {path}")
    return joblib.load(path)


# ------------------------------------------------------------------
# Random Forest
# ------------------------------------------------------------------

def train_random_forest(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    n_estimators: int = 200,
    max_depth: Optional[int] = None,
    class_weight: str = "balanced",
    experiment_name: str = MLFLOW_EXPERIMENT,
):
    mlflow.set_experiment(experiment_name)
    with mlflow.start_run(run_name="random_forest"):
        params = dict(
            n_estimators=n_estimators,
            max_depth=max_depth,
            class_weight=class_weight,
            random_state=RANDOM_SEED,
            n_jobs=-1,
        )
        mlflow.log_params(params)

        model = RandomForestClassifier(**params)
        model.fit(X_train, y_train)

        val_score = model.score(X_val, y_val)
        mlflow.log_metric("val_accuracy", val_score)
        logger.info(f"[RandomForest] val_accuracy={val_score:.4f}")

        _save_model(model, "random_forest")
        mlflow.sklearn.log_model(model, "random_forest_model")

    return model


def predict_random_forest(X: np.ndarray):
    model = _load_model("random_forest")
    preds = model.predict(X)
    proba = model.predict_proba(X)
    return preds, proba


# ------------------------------------------------------------------
# XGBoost
# ------------------------------------------------------------------

def train_xgboost(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    n_estimators: int = 300,
    max_depth: int = 6,
    learning_rate: float = 0.1,
    experiment_name: str = MLFLOW_EXPERIMENT,
):
    mlflow.set_experiment(experiment_name)
    with mlflow.start_run(run_name="xgboost"):
        n_classes = len(np.unique(y_train))
        params = dict(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            objective="multi:softmax" if n_classes > 2 else "binary:logistic",
            num_class=n_classes if n_classes > 2 else None,
            use_label_encoder=False,
            eval_metric="mlogloss" if n_classes > 2 else "logloss",
            random_state=RANDOM_SEED,
            n_jobs=-1,
        )
        mlflow.log_params({k: v for k, v in params.items() if v is not None})

        model = XGBClassifier(**{k: v for k, v in params.items() if v is not None})
        model.fit(
            X_train, y_train,
            eval_set=[(X_val, y_val)],
            verbose=False,
        )

        val_score = model.score(X_val, y_val)
        mlflow.log_metric("val_accuracy", val_score)
        logger.info(f"[XGBoost] val_accuracy={val_score:.4f}")

        _save_model(model, "xgboost")

    return model


# ------------------------------------------------------------------
# Isolation Forest (anomaly detection — unsupervised)
# ------------------------------------------------------------------

def train_isolation_forest(
    X_train: np.ndarray,
    contamination: float = 0.05,
    experiment_name: str = MLFLOW_EXPERIMENT,
):
    """
    Train Isolation Forest on normal traffic only.
    contamination = expected fraction of anomalies.
    """
    mlflow.set_experiment(experiment_name)
    with mlflow.start_run(run_name="isolation_forest"):
        params = dict(
            n_estimators=200,
            contamination=contamination,
            random_state=RANDOM_SEED,
            n_jobs=-1,
        )
        mlflow.log_params(params)

        model = IsolationForest(**params)
        model.fit(X_train)

        _save_model(model, "isolation_forest")
        logger.info("[IsolationForest] Training complete")

    return model


def predict_isolation_forest(X: np.ndarray) -> np.ndarray:
    """Returns 1 (normal) or -1 (anomaly)."""
    model = _load_model("isolation_forest")
    return model.predict(X)


# ------------------------------------------------------------------
# SVM
# ------------------------------------------------------------------

def train_svm(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    C: float = 1.0,
    kernel: str = "rbf",
    experiment_name: str = MLFLOW_EXPERIMENT,
):
    mlflow.set_experiment(experiment_name)
    with mlflow.start_run(run_name="svm"):
        params = dict(C=C, kernel=kernel, probability=True, class_weight="balanced")
        mlflow.log_params(params)

        model = SVC(**params)
        model.fit(X_train, y_train)

        val_score = model.score(X_val, y_val)
        mlflow.log_metric("val_accuracy", val_score)
        logger.info(f"[SVM] val_accuracy={val_score:.4f}")

        _save_model(model, "svm")

    return model
