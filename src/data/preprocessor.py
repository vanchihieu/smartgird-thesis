"""
Feature engineering and preprocessing pipeline for Smart Grid datasets.
"""
import numpy as np
import pandas as pd
from typing import Tuple, List, Optional
from sklearn.preprocessing import StandardScaler, LabelEncoder, MinMaxScaler
from sklearn.model_selection import train_test_split

from src.utils.config import RANDOM_SEED, TEST_SIZE, VAL_SIZE, LABEL_TO_ID
from src.utils.logger import get_logger

logger = get_logger("data.preprocessor")


# Columns to drop (non-numeric, identifiers)
DROP_COLS = [
    "timestamp", "Timestamp", "time", "Time",
    "src_ip", "dst_ip", "src_mac", "dst_mac",
    "flow_id", "Flow ID",
]

# Known constant/quasi-constant variance threshold
VARIANCE_THRESHOLD = 1e-5


class Preprocessor:
    """Full preprocessing pipeline: clean → encode → scale → split."""

    def __init__(
        self,
        scaler_type: str = "standard",  # "standard" | "minmax"
        binary: bool = False,           # True = normal vs attack (2-class)
    ):
        self.scaler_type = scaler_type
        self.binary = binary
        self.scaler = StandardScaler() if scaler_type == "standard" else MinMaxScaler()
        self.label_encoder = LabelEncoder()
        self.feature_names: List[str] = []
        self._fitted = False

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def fit_transform(
        self, df: pd.DataFrame
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Full pipeline: clean, encode, scale, split into train/val/test.

        Returns:
            X_train, X_val, X_test, y_train, y_val, y_test
        """
        df = self._clean(df)
        X, y = self._separate_features_labels(df)
        X = self._scale(X, fit=True)
        y = self._encode_labels(y, fit=True)
        return self._split(X, y)

    def transform(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Transform new data using fitted pipeline (for inference)."""
        if not self._fitted:
            raise RuntimeError("Preprocessor not fitted. Call fit_transform() first.")
        df = self._clean(df)
        X, y = self._separate_features_labels(df)
        # Align columns to fitted feature set
        X = X.reindex(columns=self.feature_names, fill_value=0.0)
        return self._scale(X, fit=False), self._encode_labels(y, fit=False)

    def transform_single(self, features: dict) -> np.ndarray:
        """Transform a single sample dict for real-time inference."""
        df = pd.DataFrame([features])
        df = self._clean(df)
        if "label" not in df.columns:
            df["label"] = "NORMAL"
        X, _ = self._separate_features_labels(df)
        X = X.reindex(columns=self.feature_names, fill_value=0.0)
        return self._scale(X, fit=False)

    def decode_label(self, y: int) -> str:
        return self.label_encoder.inverse_transform([y])[0]

    # ------------------------------------------------------------------
    # Internal steps
    # ------------------------------------------------------------------

    def _clean(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()

        # Drop identifier/irrelevant columns
        drop = [c for c in DROP_COLS if c in df.columns]
        if drop:
            df.drop(columns=drop, inplace=True)

        # Drop duplicates
        before = len(df)
        df.drop_duplicates(inplace=True)
        logger.debug(f"Dropped {before - len(df)} duplicates")

        # Replace inf with NaN then fill
        df.replace([np.inf, -np.inf], np.nan, inplace=True)

        # Drop columns with >50% missing
        missing_ratio = df.isnull().mean()
        high_missing = missing_ratio[missing_ratio > 0.5].index.tolist()
        if high_missing:
            logger.warning(f"Dropping high-missing columns: {high_missing}")
            df.drop(columns=high_missing, inplace=True)

        # Fill remaining NaN with median for numeric, mode for categorical
        num_cols = df.select_dtypes(include=[np.number]).columns
        df[num_cols] = df[num_cols].fillna(df[num_cols].median())

        cat_cols = df.select_dtypes(include=["object"]).columns.difference(["label"])
        for c in cat_cols:
            df[c].fillna(df[c].mode()[0] if not df[c].mode().empty else "unknown", inplace=True)

        # Drop near-zero variance columns (excluding label)
        num_feat = [c for c in num_cols if c != "label"]
        var = df[num_feat].var()
        low_var_cols = var[var < VARIANCE_THRESHOLD].index.tolist()
        if low_var_cols:
            logger.debug(f"Dropping low-variance columns: {low_var_cols}")
            df.drop(columns=low_var_cols, inplace=True)

        return df

    def _separate_features_labels(
        self, df: pd.DataFrame
    ) -> Tuple[pd.DataFrame, pd.Series]:
        if "label" not in df.columns:
            raise ValueError("DataFrame must have a 'label' column")

        # One-hot encode any remaining categorical features
        cat_cols = df.select_dtypes(include=["object"]).columns.difference(["label"])
        if len(cat_cols) > 0:
            df = pd.get_dummies(df, columns=cat_cols, drop_first=True)

        y = df["label"].copy()
        X = df.drop(columns=["label"])
        return X, y

    def _scale(self, X: pd.DataFrame, fit: bool) -> np.ndarray:
        if fit:
            self.feature_names = list(X.columns)
            X_scaled = self.scaler.fit_transform(X)
            self._fitted = True
        else:
            X_scaled = self.scaler.transform(X)
        return X_scaled.astype(np.float32)

    def _encode_labels(self, y: pd.Series, fit: bool) -> np.ndarray:
        if self.binary:
            return (y != "NORMAL").astype(int).values

        if fit:
            self.label_encoder.fit(y)

        encoded = self.label_encoder.transform(y)
        return encoded.astype(int)

    def _split(
        self, X: np.ndarray, y: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        X_trainval, X_test, y_trainval, y_test = train_test_split(
            X, y, test_size=TEST_SIZE, random_state=RANDOM_SEED, stratify=y
        )
        val_ratio = VAL_SIZE / (1 - TEST_SIZE)
        X_train, X_val, y_train, y_val = train_test_split(
            X_trainval, y_trainval,
            test_size=val_ratio, random_state=RANDOM_SEED, stratify=y_trainval
        )
        logger.info(
            f"Split → train={len(X_train)}, val={len(X_val)}, test={len(X_test)}"
        )
        return X_train, X_val, X_test, y_train, y_val, y_test
