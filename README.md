# Smart Grid IDS — ML-based Intrusion Detection System

**Luận văn Thạc sĩ** | Khoa học Máy tính / Kỹ thuật Phần mềm

## Mô tả

Hệ thống phát hiện xâm nhập (IDS) cho Smart Grid sử dụng Machine Learning, bao gồm:
- Classical ML (Random Forest, XGBoost, Isolation Forest)
- Deep Learning (LSTM Autoencoder, CNN-LSTM, GNN)
- Federated Learning (privacy-preserving, cross-substation)
- Real-time monitoring dashboard (NestJS + React)
- REST API inference endpoint (FastAPI)

## Cấu trúc dự án

```
smartgrid-security-thesis/
├── src/                  Python ML source code
│   ├── data/             Loaders, preprocessor, augmentation
│   ├── models/           Classical, Deep Learning, Federated
│   ├── evaluation/       Metrics & visualization
│   └── utils/            Config & logger
├── api/                  FastAPI inference endpoint
├── dashboard/
│   ├── backend/          NestJS alert management API
│   └── frontend/         React real-time dashboard
├── notebooks/            Jupyter EDA & training notebooks
├── docker/               Docker & docker-compose
├── data/                 Datasets (raw + processed)
├── experiments/          Results, logs, figures
└── PLAN.md               Full research plan
```

## Quick Start

### 1. Setup Python environment

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Download datasets

| Dataset | Source |
|---------|--------|
| Mississippi State Power System | Contact ECE Dept, Mississippi State Univ |
| HAI (KAIST) | `git clone https://github.com/icsdataset/hai` |
| SWaT/WADI | Email: itrust@sutd.edu.sg |
| CICIDS 2018 | https://www.unb.ca/cic/datasets/ids-2018.html |

Place files in `data/raw/<dataset-name>/`

### 3. Run notebooks in order

```bash
jupyter lab
```

1. `notebooks/01-eda.ipynb` — Explore the dataset
2. `notebooks/02-preprocessing.ipynb` — Preprocess + save to `data/processed/`
3. `notebooks/03-baseline-models.ipynb` — Train classical ML models

### 4. Start all services with Docker

```bash
cp .env.example .env
cd docker
docker compose up -d
```

| Service | URL |
|---------|-----|
| ML API (FastAPI) | http://localhost:8000/docs |
| Dashboard UI | http://localhost:3000 |
| Dashboard API | http://localhost:3001/api/docs |
| MLflow | http://localhost:5000 |
| Grafana | http://localhost:3002 |
| InfluxDB | http://localhost:8086 |

### 5. Run ML API locally (without Docker)

```bash
uvicorn api.main:app --reload --port 8000
```

### 6. Test prediction API

```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Content-Type: application/json" \
  -d '{"features": [0.1, 0.5, -0.2, 1.3, 0.0, 0.8], "model_name": "random_forest"}'
```

## Attack Types Supported

| Label | Description | Severity |
|-------|-------------|----------|
| NORMAL | Normal traffic | INFO |
| FDI_ATTACK | False Data Injection | CRITICAL |
| REPLAY_ATTACK | Packet replay attack | HIGH |
| DOS_ATTACK | Denial of Service | HIGH |
| MITM_ATTACK | Man-in-the-Middle | CRITICAL |
| COVERT_CHANNEL | Hidden data exfiltration | MEDIUM |

## Target Metrics

| Metric | Target |
|--------|--------|
| Detection Rate (Recall) | > 95% |
| False Positive Rate | < 3% |
| F1-Score | > 0.93 |
| Detection Latency | < 500ms |

## Tech Stack

- **ML/DL:** Python, PyTorch, Scikit-learn, XGBoost, Flower (FL)
- **API:** FastAPI, Pydantic
- **Backend:** NestJS, TypeORM, PostgreSQL, Redis
- **Frontend:** React, Recharts, Socket.IO
- **Infrastructure:** Docker, InfluxDB, Grafana, MLflow

## Tác giả

- **Sinh viên:** Văn Chí Hiếu
- **GVHD:** _______________
- **Trường:** Đại học Công nghiệp Thành phố Hồ Chí Minh (IUH)
- **Năm:** 2025–2026
