"""
Federated Learning — Privacy-Preserving IDS across multiple substations.

Architecture:
  - Each substation = FL client (trains on local sensor/network data)
  - Central server = aggregates model updates via FedAvg
  - Raw data NEVER leaves the substation

Framework: Flower (flwr)
"""
import numpy as np
import torch
import torch.nn as nn
from typing import Dict, List, Tuple, Optional
from collections import OrderedDict

try:
    import flwr as fl
    from flwr.common import Metrics, NDArrays, Parameters
    FLWR_AVAILABLE = True
except ImportError:
    FLWR_AVAILABLE = False

from src.utils.config import FL_SERVER_HOST, FL_SERVER_PORT, FL_NUM_ROUNDS, FL_MIN_CLIENTS, RANDOM_SEED
from src.utils.logger import get_logger

logger = get_logger("models.federated")


# ==================================================================
# Global Model (same architecture used on all clients)
# ==================================================================

class FederatedIDS(nn.Module):
    """
    Lightweight MLP for federated intrusion detection.
    Chosen for fast convergence with limited local data per client.
    """

    def __init__(self, n_features: int, n_classes: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_features, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, n_classes),
        )

    def forward(self, x):
        return self.net(x)


def get_model_parameters(model: nn.Module) -> NDArrays:
    """Extract model weights as list of numpy arrays."""
    return [val.cpu().numpy() for _, val in model.state_dict().items()]


def set_model_parameters(model: nn.Module, parameters: NDArrays) -> nn.Module:
    """Load weights into model from list of numpy arrays."""
    params_dict = zip(model.state_dict().keys(), parameters)
    state_dict = OrderedDict({k: torch.tensor(v) for k, v in params_dict})
    model.load_state_dict(state_dict, strict=True)
    return model


# ==================================================================
# FL Client — runs at each substation
# ==================================================================

class SubstationClient(fl.client.NumPyClient if FLWR_AVAILABLE else object):
    """
    Federated Learning client simulating one substation.
    Trains local model on substation's own network/sensor data.
    """

    def __init__(
        self,
        client_id: int,
        model: nn.Module,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: np.ndarray,
        y_val: np.ndarray,
        epochs: int = 5,
        batch_size: int = 32,
        lr: float = 1e-3,
        device: str = "cpu",
    ):
        self.client_id = client_id
        self.model = model
        self.X_train = torch.tensor(X_train, dtype=torch.float32)
        self.y_train = torch.tensor(y_train, dtype=torch.long)
        self.X_val = torch.tensor(X_val, dtype=torch.float32)
        self.y_val = torch.tensor(y_val, dtype=torch.long)
        self.epochs = epochs
        self.batch_size = batch_size
        self.lr = lr
        self.device = torch.device(device)
        self.model.to(self.device)

    def get_parameters(self, config: Dict) -> NDArrays:
        return get_model_parameters(self.model)

    def fit(self, parameters: NDArrays, config: Dict) -> Tuple[NDArrays, int, Dict]:
        set_model_parameters(self.model, parameters)
        loss = self._train_local()
        return get_model_parameters(self.model), len(self.X_train), {"train_loss": loss}

    def evaluate(self, parameters: NDArrays, config: Dict) -> Tuple[float, int, Dict]:
        set_model_parameters(self.model, parameters)
        loss, accuracy = self._evaluate_local()
        return loss, len(self.X_val), {"accuracy": accuracy}

    def _train_local(self) -> float:
        self.model.train()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=self.lr)
        criterion = nn.CrossEntropyLoss()
        dataset = torch.utils.data.TensorDataset(self.X_train, self.y_train)
        loader = torch.utils.data.DataLoader(dataset, batch_size=self.batch_size, shuffle=True)

        total_loss = 0.0
        for _ in range(self.epochs):
            for xb, yb in loader:
                xb, yb = xb.to(self.device), yb.to(self.device)
                optimizer.zero_grad()
                loss = criterion(self.model(xb), yb)
                loss.backward()
                optimizer.step()
                total_loss += loss.item()

        avg_loss = total_loss / (self.epochs * len(loader))
        logger.debug(f"[Client {self.client_id}] local train_loss={avg_loss:.4f}")
        return avg_loss

    def _evaluate_local(self) -> Tuple[float, float]:
        self.model.eval()
        criterion = nn.CrossEntropyLoss()
        with torch.no_grad():
            X_val = self.X_val.to(self.device)
            y_val = self.y_val.to(self.device)
            outputs = self.model(X_val)
            loss = criterion(outputs, y_val).item()
            acc = (outputs.argmax(1) == y_val).float().mean().item()
        return loss, acc


# ==================================================================
# FL Server — aggregation strategy
# ==================================================================

def weighted_average(metrics: List[Tuple[int, Metrics]]) -> Metrics:
    """Aggregate metrics from all clients (weighted by dataset size)."""
    total = sum(n for n, _ in metrics)
    aggregated = {}
    for key in metrics[0][1].keys():
        aggregated[key] = sum(n * m[key] for n, m in metrics) / total
    return aggregated


def start_fl_server(n_rounds: int = FL_NUM_ROUNDS, min_clients: int = FL_MIN_CLIENTS):
    """Launch Flower federated server."""
    if not FLWR_AVAILABLE:
        raise ImportError("Install flower: pip install flwr[simulation]")

    strategy = fl.server.strategy.FedAvg(
        fraction_fit=1.0,
        fraction_evaluate=1.0,
        min_fit_clients=min_clients,
        min_evaluate_clients=min_clients,
        min_available_clients=min_clients,
        evaluate_metrics_aggregation_fn=weighted_average,
    )

    fl.server.start_server(
        server_address=f"{FL_SERVER_HOST}:{FL_SERVER_PORT}",
        config=fl.server.ServerConfig(num_rounds=n_rounds),
        strategy=strategy,
    )


def run_fl_simulation(
    client_data: List[Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]],
    n_features: int,
    n_classes: int,
    n_rounds: int = FL_NUM_ROUNDS,
) -> nn.Module:
    """
    Run federated simulation locally (no network needed).
    client_data: list of (X_train, y_train, X_val, y_val) per client.
    """
    if not FLWR_AVAILABLE:
        raise ImportError("Install flower: pip install flwr[simulation]")

    global_model = FederatedIDS(n_features, n_classes)

    def client_fn(cid: str) -> fl.client.Client:
        idx = int(cid)
        X_tr, y_tr, X_val, y_val = client_data[idx]
        local_model = FederatedIDS(n_features, n_classes)
        return SubstationClient(idx, local_model, X_tr, y_tr, X_val, y_val).to_client()

    strategy = fl.server.strategy.FedAvg(
        fraction_fit=1.0,
        fraction_evaluate=1.0,
        min_fit_clients=len(client_data),
        min_evaluate_clients=len(client_data),
        min_available_clients=len(client_data),
        evaluate_metrics_aggregation_fn=weighted_average,
        initial_parameters=fl.common.ndarrays_to_parameters(
            get_model_parameters(global_model)
        ),
    )

    history = fl.simulation.start_simulation(
        client_fn=client_fn,
        num_clients=len(client_data),
        config=fl.server.ServerConfig(num_rounds=n_rounds),
        strategy=strategy,
    )

    logger.info(f"[FL Simulation] Completed {n_rounds} rounds")
    logger.info(f"[FL Simulation] Final metrics: {history.metrics_distributed}")

    return global_model, history
