"""
Evaluation metrics and visualization for IDS models.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import List, Optional, Dict
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    roc_auc_score,
    roc_curve,
    precision_recall_curve,
    f1_score,
    accuracy_score,
)

from src.utils.config import FIGURES_DIR, RESULTS_DIR, ATTACK_LABELS
from src.utils.logger import get_logger

logger = get_logger("evaluation.metrics")
sns.set_theme(style="darkgrid", palette="husl")


# ==================================================================
# Core Metrics
# ==================================================================

def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_prob: Optional[np.ndarray] = None) -> Dict:
    """
    Compute full IDS evaluation metrics.

    Returns dict with: accuracy, f1_macro, f1_weighted,
                       detection_rate (recall), fpr, auc_roc (if y_prob given)
    """
    n_classes = len(np.unique(y_true))

    tp = np.sum((y_pred != 0) & (y_true != 0))   # Correctly detected attacks
    fn = np.sum((y_pred == 0) & (y_true != 0))   # Missed attacks
    fp = np.sum((y_pred != 0) & (y_true == 0))   # False alarms
    tn = np.sum((y_pred == 0) & (y_true == 0))   # Correctly identified normal

    detection_rate = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0

    metrics = {
        "accuracy": accuracy_score(y_true, y_pred),
        "f1_macro": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "f1_weighted": f1_score(y_true, y_pred, average="weighted", zero_division=0),
        "detection_rate": detection_rate,
        "false_positive_rate": fpr,
        "true_positives": int(tp),
        "false_negatives": int(fn),
        "false_positives": int(fp),
        "true_negatives": int(tn),
    }

    if y_prob is not None and n_classes == 2:
        metrics["auc_roc"] = roc_auc_score(y_true, y_prob[:, 1])
    elif y_prob is not None and n_classes > 2:
        try:
            metrics["auc_roc"] = roc_auc_score(y_true, y_prob, multi_class="ovr", average="macro")
        except Exception:
            metrics["auc_roc"] = None

    for k, v in metrics.items():
        if isinstance(v, float):
            logger.info(f"  {k}: {v:.4f}")
        else:
            logger.info(f"  {k}: {v}")

    return metrics


def print_classification_report(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    label_names: Optional[List[str]] = None,
):
    report = classification_report(
        y_true, y_pred,
        target_names=label_names,
        zero_division=0,
    )
    logger.info(f"\n{report}")
    return report


# ==================================================================
# Visualization
# ==================================================================

def plot_confusion_matrix(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    label_names: Optional[List[str]] = None,
    model_name: str = "model",
    save: bool = True,
) -> plt.Figure:
    cm = confusion_matrix(y_true, y_pred)
    cm_pct = cm.astype(float) / cm.sum(axis=1, keepdims=True) * 100

    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(
        cm_pct,
        annot=True, fmt=".1f", cmap="Blues",
        xticklabels=label_names or list(range(cm.shape[1])),
        yticklabels=label_names or list(range(cm.shape[0])),
        ax=ax,
    )
    ax.set_title(f"Confusion Matrix — {model_name} (%)", fontsize=14, fontweight="bold")
    ax.set_ylabel("True Label")
    ax.set_xlabel("Predicted Label")
    plt.tight_layout()

    if save:
        path = FIGURES_DIR / f"confusion_matrix_{model_name}.png"
        fig.savefig(path, dpi=150)
        logger.info(f"Saved confusion matrix → {path}")

    return fig


def plot_roc_curves(
    models_results: Dict[str, Tuple[np.ndarray, np.ndarray]],
    save: bool = True,
) -> plt.Figure:
    """
    models_results: { "ModelName": (y_true, y_score) }
    y_score: probability of positive class (binary only)
    """
    fig, ax = plt.subplots(figsize=(8, 6))

    for model_name, (y_true, y_score) in models_results.items():
        fpr, tpr, _ = roc_curve(y_true, y_score)
        auc = roc_auc_score(y_true, y_score)
        ax.plot(fpr, tpr, lw=2, label=f"{model_name} (AUC={auc:.3f})")

    ax.plot([0, 1], [0, 1], "k--", lw=1)
    ax.set_xlim([0, 1])
    ax.set_ylim([0, 1.02])
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate (Detection Rate)")
    ax.set_title("ROC Curves — Model Comparison", fontsize=14, fontweight="bold")
    ax.legend(loc="lower right")
    plt.tight_layout()

    if save:
        path = FIGURES_DIR / "roc_curves_comparison.png"
        fig.savefig(path, dpi=150)
        logger.info(f"Saved ROC curves → {path}")

    return fig


def plot_metrics_comparison(
    results: Dict[str, Dict],
    metrics: List[str] = ["f1_macro", "detection_rate", "false_positive_rate", "accuracy"],
    save: bool = True,
) -> plt.Figure:
    """Bar chart comparing evaluation metrics across models."""
    df = pd.DataFrame(results).T[metrics]

    fig, ax = plt.subplots(figsize=(12, 6))
    x = np.arange(len(df.index))
    width = 0.8 / len(metrics)

    for i, metric in enumerate(metrics):
        bars = ax.bar(x + i * width, df[metric], width, label=metric)

    ax.set_xticks(x + width * (len(metrics) - 1) / 2)
    ax.set_xticklabels(df.index, rotation=15, ha="right")
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Score")
    ax.set_title("Model Comparison — IDS Metrics", fontsize=14, fontweight="bold")
    ax.legend()
    plt.tight_layout()

    if save:
        path = FIGURES_DIR / "metrics_comparison.png"
        fig.savefig(path, dpi=150)
        logger.info(f"Saved metrics comparison → {path}")

    return fig


def save_results_csv(results: Dict[str, Dict], filename: str = "results.csv"):
    df = pd.DataFrame(results).T
    path = RESULTS_DIR / filename
    df.to_csv(path)
    logger.info(f"Results saved → {path}")
    return df
