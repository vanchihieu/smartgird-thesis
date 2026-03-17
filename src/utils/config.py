"""
Project-wide configuration loaded from environment variables.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# --- Paths ---
DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR / "data"))
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
SYNTHETIC_DIR = DATA_DIR / "synthetic"

MODELS_DIR = Path(os.getenv("MODELS_DIR", BASE_DIR / "experiments/results/models"))
LOGS_DIR = Path(os.getenv("LOGS_DIR", BASE_DIR / "experiments/logs"))
FIGURES_DIR = BASE_DIR / "experiments/figures"
RESULTS_DIR = BASE_DIR / "experiments/results"

# Create dirs if missing
for _d in [MODELS_DIR, LOGS_DIR, FIGURES_DIR, RESULTS_DIR, PROCESSED_DIR]:
    _d.mkdir(parents=True, exist_ok=True)

# --- App ---
APP_ENV = os.getenv("APP_ENV", "development")
DEBUG = os.getenv("APP_DEBUG", "true").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# --- Database ---
POSTGRES_URL = (
    f"postgresql://{os.getenv('POSTGRES_USER', 'postgres')}:"
    f"{os.getenv('POSTGRES_PASSWORD', 'changeme')}@"
    f"{os.getenv('POSTGRES_HOST', 'localhost')}:"
    f"{os.getenv('POSTGRES_PORT', '5432')}/"
    f"{os.getenv('POSTGRES_DB', 'smartgrid_ids')}"
)

REDIS_URL = (
    f"redis://{os.getenv('REDIS_HOST', 'localhost')}:"
    f"{os.getenv('REDIS_PORT', '6379')}"
)

# --- InfluxDB ---
INFLUXDB_URL = os.getenv("INFLUXDB_URL", "http://localhost:8086")
INFLUXDB_TOKEN = os.getenv("INFLUXDB_TOKEN", "")
INFLUXDB_ORG = os.getenv("INFLUXDB_ORG", "smartgrid-thesis")
INFLUXDB_BUCKET = os.getenv("INFLUXDB_BUCKET", "sensor_data")

# --- MLflow ---
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
MLFLOW_EXPERIMENT = os.getenv("MLFLOW_EXPERIMENT_NAME", "smartgrid-ids")

# --- Federated Learning ---
FL_SERVER_HOST = os.getenv("FL_SERVER_HOST", "localhost")
FL_SERVER_PORT = int(os.getenv("FL_SERVER_PORT", "8080"))
FL_NUM_ROUNDS = int(os.getenv("FL_NUM_ROUNDS", "50"))
FL_MIN_CLIENTS = int(os.getenv("FL_MIN_CLIENTS", "3"))

# --- Model defaults ---
RANDOM_SEED = 42
TEST_SIZE = 0.2
VAL_SIZE = 0.1
N_CV_FOLDS = 5

# --- Attack label mapping ---
ATTACK_LABELS = {
    0: "NORMAL",
    1: "FDI_ATTACK",
    2: "REPLAY_ATTACK",
    3: "DOS_ATTACK",
    4: "MITM_ATTACK",
    5: "COVERT_CHANNEL",
}

LABEL_TO_ID = {v: k for k, v in ATTACK_LABELS.items()}

SEVERITY_MAP = {
    "NORMAL": "INFO",
    "FDI_ATTACK": "CRITICAL",
    "REPLAY_ATTACK": "HIGH",
    "DOS_ATTACK": "HIGH",
    "MITM_ATTACK": "CRITICAL",
    "COVERT_CHANNEL": "MEDIUM",
}
