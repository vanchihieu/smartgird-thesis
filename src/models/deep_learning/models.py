"""
Deep Learning models:
  - LSTM Autoencoder  (anomaly detection via reconstruction error)
  - CNN-LSTM Hybrid   (multi-class classification)
  - Graph Neural Network (topology-aware detection via PyTorch Geometric)
"""
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from pathlib import Path
from typing import Tuple, Optional

from src.utils.config import MODELS_DIR, RANDOM_SEED
from src.utils.logger import get_logger

logger = get_logger("models.deep_learning")
torch.manual_seed(RANDOM_SEED)
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
logger.info(f"Using device: {DEVICE}")


# ==================================================================
# LSTM Autoencoder — Anomaly Detection
# ==================================================================

class LSTMAutoencoder(nn.Module):
    """
    Encoder-Decoder LSTM for anomaly detection.
    Train on normal traffic → high reconstruction error = attack.
    Input shape: (batch, seq_len, n_features)
    """

    def __init__(self, n_features: int, hidden_size: int = 64, latent_size: int = 32):
        super().__init__()
        self.encoder = nn.LSTM(n_features, hidden_size, batch_first=True)
        self.encoder2 = nn.LSTM(hidden_size, latent_size, batch_first=True)
        self.decoder = nn.LSTM(latent_size, hidden_size, batch_first=True)
        self.decoder2 = nn.LSTM(hidden_size, n_features, batch_first=True)

    def forward(self, x):
        z, _ = self.encoder(x)
        z, _ = self.encoder2(z)
        out, _ = self.decoder(z)
        out, _ = self.decoder2(out)
        return out


def train_lstm_autoencoder(
    X_train: np.ndarray,   # shape (N, seq_len, features) — normal traffic only
    n_features: int,
    epochs: int = 50,
    batch_size: int = 64,
    lr: float = 1e-3,
) -> LSTMAutoencoder:
    model = LSTMAutoencoder(n_features).to(DEVICE)
    optimizer = optim.Adam(model.parameters(), lr=lr)
    criterion = nn.MSELoss()

    X_tensor = torch.tensor(X_train, dtype=torch.float32)
    dataset = TensorDataset(X_tensor, X_tensor)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)

    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        for xb, target in loader:
            xb, target = xb.to(DEVICE), target.to(DEVICE)
            optimizer.zero_grad()
            out = model(xb)
            loss = criterion(out, target)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()

        avg_loss = total_loss / len(loader)
        if (epoch + 1) % 10 == 0:
            logger.info(f"[LSTM-AE] Epoch {epoch+1}/{epochs} — loss={avg_loss:.6f}")

    _save_torch(model, "lstm_autoencoder")
    return model


def predict_lstm_autoencoder(
    model: LSTMAutoencoder,
    X: np.ndarray,
    threshold: Optional[float] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Returns:
        recon_errors: per-sample MSE reconstruction error
        predictions: 1=attack, 0=normal (if threshold provided)
    """
    model.eval()
    X_tensor = torch.tensor(X, dtype=torch.float32).to(DEVICE)
    with torch.no_grad():
        recon = model(X_tensor)
    errors = ((X_tensor - recon) ** 2).mean(dim=(1, 2)).cpu().numpy()

    if threshold is not None:
        preds = (errors > threshold).astype(int)
        return errors, preds
    return errors, np.zeros(len(errors), dtype=int)


# ==================================================================
# CNN-LSTM Hybrid — Multi-class Classification
# ==================================================================

class CnnLstmClassifier(nn.Module):
    """
    CNN extracts local patterns from time windows,
    LSTM captures temporal dependencies.
    Input shape: (batch, seq_len, n_features)
    """

    def __init__(self, n_features: int, n_classes: int, seq_len: int = 30):
        super().__init__()
        self.conv1 = nn.Conv1d(n_features, 64, kernel_size=3, padding=1)
        self.conv2 = nn.Conv1d(64, 128, kernel_size=3, padding=1)
        self.pool = nn.MaxPool1d(2)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)

        lstm_input = seq_len // 2
        self.lstm = nn.LSTM(128, 256, batch_first=True, bidirectional=False)
        self.fc1 = nn.Linear(256, 128)
        self.fc2 = nn.Linear(128, n_classes)

    def forward(self, x):
        # x: (batch, seq_len, features) → transpose for Conv1d
        x = x.permute(0, 2, 1)               # (batch, features, seq_len)
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = self.pool(x)                       # (batch, 128, seq_len//2)
        x = x.permute(0, 2, 1)               # (batch, seq_len//2, 128)
        x, _ = self.lstm(x)
        x = x[:, -1, :]                        # last timestep
        x = self.dropout(self.relu(self.fc1(x)))
        return self.fc2(x)


def train_cnn_lstm(
    X_train: np.ndarray,  # (N, seq_len, features)
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    n_classes: int,
    epochs: int = 50,
    batch_size: int = 64,
    lr: float = 1e-3,
) -> CnnLstmClassifier:
    n_features = X_train.shape[2]
    seq_len = X_train.shape[1]
    model = CnnLstmClassifier(n_features, n_classes, seq_len).to(DEVICE)

    optimizer = optim.Adam(model.parameters(), lr=lr, weight_decay=1e-5)
    criterion = nn.CrossEntropyLoss()
    scheduler = optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=5)

    train_loader = DataLoader(
        TensorDataset(
            torch.tensor(X_train, dtype=torch.float32),
            torch.tensor(y_train, dtype=torch.long),
        ),
        batch_size=batch_size, shuffle=True,
    )
    val_tensor_X = torch.tensor(X_val, dtype=torch.float32).to(DEVICE)
    val_tensor_y = torch.tensor(y_val, dtype=torch.long).to(DEVICE)

    best_val_acc = 0.0
    for epoch in range(epochs):
        model.train()
        train_loss = 0.0
        for xb, yb in train_loader:
            xb, yb = xb.to(DEVICE), yb.to(DEVICE)
            optimizer.zero_grad()
            loss = criterion(model(xb), yb)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            train_loss += loss.item()

        model.eval()
        with torch.no_grad():
            val_out = model(val_tensor_X)
            val_loss = criterion(val_out, val_tensor_y).item()
            val_acc = (val_out.argmax(1) == val_tensor_y).float().mean().item()

        scheduler.step(val_loss)

        if (epoch + 1) % 10 == 0:
            logger.info(
                f"[CNN-LSTM] Epoch {epoch+1}/{epochs} "
                f"train_loss={train_loss/len(train_loader):.4f} "
                f"val_acc={val_acc:.4f}"
            )

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            _save_torch(model, "cnn_lstm_best")

    logger.info(f"[CNN-LSTM] Best val_acc={best_val_acc:.4f}")
    _save_torch(model, "cnn_lstm")
    return model


# ==================================================================
# Graph Neural Network — Topology-aware Detection
# ==================================================================

try:
    from torch_geometric.nn import GCNConv, global_mean_pool
    GNN_AVAILABLE = True
except ImportError:
    GNN_AVAILABLE = False
    logger.warning("PyTorch Geometric not installed. GNN model unavailable.")


class SmartGridGNN(nn.Module):
    """
    Graph Convolutional Network for topology-aware attack detection.
    Each substation = node; transmission lines = edges.
    Node features: sensor readings (voltage, current, power flow).
    """

    def __init__(self, n_node_features: int, n_classes: int, hidden: int = 64):
        if not GNN_AVAILABLE:
            raise ImportError("Install torch-geometric: pip install torch-geometric")
        super().__init__()
        self.conv1 = GCNConv(n_node_features, hidden)
        self.conv2 = GCNConv(hidden, hidden * 2)
        self.conv3 = GCNConv(hidden * 2, hidden)
        self.fc = nn.Linear(hidden, n_classes)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.3)

    def forward(self, x, edge_index, batch):
        x = self.relu(self.conv1(x, edge_index))
        x = self.dropout(x)
        x = self.relu(self.conv2(x, edge_index))
        x = self.relu(self.conv3(x, edge_index))
        x = global_mean_pool(x, batch)
        return self.fc(x)


# ==================================================================
# Helpers
# ==================================================================

def _save_torch(model: nn.Module, name: str):
    path = MODELS_DIR / f"{name}.pt"
    torch.save(model.state_dict(), path)
    logger.info(f"Model saved → {path}")


def load_torch_model(model: nn.Module, name: str) -> nn.Module:
    path = MODELS_DIR / f"{name}.pt"
    model.load_state_dict(torch.load(path, map_location=DEVICE))
    model.eval()
    return model
