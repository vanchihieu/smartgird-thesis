"""
Dataset loaders for all supported Smart Grid datasets.

Supported datasets:
  - Mississippi State University Power System Dataset
  - SWaT (Secure Water Treatment — iTrust Singapore)
  - HAI (Hardware-In-the-Loop Augmented ICS — KAIST)
  - CICIDS 2018 (Canadian Institute for Cybersecurity)
  - Synthetic (generated from testbed)
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Tuple, Optional

from src.utils.config import RAW_DIR, PROCESSED_DIR
from src.utils.logger import get_logger

logger = get_logger("data.loader")


class DatasetLoader:
    """Base loader — handles common operations."""

    def __init__(self, dataset_name: str):
        self.name = dataset_name
        self.raw_dir = RAW_DIR / dataset_name
        self.processed_path = PROCESSED_DIR / f"{dataset_name}.parquet"

    def load_raw(self) -> pd.DataFrame:
        raise NotImplementedError

    def load(self, use_cache: bool = True) -> pd.DataFrame:
        if use_cache and self.processed_path.exists():
            logger.info(f"Loading cached {self.name} from {self.processed_path}")
            return pd.read_parquet(self.processed_path)
        df = self.load_raw()
        df.to_parquet(self.processed_path, index=False)
        logger.info(f"Cached {self.name} → {self.processed_path}")
        return df

    def _log_summary(self, df: pd.DataFrame):
        logger.info(f"[{self.name}] shape={df.shape}")
        if "label" in df.columns:
            logger.info(f"[{self.name}] label distribution:\n{df['label'].value_counts()}")


class MississippiLoader(DatasetLoader):
    """
    Mississippi State University Power System Attack Dataset.

    Download: http://www.ece.msstate.edu/~papakons/smartgrid_data/
    Place CSV files in: data/raw/mississippi-state/
    """

    def __init__(self):
        super().__init__("mississippi-state")

    def load_raw(self) -> pd.DataFrame:
        csv_files = list(self.raw_dir.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(
                f"No CSV files in {self.raw_dir}. "
                "Download from: http://www.ece.msstate.edu/~papakons/smartgrid_data/"
            )

        dfs = []
        for f in sorted(csv_files):
            df = pd.read_csv(f, low_memory=False)
            logger.info(f"  Loaded {f.name}: {df.shape}")
            dfs.append(df)

        df = pd.concat(dfs, ignore_index=True)

        # Standardize label column
        if "marker" in df.columns:
            # 0 = normal, 1 = attack
            df["label"] = df["marker"].map({0: "NORMAL", 1: "ATTACK"})
            df.drop(columns=["marker"], inplace=True)
        elif "class" in df.columns:
            df.rename(columns={"class": "label"}, inplace=True)

        self._log_summary(df)
        return df


class SWaTLoader(DatasetLoader):
    """
    SWaT — Secure Water Treatment Dataset (iTrust, SUTD Singapore).

    Request access: itrust@sutd.edu.sg
    Place files in: data/raw/swat/
    """

    def __init__(self):
        super().__init__("swat")

    def load_raw(self) -> pd.DataFrame:
        normal_file = self.raw_dir / "SWaT_Dataset_Normal_v1.xlsx"
        attack_file = self.raw_dir / "SWaT_Dataset_Attack_v0.xlsx"

        if not normal_file.exists() or not attack_file.exists():
            raise FileNotFoundError(
                f"SWaT files not found in {self.raw_dir}. "
                "Request access from iTrust Singapore."
            )

        logger.info("Loading SWaT normal data...")
        df_normal = pd.read_excel(normal_file, header=1)
        df_normal["label"] = "NORMAL"

        logger.info("Loading SWaT attack data...")
        df_attack = pd.read_excel(attack_file, header=1)
        df_attack["label"] = df_attack["Normal/Attack"].apply(
            lambda x: "NORMAL" if str(x).strip() == "Normal" else "ATTACK"
        )
        df_attack.drop(columns=["Normal/Attack"], errors="ignore", inplace=True)

        df = pd.concat([df_normal, df_attack], ignore_index=True)
        df.columns = [c.strip() for c in df.columns]

        # Drop timestamp column for ML (keep separately if needed)
        if "Timestamp" in df.columns:
            df.drop(columns=["Timestamp"], inplace=True)

        self._log_summary(df)
        return df


class HAILoader(DatasetLoader):
    """
    HAI — Hardware-In-the-Loop Augmented ICS Security Dataset.

    GitHub: https://github.com/icsdataset/hai
    Place CSV files in: data/raw/hai/
    """

    def __init__(self):
        super().__init__("hai")

    def load_raw(self) -> pd.DataFrame:
        csv_files = sorted(self.raw_dir.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(
                f"No CSV files in {self.raw_dir}. "
                "Download from: https://github.com/icsdataset/hai"
            )

        dfs = []
        for f in csv_files:
            df = pd.read_csv(f, low_memory=False)
            dfs.append(df)

        df = pd.concat(dfs, ignore_index=True)

        # HAI uses 'Attack' column: 0=normal, >0=attack type
        if "Attack" in df.columns:
            df["label"] = df["Attack"].apply(lambda x: "NORMAL" if x == 0 else "ATTACK")
            df.drop(columns=["Attack"], inplace=True)

        if "timestamp" in df.columns:
            df.drop(columns=["timestamp"], inplace=True)

        self._log_summary(df)
        return df


class CICIDSLoader(DatasetLoader):
    """
    CICIDS 2018 — Canadian Institute for Cybersecurity Intrusion Detection.

    Download: https://www.unb.ca/cic/datasets/ids-2018.html
    Place CSV files in: data/raw/cicids/
    """

    def __init__(self):
        super().__init__("cicids")

    # Map CICIDS labels → our taxonomy
    LABEL_MAP = {
        "Benign": "NORMAL",
        "DDOS attack-HOIC": "DOS_ATTACK",
        "DDOS attack-LOIC-UDP": "DOS_ATTACK",
        "DoS attacks-GoldenEye": "DOS_ATTACK",
        "DoS attacks-Hulk": "DOS_ATTACK",
        "DoS attacks-SlowHTTPTest": "DOS_ATTACK",
        "DoS attacks-Slowloris": "DOS_ATTACK",
        "Bot": "COVERT_CHANNEL",
        "Infilteration": "MITM_ATTACK",
        "Brute Force -Web": "REPLAY_ATTACK",
        "Brute Force -XSS": "REPLAY_ATTACK",
        "SQL Injection": "FDI_ATTACK",
        "FTP-BruteForce": "REPLAY_ATTACK",
        "SSH-Bruteforce": "REPLAY_ATTACK",
    }

    def load_raw(self) -> pd.DataFrame:
        csv_files = sorted(self.raw_dir.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(
                f"No CSV files in {self.raw_dir}. "
                "Download from: https://www.unb.ca/cic/datasets/ids-2018.html"
            )

        dfs = []
        for f in csv_files:
            df = pd.read_csv(f, low_memory=False)
            dfs.append(df)
            logger.info(f"  Loaded {f.name}: {df.shape}")

        df = pd.concat(dfs, ignore_index=True)
        df.columns = [c.strip() for c in df.columns]

        label_col = next((c for c in df.columns if "label" in c.lower()), None)
        if label_col:
            df["label"] = df[label_col].map(self.LABEL_MAP).fillna("ATTACK")
            if label_col != "label":
                df.drop(columns=[label_col], inplace=True)

        self._log_summary(df)
        return df


class SyntheticLoader(DatasetLoader):
    """Loader for testbed-generated synthetic data."""

    def __init__(self):
        super().__init__("synthetic")
        self.raw_dir = Path("data/synthetic")

    def load_raw(self) -> pd.DataFrame:
        csv_files = sorted(self.raw_dir.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(f"No synthetic data in {self.raw_dir}")

        dfs = [pd.read_csv(f) for f in csv_files]
        df = pd.concat(dfs, ignore_index=True)
        self._log_summary(df)
        return df


def load_dataset(name: str, use_cache: bool = True) -> pd.DataFrame:
    """Convenience function to load a dataset by name."""
    loaders = {
        "mississippi-state": MississippiLoader,
        "swat": SWaTLoader,
        "hai": HAILoader,
        "cicids": CICIDSLoader,
        "synthetic": SyntheticLoader,
    }
    if name not in loaders:
        raise ValueError(f"Unknown dataset '{name}'. Choose from: {list(loaders)}")
    return loaders[name]().load(use_cache=use_cache)
