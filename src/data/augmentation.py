"""
Data augmentation for imbalanced attack datasets.
Techniques: SMOTE, ADASYN, and TimeGAN-inspired augmentation.
"""
import numpy as np
import pandas as pd
from typing import Tuple

from imblearn.over_sampling import SMOTE, ADASYN, BorderlineSMOTE
from imblearn.combine import SMOTETomek
from imblearn.under_sampling import RandomUnderSampler

from src.utils.config import RANDOM_SEED
from src.utils.logger import get_logger

logger = get_logger("data.augmentation")


class Augmenter:
    """
    Handles class imbalance for attack detection datasets.

    In Smart Grid datasets, normal traffic >> attack traffic.
    We need to balance classes to prevent model bias toward NORMAL.
    """

    STRATEGIES = ["smote", "adasyn", "borderline_smote", "smotetomek", "undersample"]

    def __init__(self, strategy: str = "smote", sampling_ratio: float = 0.5):
        """
        Args:
            strategy: Oversampling strategy.
            sampling_ratio: Target ratio of minority:majority after resampling.
        """
        if strategy not in self.STRATEGIES:
            raise ValueError(f"strategy must be one of {self.STRATEGIES}")
        self.strategy = strategy
        self.sampling_ratio = sampling_ratio

    def fit_resample(
        self, X: np.ndarray, y: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Apply resampling and return balanced (X, y)."""
        before = dict(zip(*np.unique(y, return_counts=True)))
        logger.info(f"Before augmentation: {before}")

        sampler = self._get_sampler()
        X_res, y_res = sampler.fit_resample(X, y)

        after = dict(zip(*np.unique(y_res, return_counts=True)))
        logger.info(f"After augmentation ({self.strategy}): {after}")

        return X_res, y_res

    def _get_sampler(self):
        kwargs = {"random_state": RANDOM_SEED}
        if self.strategy == "smote":
            return SMOTE(**kwargs)
        elif self.strategy == "adasyn":
            return ADASYN(**kwargs)
        elif self.strategy == "borderline_smote":
            return BorderlineSMOTE(**kwargs)
        elif self.strategy == "smotetomek":
            return SMOTETomek(**kwargs)
        elif self.strategy == "undersample":
            return RandomUnderSampler(**kwargs)
        raise ValueError(f"Unknown strategy: {self.strategy}")


def add_gaussian_noise(
    X: np.ndarray, noise_std: float = 0.01, seed: int = RANDOM_SEED
) -> np.ndarray:
    """Add small Gaussian noise to augment time-series features."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, noise_std, X.shape)
    return (X + noise).astype(np.float32)


def window_slice(
    X: np.ndarray, y: np.ndarray, window_size: int, step: int = 1
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Create sliding window sequences from time-series data.
    Used to prepare inputs for LSTM models.

    Returns:
        X_windows: shape (n_windows, window_size, n_features)
        y_windows: shape (n_windows,) — label of the last timestep
    """
    n_samples, n_features = X.shape
    windows, labels = [], []

    for i in range(0, n_samples - window_size + 1, step):
        windows.append(X[i : i + window_size])
        labels.append(y[i + window_size - 1])

    return np.array(windows, dtype=np.float32), np.array(labels, dtype=np.int32)
