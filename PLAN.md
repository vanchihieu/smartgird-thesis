# LUẬN VĂN THẠC SĨ — KẾ HOẠCH THỰC HIỆN

## Đề tài: Ứng Dụng Học Máy trong Dự Đoán và Phòng Ngừa Tấn Công An Ninh trên Hệ Thống Điện Thông Minh (Smart Grid)

**Ngành:** Khoa học Máy tính / Kỹ thuật Phần mềm
**Thời gian dự kiến:** 12–14 tháng
**Ngày bắt đầu:** _______________
**Ngày bảo vệ dự kiến:** _______________

---

## MỤC LỤC

1. [Tổng quan đề tài](#1-tổng-quan-đề-tài)
2. [Cấu trúc thư mục dự án](#2-cấu-trúc-thư-mục-dự-án)
3. [Roadmap tổng thể](#3-roadmap-tổng-thể)
4. [Phase 1 — Nền tảng lý thuyết](#4-phase-1--nền-tảng-lý-thuyết-tháng-13)
5. [Phase 2 — Dữ liệu & Feature Engineering](#5-phase-2--dữ-liệu--feature-engineering-tháng-45)
6. [Phase 3 — Xây dựng mô hình ML](#6-phase-3--xây-dựng-mô-hình-ml-tháng-69)
7. [Phase 4 — Simulation Testbed](#7-phase-4--simulation-testbed-tháng-810)
8. [Phase 5 — System Integration](#8-phase-5--system-integration-tháng-11)
9. [Phase 6 — Viết luận văn & Submit paper](#9-phase-6--viết-luận-văn--submit-paper-tháng-1214)
10. [Tech Stack](#10-tech-stack)
11. [Datasets](#11-datasets)
12. [Kết quả mong đợi](#12-kết-quả-mong-đợi)
13. [Action Items ngay lập tức](#13-action-items-ngay-lập-tức)
14. [Tài liệu tham khảo nền tảng](#14-tài-liệu-tham-khảo-nền-tảng)
15. [Checklist tiến độ](#15-checklist-tiến-độ)

---

## 1. TỔNG QUAN ĐỀ TÀI

### Bối cảnh

**Smart Grid** (lưới điện thông minh) tích hợp các thành phần:

| Thành phần | Mô tả |
|------------|-------|
| ICS/SCADA | Hệ thống điều khiển công nghiệp & giám sát |
| AMI | Advanced Metering Infrastructure — đồng hồ thông minh |
| IoT Sensors | Cảm biến phân tán trên toàn mạng lưới |
| Communication | TCP/IP, DNP3, Modbus, IEC 61850, IEC 104 |

### Vấn đề cần giải quyết

Sự kết nối số hóa tạo ra bề mặt tấn công lớn — **vừa là hạ tầng vật lý, vừa là hạ tầng số**. Các cuộc tấn công thực tế điển hình:

- **2015 — Ukraine Power Grid Attack:** Cắt điện 230,000 dân (BlackEnergy malware)
- **2016 — Industroyer/CrashOverride:** Nhắm trực tiếp vào IEC 61850, IEC 101, IEC 104
- **2021 — Florida Water Treatment:** Tăng nồng độ hóa chất độc hại 111 lần qua SCADA
- **2022 — Industroyer2 (Ukraine war):** Tấn công hạ tầng điện trong xung đột

### Tính cấp thiết tại Việt Nam

- **EVN** đang triển khai Smart Grid quốc gia — Quyết định 2289/QĐ-TTg
- **26 triệu** đồng hồ điện thông minh lắp đến 2025
- **Thiếu nghiên cứu nội địa** về bảo mật Smart Grid
- Tiềm năng hợp tác với **EVN, EVNNPT, Viện Năng lượng**

### Mục tiêu nghiên cứu

```
Mục tiêu 1: Xây dựng IDS/IPS thông minh phát hiện tấn công trong Smart Grid

Mục tiêu 2: Phân loại và dự đoán các loại tấn công đặc thù:
            FDI, Replay Attack, DoS trên SCADA/ICS

Mục tiêu 3: Hệ thống cảnh báo sớm (early warning) trước khi
            tấn công gây thiệt hại vật lý

Mục tiêu 4: Giảm false positive rate so với rule-based systems hiện tại

Mục tiêu 5: Federated Learning — phát hiện tấn công có bảo vệ
            quyền riêng tư dữ liệu giữa các substation
```

### Attack Taxonomy

| Loại tấn công | Mô tả | Mức độ nguy hiểm |
|----------------|-------|-----------------|
| **FDI (False Data Injection)** | Giả mạo sensor readings để đánh lừa SCADA | Rất cao |
| **Replay Attack** | Bắt & phát lại gói tin hợp lệ để thao túng thiết bị | Cao |
| **DoS/DDoS** | Làm tê liệt SCADA/RTU/HMI | Cao |
| **Man-in-the-Middle** | Chặn & sửa lệnh điều khiển | Rất cao |
| **Covert Channel** | Exfiltrate data qua kênh ẩn | Trung bình |
| **Zero-Day ICS** | Exploit firmware PLC/RTU | Cực cao |

---

## 2. CẤU TRÚC THƯ MỤC DỰ ÁN

```
smartgrid-security-thesis/
│
├── PLAN.md                          ← File này
├── README.md                        ← Tổng quan ngắn gọn
│
├── docs/                            ← Tài liệu nghiên cứu
│   ├── literature-review/           ← Bài báo đã đọc + notes
│   ├── thesis-drafts/               ← Bản thảo từng chapter
│   │   ├── chapter1-introduction.md
│   │   ├── chapter2-related-work.md
│   │   ├── chapter3-methodology.md
│   │   ├── chapter4-experiments.md
│   │   └── chapter5-conclusion.md
│   └── papers/                      ← PDF bài báo tham khảo
│
├── data/                            ← Datasets
│   ├── raw/                         ← Dữ liệu gốc, KHÔNG chỉnh sửa
│   │   ├── mississippi-state/
│   │   ├── swat/
│   │   ├── hai/
│   │   └── cicids/
│   ├── processed/                   ← Dữ liệu sau preprocessing
│   └── synthetic/                   ← Dữ liệu tự sinh từ testbed
│
├── notebooks/                       ← Jupyter notebooks
│   ├── 01-eda.ipynb                 ← Exploratory Data Analysis
│   ├── 02-preprocessing.ipynb
│   ├── 03-baseline-models.ipynb
│   ├── 04-deep-learning.ipynb
│   ├── 05-federated-learning.ipynb
│   └── 06-evaluation-comparison.ipynb
│
├── src/                             ← Source code chính
│   ├── data/
│   │   ├── loader.py                ← Load datasets
│   │   ├── preprocessor.py          ← Feature engineering
│   │   └── augmentation.py          ← SMOTE, data augmentation
│   ├── models/
│   │   ├── classical/
│   │   │   ├── random_forest.py
│   │   │   ├── xgboost_model.py
│   │   │   └── isolation_forest.py
│   │   ├── deep_learning/
│   │   │   ├── lstm_autoencoder.py
│   │   │   ├── cnn_lstm.py
│   │   │   └── gnn_model.py
│   │   └── federated/
│   │       ├── fl_client.py
│   │       ├── fl_server.py
│   │       └── aggregation.py
│   ├── evaluation/
│   │   ├── metrics.py
│   │   └── visualizer.py
│   └── utils/
│       ├── config.py
│       └── logger.py
│
├── api/                             ← FastAPI — ML inference endpoint
│   ├── main.py
│   ├── routers/
│   │   ├── predict.py
│   │   └── health.py
│   └── schemas/
│
├── dashboard/                       ← NestJS + React (monitoring UI)
│   ├── backend/                     ← NestJS alert management
│   └── frontend/                    ← React real-time dashboard
│
├── testbed/                         ← Simulation environment configs
│   ├── gns3/                        ← GNS3 project files
│   ├── openplc/                     ← PLC programs
│   ├── scadabr/                     ← SCADA configs
│   └── attack-scripts/              ← Scripts tái hiện các attack
│
├── experiments/                     ← Kết quả thí nghiệm
│   ├── results/                     ← CSV, JSON kết quả
│   ├── logs/                        ← Training logs
│   └── figures/                     ← Biểu đồ, charts
│
├── docker/                          ← Docker configs
│   ├── docker-compose.yml
│   ├── Dockerfile.api
│   └── Dockerfile.dashboard
│
├── requirements.txt                 ← Python dependencies
├── package.json                     ← Node.js dependencies
└── .env.example                     ← Environment variables template
```

---

## 3. ROADMAP TỔNG THỂ

```
THÁNG: 01  02  03  04  05  06  07  08  09  10  11  12  13  14
       ─────────────────────────────────────────────────────────
Ph.1   ████████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
Ph.2   ░░░░░░░████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
Ph.3   ░░░░░░░░░░░░████████████████░░░░░░░░░░░░░░░░░░░░░░░░░░
Ph.4   ░░░░░░░░░░░░░░░░████████████░░░░░░░░░░░░░░░░░░░░░░░░░░
Ph.5   ░░░░░░░░░░░░░░░░░░░░░░░░░░░░████░░░░░░░░░░░░░░░░░░░░░░
Ph.6   ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░████████████████████████

Milestone:        ^M1          ^M2              ^M3         ^Defense
                  (T3)         (T6)             (T10)        (T14)
```

| Milestone | Thời điểm | Nội dung |
|-----------|-----------|---------|
| M1 | Tháng 3 | Hoàn thành Literature Review + Research Questions |
| M2 | Tháng 6 | Dataset sẵn sàng + Baseline models chạy được |
| M3 | Tháng 10 | Tất cả models trained + Testbed hoạt động |
| Defense | Tháng 14 | Bảo vệ luận văn |

---

## 4. PHASE 1 — NỀN TẢNG LÝ THUYẾT (Tháng 1–3)

### Tuần 1–2: Systematic Literature Review

**Mục tiêu:** Thu thập và phân tích 50+ papers từ 2018–2025

Nguồn tìm kiếm:
- IEEE Xplore: `smart grid security machine learning`
- ACM Digital Library
- ScienceDirect
- Google Scholar
- arXiv (cs.CR, eess.SY)

Keywords:
```
"smart grid intrusion detection"
"SCADA attack detection machine learning"
"false data injection smart grid"
"ICS cybersecurity deep learning"
"federated learning smart grid"
"anomaly detection power system"
```

**Đầu ra:** File `docs/literature-review/papers-summary.md` với bảng tổng hợp

---

### Tuần 3–4: Nghiên cứu ICS/SCADA Protocols

| Protocol | Dùng cho | Điểm yếu bảo mật |
|----------|----------|------------------|
| **DNP3** | SCADA ↔ RTU (điện, nước) | Không có authentication gốc |
| **Modbus** | PLC communication | Plaintext, no auth |
| **IEC 61850** | Substation automation | Complex, hard to monitor |
| **IEC 104** | Telecontrol (WAN) | TCP-based, phổ biến |
| **ICCP** | Control center ↔ control center | Legacy, ít secure |

Tài liệu học:
- "Industrial Network Security" — Knapp & Langill
- IEC 62351 standard (security for ICS protocols)
- DNP3 specification document

---

### Tuần 5–6: Attack Taxonomy Chi Tiết

Tài liệu tham khảo:
- MITRE ATT&CK for ICS: https://attack.mitre.org/matrices/ics/
- ICS-CERT Advisories
- NERC CIP standards

**Đầu ra:** `docs/attack-taxonomy.md`

---

### Tuần 7–8: Gap Analysis

Câu hỏi cần trả lời:
- Nghiên cứu nào đã làm? Hạn chế là gì?
- Dataset nào được dùng nhiều nhất? Tại sao không đủ?
- Federated Learning cho Smart Grid — đã có ai làm chưa?
- Novelty của đề tài này so với SOTA?

**Đầu ra:** Research questions chính thức (RQ1, RQ2, RQ3)

---

### Tuần 9–12: Viết Chapter 1 & 2

```
Chapter 1 — Introduction:
  1.1 Background & Motivation
  1.2 Problem Statement
  1.3 Research Objectives
  1.4 Research Questions
  1.5 Contributions
  1.6 Thesis Structure

Chapter 2 — Related Work:
  2.1 Smart Grid Architecture & Security Challenges
  2.2 Attack Types in Smart Grid
  2.3 Traditional IDS approaches
  2.4 ML-based IDS: Classical methods
  2.5 DL-based IDS for ICS/SCADA
  2.6 Federated Learning in Security
  2.7 Research Gaps
```

---

## 5. PHASE 2 — DỮ LIỆU & FEATURE ENGINEERING (Tháng 4–5)

### Datasets chính

| Dataset | Nguồn | Loại | Trạng thái |
|---------|-------|------|-----------|
| **Mississippi State Power System** | MSU ECE | Smart Grid specific | Public, download ngay |
| **SWaT (Secure Water Treatment)** | iTrust Singapore | ICS/Industrial | Email xin access (1-2 tuần) |
| **WADI** | iTrust Singapore | Water distribution ICS | Email xin access |
| **HAI (Hardware-In-the-Loop)** | KAIST Korea | ICS SCADA | GitHub public |
| **CICIDS 2018** | UNB Canada | Network intrusion | Public |

> **Action:** Email iTrust ngay tuần đầu tiên: itrust@sutd.edu.sg

---

### Feature Engineering Pipeline

```python
# Nhóm features cần extract

# 1. Network-level features
network_features = [
    "packet_size",
    "inter_arrival_time",
    "protocol_type",       # DNP3, Modbus, IEC104...
    "src_ip", "dst_ip",
    "flow_duration",
    "bytes_per_second",
]

# 2. SCADA/ICS-specific features
scada_features = [
    "function_code",       # Modbus/DNP3 function codes
    "register_address",
    "register_value",
    "coil_status",
    "response_time",
    "command_frequency",
]

# 3. Statistical features (sliding window)
statistical_features = [
    "entropy",
    "rolling_mean",
    "rolling_std",
    "rolling_min_max",
    "coefficient_of_variation",
]

# 4. Temporal features
temporal_features = [
    "hour_of_day",
    "day_of_week",
    "time_since_last_event",
    "event_frequency",
]
```

---

### Xử lý imbalanced data

```
Attack samples << Normal samples → dùng:

1. SMOTE (Synthetic Minority Oversampling Technique)
2. ADASYN (Adaptive Synthetic Sampling)
3. Class weight adjustment trong training
4. Ensemble methods (BalancedRandomForest)
```

---

## 6. PHASE 3 — XÂY DỰNG MÔ HÌNH ML (Tháng 6–9)

### Group A — Classical ML (Baseline)

| Model | Mục đích | Hyperparameters cần tune |
|-------|----------|--------------------------|
| Random Forest | Baseline classification | n_estimators, max_depth |
| XGBoost | Gradient boosting baseline | learning_rate, max_depth, n_estimators |
| Isolation Forest | Anomaly detection | n_estimators, contamination |
| SVM | Traditional classification | C, kernel, gamma |

---

### Group B — Deep Learning

**B1. LSTM Autoencoder** (time-series anomaly detection)
```
Architecture:
  Input → LSTM Encoder (128) → LSTM Encoder (64)
        → Bottleneck (32)
        → LSTM Decoder (64) → LSTM Decoder (128)
        → Output

Training: học reconstruct normal traffic
Inference: reconstruction error cao → anomaly
```

**B2. CNN-LSTM Hybrid** (spatial + temporal)
```
Architecture:
  Input → Conv1D (64, kernel=3) → MaxPool
        → Conv1D (128, kernel=3) → MaxPool
        → LSTM (256)
        → Dense (128) → Dropout(0.3)
        → Output (softmax — multi-class classification)
```

**B3. Graph Neural Network** (model topology mạng điện)
```
- Mỗi substation/node = graph node
- Connections = graph edges
- GNN học quan hệ giữa các node
- Phát hiện attack lan truyền qua network
- Framework: PyTorch Geometric (PyG)
```

---

### Group C — Federated Learning (Novelty chính)

```
Architecture:
  ┌─────────────────────────────────────────────┐
  │                CENTRAL SERVER               │
  │         (Federated Aggregator)              │
  │         FedAvg / FedProx algorithm          │
  └──────┬──────────┬──────────┬───────────────┘
         │          │          │
  ┌──────▼──┐ ┌────▼───┐ ┌───▼────┐
  │ Sub-    │ │ Sub-   │ │ Sub-   │
  │station 1│ │station │ │station │
  │ (local  │ │   2    │ │   3    │
  │  model) │ │(local) │ │(local) │
  └─────────┘ └────────┘ └────────┘

  Quy trình:
  1. Server gửi global model weights về clients
  2. Mỗi client train trên local data (không chia sẻ raw data)
  3. Clients gửi model updates (gradients) về server
  4. Server aggregate bằng FedAvg
  5. Lặp lại cho đến convergence

  Framework: Flower (flwr) hoặc PySyft
```

---

### Evaluation Framework

```python
metrics = {
    "detection_rate": "recall",           # TP / (TP + FN)
    "false_positive_rate": "FPR",         # FP / (FP + TN)
    "precision": "PPV",
    "f1_score": "harmonic mean",
    "auc_roc": "area under curve",
    "detection_latency": "ms",            # time to detect
    "classification_accuracy": "%",
    "training_time": "seconds",
    "inference_time": "ms",
}

# Cross-validation: 5-fold stratified
# Comparison: McNemar's test for statistical significance
```

---

## 7. PHASE 4 — SIMULATION TESTBED (Tháng 8–10)

### Lab Environment Setup

```
Hardware (tối thiểu):
  ├── PC chính: RAM 16GB+, CPU 8 cores
  └── Raspberry Pi 3/4 (x2): giả lập RTU/sensor

Software stack:
  ├── GNS3           — network topology simulation
  ├── OpenPLC Runtime — PLC simulation (open-source)
  ├── ScadaBR         — SCADA/HMI (open-source)
  └── Wireshark       — traffic capture
```

### Network Topology

```
[Internet/WAN]
      │
  [Firewall]
      │
  [Control Center / SCADA Master]
      │ (IEC 104 / DNP3 over TCP)
  ─────────────────────────────
  │           │           │
[RTU/IED 1] [RTU/IED 2] [RTU/IED 3]
  │           │           │
[Sensor 1]  [Sensor 2]  [Sensor 3]
(Power flow) (Voltage)  (Current)
```

### Attack Scenarios

| Scenario | Tool | Chi tiết |
|----------|------|----------|
| **FDI Attack** | Python script + pymodbus | Ghi giá trị sai vào Modbus registers |
| **Replay Attack** | Scapy | Capture & replay DNP3 packets |
| **DoS trên HMI** | hping3 / Scapy | Flood packets tới SCADA server |
| **MitM** | ARP spoofing (arpspoof) | Intercept & modify commands |

> **Lưu ý:** Chỉ thực hiện trong môi trường lab cô lập. KHÔNG bao giờ test trên hệ thống production.

---

### Data Collection từ Testbed

```
Normal operation:
  └── Chạy 72 giờ liên tục, log toàn bộ traffic + SCADA readings

Attack injection:
  └── Inject từng loại attack, log với timestamp + label

Export:
  ├── pcap files (Wireshark)
  ├── SCADA historian logs (CSV)
  └── Combine + label → dataset tự sinh
```

---

## 8. PHASE 5 — SYSTEM INTEGRATION (Tháng 11)

### Kiến trúc IDS Prototype

```
┌─────────────────────────────────────────────────────────────┐
│                    SMART GRID IDS SYSTEM                    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  [Smart Grid / SCADA] ──→ [Data Collector]                  │
│                                │                            │
│                                ▼                            │
│                      [Feature Extractor]                    │
│                                │                            │
│                                ▼                            │
│                    ┌───────────────────────┐                │
│                    │   ML Model Engine     │                │
│                    │   (FastAPI + Python)  │                │
│                    │                       │                │
│                    │  ├── Classical ML     │                │
│                    │  ├── Deep Learning    │                │
│                    │  └── FL Model (best)  │                │
│                    └───────────┬───────────┘                │
│                                │                            │
│                    ┌───────────▼───────────┐                │
│                    │   Alert Management    │                │
│                    │   (NestJS Backend)    │                │
│                    └───────────┬───────────┘                │
│                                │                            │
│                    ┌───────────▼───────────┐                │
│                    │  Monitoring Dashboard │                │
│                    │  (React + WebSocket)  │                │
│                    │                       │                │
│                    │  ├── Real-time charts │                │
│                    │  ├── Alert feed       │                │
│                    │  ├── Attack heatmap   │                │
│                    │  └── Incident log     │                │
│                    └───────────────────────┘                │
└─────────────────────────────────────────────────────────────┘
```

### API Endpoints (FastAPI)

```
POST /api/v1/predict
  Body: { features: [...] }
  Response: { label: "FDI_ATTACK", confidence: 0.95, severity: "HIGH" }

POST /api/v1/predict/batch
  Body: { samples: [[...], [...]] }

GET  /api/v1/model/status
GET  /api/v1/metrics
GET  /health
```

---

## 9. PHASE 6 — VIẾT LUẬN VĂN & SUBMIT PAPER (Tháng 12–14)

### Cấu trúc luận văn

```
Trang bìa, lời cam đoan, lời cảm ơn, mục lục, danh mục hình/bảng

Chapter 1 — Introduction          (15-20 trang)
  1.1 Motivation
  1.2 Problem Statement
  1.3 Research Objectives
  1.4 Research Questions
  1.5 Scope & Limitations
  1.6 Contributions
  1.7 Thesis Organization

Chapter 2 — Literature Review     (25-35 trang)
  2.1 Smart Grid Architecture
  2.2 Cybersecurity Threats in Smart Grid
  2.3 Traditional Detection Methods
  2.4 ML/DL-based IDS
  2.5 Federated Learning for Security
  2.6 Summary & Research Gaps

Chapter 3 — Methodology            (20-30 trang)
  3.1 Research Design
  3.2 System Architecture
  3.3 Dataset Description
  3.4 Feature Engineering
  3.5 Model Design (classical, DL, FL)
  3.6 Evaluation Metrics & Protocol

Chapter 4 — Experiments & Results  (30-40 trang)
  4.1 Experimental Setup
  4.2 Baseline Comparison
  4.3 Deep Learning Results
  4.4 Federated Learning Results
  4.5 Testbed Evaluation
  4.6 Ablation Study
  4.7 Discussion

Chapter 5 — Conclusion             (10-15 trang)
  5.1 Summary of Contributions
  5.2 Findings
  5.3 Limitations
  5.4 Future Work

References (70-100 citations)
Appendices (code snippets, additional tables)
```

---

### Target Journals & Conferences

| Venue | Deadline | Tier |
|-------|----------|------|
| **IEEE SmartGridComm 2026** | ~April 2026 | A/B — Smart Grid specific |
| **IEEE Transactions on Smart Grid** | Rolling | Q1 Journal |
| **IEEE Access** | Rolling | Q1 Open access |
| **Computers & Security** | Rolling | Q1 — Elsevier |
| **IET Cyber-Physical Systems** | Rolling | Q2 |

---

## 10. TECH STACK

### Python ML Stack

```txt
# requirements.txt

# Core
numpy>=1.24.0
pandas>=2.0.0
scikit-learn>=1.3.0
scipy>=1.11.0

# Boosting
xgboost>=2.0.0
lightgbm>=4.1.0

# Deep Learning
tensorflow>=2.13.0
torch>=2.1.0
torchvision>=0.16.0
torch-geometric>=2.4.0    # GNN

# Federated Learning
flwr[simulation]>=1.6.0   # Flower framework

# Data processing
scapy>=2.5.0              # packet analysis
pymodbus>=3.5.0           # Modbus protocol
pyshark>=0.6.0            # tshark wrapper

# Imbalanced data
imbalanced-learn>=0.11.0  # SMOTE, ADASYN

# API
fastapi>=0.104.0
uvicorn>=0.24.0
pydantic>=2.4.0

# Visualization
matplotlib>=3.7.0
seaborn>=0.13.0
plotly>=5.17.0

# Experiment tracking
mlflow>=2.8.0
wandb>=0.16.0              # optional

# Utils
python-dotenv>=1.0.0
tqdm>=4.66.0
joblib>=1.3.0
```

### Node.js Stack (Dashboard)

```json
// package.json dependencies
{
  "backend": {
    "@nestjs/core": "^10.x",
    "@nestjs/websockets": "^10.x",
    "@nestjs/platform-socket.io": "^10.x",
    "typeorm": "^0.3.x",
    "pg": "^8.x",
    "redis": "^4.x",
    "ioredis": "^5.x"
  },
  "frontend": {
    "react": "^18.x",
    "socket.io-client": "^4.x",
    "recharts": "^2.x",
    "tailwindcss": "^3.x",
    "@tanstack/react-query": "^5.x"
  }
}
```

### Infrastructure

```yaml
# docker-compose.yml services
services:
  - ml-api          # FastAPI Python service
  - dashboard-api   # NestJS backend
  - dashboard-ui    # React frontend
  - influxdb        # Time-series sensor data
  - postgresql      # Metadata, incidents, alerts
  - redis           # Caching, pub/sub
  - grafana         # Metrics visualization
  - elasticsearch   # Log analysis
  - kibana          # Log dashboard
```

---

## 11. DATASETS

### Danh sách chi tiết

| # | Dataset | URL / Cách lấy | Size | Attack Types |
|---|---------|---------------|------|--------------|
| 1 | **Mississippi State Power System** | ece.msstate.edu | ~500MB | FDI, Short Circuit, Normal |
| 2 | **SWaT** | itrust.sutd.edu.sg | ~1GB | Physical attacks, network attacks |
| 3 | **WADI** | itrust.sutd.edu.sg | ~2GB | Similar to SWaT |
| 4 | **HAI (KAIST)** | github.com/icsdataset/hai | ~300MB | ICS SCADA attacks |
| 5 | **CICIDS 2018** | cicids.unb.ca | ~8GB | DDoS, web attacks |
| 6 | **NSL-KDD** | github / UCI | ~100MB | DoS, Probe, R2L, U2R |

### Email template xin SWaT/WADI dataset

```
To: itrust@sutd.edu.sg
Subject: Request for SWaT/WADI Dataset Access — Academic Research

Dear iTrust Research Centre,

I am [Tên bạn], a Master's student at [Trường] in Vietnam.
I am conducting research on "Machine Learning-based Intrusion
Detection for Smart Grid Security" as my thesis project.

I would like to request access to the SWaT and WADI datasets
for academic research purposes. The data will be used solely
for research and will not be shared publicly.

Research supervisor: [Tên giáo viên hướng dẫn]
Institution: [Trường]
Expected publication: [Tên journal/conference]

Thank you for your consideration.

Best regards,
[Tên bạn]
```

---

## 12. KẾT QUẢ MONG ĐỢI

### Metrics định lượng

| Metric | Baseline (Rule-based) | Classical ML | DL Model | FL Model (target) |
|--------|----------------------|-------------|----------|-------------------|
| Detection Rate | ~70% | ~87% | ~92% | **> 95%** |
| False Positive Rate | ~15% | ~8% | ~5% | **< 3%** |
| F1-Score | ~0.75 | ~0.87 | ~0.91 | **> 0.93** |
| Detection Latency | seconds | ~200ms | ~350ms | **< 500ms** |
| Attack Classification | N/A | ~82% | ~90% | **> 90%** |

### Deliverables

```
1. Luận văn thạc sĩ hoàn chỉnh (~120-150 trang)

2. Bài báo khoa học (1-2 papers):
   - Survey: ML-based IDS for Smart Grid (IEEE Access)
   - Research: FL-based IDS đề xuất (IEEE SmartGridComm)

3. Open-source toolkit trên GitHub:
   - Preprocessing pipeline cho Smart Grid datasets
   - Pre-trained models
   - Docker deployment

4. IDS Prototype với dashboard:
   - Real-time monitoring
   - Alert management
   - REST API documentation
```

---

## 13. ACTION ITEMS NGAY LẬP TỨC

### Tuần 1

- [ ] Email xin SWaT/WADI dataset: `itrust@sutd.edu.sg`
- [ ] Download Mississippi State Power System dataset
- [ ] Download HAI dataset từ GitHub
- [ ] Tạo IEEE Xplore account (free với email trường)
- [ ] Cài đặt Python environment + Jupyter
- [ ] Đọc paper nền tảng #1: "False Data Injection Attacks Against Power Grid" (Liu et al., 2009)

### Tuần 2

- [ ] Đọc paper nền tảng #2: "A Survey on ICS Security" (Zhu et al.)
- [ ] Đọc paper nền tảng #3: "Deep Learning for IoT Intrusion Detection" (IEEE)
- [ ] Cài đặt OpenPLC Runtime
- [ ] Cài đặt GNS3 + quen với interface
- [ ] Setup repo GitHub private
- [ ] Lập IEEE Xplore search queries, export 50+ papers

### Tháng 1

- [ ] Hoàn thành đọc 30 papers cốt lõi
- [ ] Viết draft attack taxonomy document
- [ ] Làm quen với Modbus/DNP3 protocols
- [ ] Bắt đầu viết Chapter 2 (Related Work)

---

## 14. TÀI LIỆU THAM KHẢO NỀN TẢNG

### Must-read Papers

```
[1] Liu, Y., et al. (2011). "False Data Injection Attacks
    Against State Estimation in Electric Power Grids."
    IEEE Transactions on Information Forensics and Security.
    → Cited 2000+ times. Đọc đầu tiên.

[2] Liang, G., et al. (2017). "A Review of False Data Injection
    Attacks Against Modern Power Systems."
    IEEE Transactions on Smart Grid.

[3] Esmalifalak, M., et al. (2014). "Detecting Stealthy False
    Data Injection Using Machine Learning in Smart Grid."
    IEEE Systems Journal.

[4] Mukherjee, S., et al. (2021). "Survey on ML for Smart
    Grid Intrusion Detection." Expert Systems with Applications.

[5] Mothukuri, V., et al. (2021). "A Survey on Security and
    Privacy of Federated Learning."
    Future Generation Computer Systems.

[6] Li, T., et al. (2020). "Federated Learning: Challenges,
    Methods, and Future Directions."
    IEEE Signal Processing Magazine.

[7] Kravchik, M. & Shabtai, A. (2018). "Detecting Cyber Attacks
    in Industrial Control Systems Using Convolutional Neural
    Networks." CPS-SPC Workshop.

[8] Goh, J., et al. (2016). "A Dataset to Support Research in
    the Design of Secure Water Treatment Systems."
    (SWaT dataset paper) — CRITIS 2016.
```

### Books

```
- "Industrial Control System Security" — Knapp & Langill
- "Hacking Exposed Industrial Control Systems" — Bodungen et al.
- "Machine Learning" — Mitchell
- "Deep Learning" — Goodfellow et al. (free online)
```

### Online Resources

```
- MITRE ATT&CK for ICS: https://attack.mitre.org/matrices/ics/
- ICS-CERT (CISA): https://www.cisa.gov/ics
- OpenPLC: https://autonomylogic.com
- GNS3: https://gns3.com
- Flower Federated Learning: https://flower.dev
```

---

## 15. CHECKLIST TIẾN ĐỘ

### Phase 1 — Literature Review

- [ ] Thu thập 50+ papers
- [ ] Đọc và tóm tắt 30 papers cốt lõi
- [ ] Hiểu ICS/SCADA protocols (DNP3, Modbus, IEC 61850)
- [ ] Hoàn thành attack taxonomy
- [ ] Xác định Research Questions (RQ1, RQ2, RQ3)
- [ ] Draft Chapter 1
- [ ] Draft Chapter 2

### Phase 2 — Data

- [ ] Nhận SWaT/WADI dataset
- [ ] Download Mississippi State dataset
- [ ] Download HAI dataset
- [ ] EDA (exploratory data analysis) cho từng dataset
- [ ] Feature engineering pipeline hoạt động
- [ ] Xử lý imbalanced data
- [ ] Train/val/test split chuẩn

### Phase 3 — Models

- [ ] Random Forest baseline chạy được
- [ ] XGBoost baseline chạy được
- [ ] LSTM Autoencoder implement & train
- [ ] CNN-LSTM implement & train
- [ ] GNN implement & train
- [ ] Federated Learning prototype chạy được
- [ ] So sánh tất cả models trên cùng metrics

### Phase 4 — Testbed

- [ ] GNS3 topology setup
- [ ] OpenPLC cấu hình xong
- [ ] ScadaBR kết nối với OpenPLC
- [ ] FDI attack script chạy được
- [ ] Replay attack script chạy được
- [ ] DoS attack script chạy được
- [ ] Data collection từ testbed hoàn tất

### Phase 5 — System

- [ ] FastAPI ML endpoint deploy được
- [ ] NestJS backend hoạt động
- [ ] React dashboard hiển thị real-time
- [ ] End-to-end pipeline test passed

### Phase 6 — Writing

- [ ] Chapter 3 (Methodology) hoàn chỉnh
- [ ] Chapter 4 (Experiments) hoàn chỉnh
- [ ] Chapter 5 (Conclusion) hoàn chỉnh
- [ ] Toàn bộ luận văn proof-read
- [ ] Submit draft cho giáo viên hướng dẫn
- [ ] Revise theo feedback
- [ ] Submit paper lên journal/conference
- [ ] **BẢO VỆ THÀNH CÔNG!**

---

*Cập nhật lần cuối: 2026-03-17*
*Version: 1.0*
