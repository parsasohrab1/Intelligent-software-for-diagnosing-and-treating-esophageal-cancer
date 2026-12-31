# INEsCape - Intelligent Nanosystem for Esophageal Cancer

**Integrated nanotheranostic platform for the diagnosis and treatment of esophageal cancer**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 📋 Table of Contents

- [Introduction](#-introduction)
- [Key features](#-key-features)
- [Architecture](#architecture)
- [Installation and Setup](#installation-and-setup)
- [Quick start](#-quick-start)
- [Documentation](#documentation)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)

## 🎯 Introduction

INEsCape is a comprehensive platform for managing esophageal cancer, including:

- **Synthetic data generation** for development and testing
- **Real data collection** from public sources
- **Machine learning models** for prediction and diagnosis
- **Clinical decision support system (CDS)** to assist physicians
- **Web user interface** for easy access
- **Security and ethics** to protect data

## ✨ Key features

### 🔬 Data generation and management
- High-quality synthetic data generation
- Data collection from TCGA, GEO, Kaggle
- De-identification and quality control
- Integration of synthetic and real data

### 🤖 Machine learning
- Various models: Logistic Regression, Random Forest, XGBoost, LightGBM, Neural Networks
- Training pipeline with experiment tracking
- Explainable AI with SHAP
- Model registry and versioning
- **MLOps Features:**
  - Model Monitoring (Data Drift & Model Decay detection)
  - A/B Testing Framework
  - Real-time Messaging (Kafka/RabbitMQ)
  - Multi-Modality Data Processing (DICOM, NIfTI, Text Reports)

### 🏥 Clinical decision support
- Cancer risk prediction
- Treatment recommendations based on NCCN guidelines
- Prognosis scoring
- Matching with clinical trials
- Real-time monitoring and alerts

### 🔒 Security
- Authentication with JWT
- Role-Based Access Control (RBAC)
- Encryption for sensitive data
- Complete audit logging
- Ethical guidelines

### 📊 User interface
- Interactive dashboard
- Visualization tools
- Patient management
- Interface for all user types

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│              API Gateway (FastAPI)                       │
├──────────────────────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐│
│  │  Auth    │  │  Data    │  │   ML     │  │   CDS    ││
│  │  Service │  │  Service │  │  Service │  │  Service ││
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘│
└────────────────────┬────────────────────────────────────┘
                     │
    ┌────────────────┼────────────────┐
    │                │                │
┌───▼───┐      ┌─────▼─────┐    ┌────▼────┐
│PostgreSQL│    │  MongoDB  │    │  Redis  │
└─────────┘    └───────────┘    └─────────┘
```

## 🚀 Installation and Setup

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- Node.js 18+ (for the frontend)
- PostgreSQL 14+ (or use Docker)
- MongoDB 6+ (or use Docker)
- Redis 7+ (or use Docker)

### Quick Installation

```bash
# Clone repository
git clone <repository-url>
cd Intelligent-software-for-diagnosing-and-treating-esophageal-cancer

# Install Python dependencies
pip install -r requirements.txt

# Setup environment variables
cp .env.example .env
# Edit .env with your configuration

# Start services with Docker Compose
docker-compose up -d

# Initialize database
python scripts/init_database.py

# Create admin user
python scripts/create_admin_user.py \
  --username admin \
  --email admin@example.com \
  --password secure_password

# Start backend server
python scripts/run_server.py
```

### Frontend installation

```bash
cd frontend
npm install
npm run dev
```

## 🎮 Quick start

### 1. Generate synthetic data

```python
from app.services.synthetic_data_generator import EsophagealCancerSyntheticData

generator = EsophagealCancerSyntheticData()
data = generator.generate_complete_dataset(n_patients=1000, cancer_ratio=0.3)
```

### 2. Train the ML model

```python
from app.services.ml_training import MLTrainingPipeline

pipeline = MLTrainingPipeline()
X_train, y_train, X_val, y_val, X_test, y_test = pipeline.prepare_data(data, "has_cancer")
pipeline.train_model("RandomForest", X_train, y_train, X_val, y_val)
```

### 3. Use the CDS

```python
from app.services.cds.risk_predictor import RiskPredictor

predictor = RiskPredictor()
risk = predictor.calculate_risk_score({
    "age": 65,
    "gender": "Male",
    "smoking": True,
    "gerd": True
})
```

### 4. API Usage

```bash
# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=secure_password"

# Generate synthetic data
curl -X POST "http://localhost:8000/api/v1/synthetic-data/generate" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"n_patients": 100, "cancer_ratio": 0.3}'

# Risk prediction
curl -X POST "http://localhost:8000/api/v1/cds/risk-prediction" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"patient_data": {"age": 65, "gender": "Male", "smoking": true}}'
```

## 📚 Documentation

- [Quick Start Guide](QUICK_START.md)
- [Architecture Documentation](ARCHITECTURE.md)
- [Deployment Guide](DEPLOYMENT.md)
- [User Manual](docs/USER_MANUAL.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [Training Materials](docs/TRAINING_MATERIALS.md)
- **[MLOps Features Guide](docs/MLOPS_FEATURES.md)** - Complete guide to MLOps features
- **[MLOps Setup Guide](MLOPS_SETUP_GUIDE.md)** - MLOps setup guide

### Completed phases

- ✅ [Phase 1: Infrastructure and foundation](PHASE1_COMPLETION.md)
- ✅ [Phase 2: Synthetic data generation](PHASE2_COMPLETION.md)
- ✅ [Phase 3: Real data collection](PHASE3_COMPLETION.md)
- ✅ [Phase 4: Integration and processing](PHASE4_COMPLETION.md)
- ✅ [Phase 5: Machine learning models](PHASE5_COMPLETION.md)
- ✅ [Phase 6: Clinical decision support system](PHASE6_COMPLETION.md)
- ✅ [Phase 7: User interface and dashboard](PHASE7_COMPLETION.md)
- ✅ [Phase 8: Security and ethics](PHASE8_COMPLETION.md)
- ✅ [Phase 9: Deployment and optimization](PHASE9_COMPLETION.md)
- ✅ [Phase 10: Testing and final acceptance](PHASE10_COMPLETION.md)
- ✅ [Phase 11: Maintenance and continuous improvement](PHASE11_COMPLETION.md)

## 📖 API Documentation

API documentation is available at:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **OpenAPI Schema:** http://localhost:8000/openapi.json

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test types
pytest -m unit
pytest -m integration
pytest -m e2e
pytest -m performance
pytest -m security
```

## 🚢 Deployment

### Development

```bash
docker-compose up -d
```

### Production

```bash
docker-compose -f docker-compose.prod.yml --env-file .env.prod up -d
```

For more details, see the [Deployment Guide](DEPLOYMENT.md).

## 📊 Monitoring

- **Grafana:** http://localhost:3001 (admin/admin)
- **Prometheus:** http://localhost:9090
- **System Health:** http://localhost:8000/api/v1/health

## 🔐 Security

- JWT authentication
- Role-based access control
- Data encryption
- Audit logging
- Ethical guidelines compliance

## 👥 User roles

- **Data Scientist:** Data generation, model training
- **Clinical Researcher:** Data collection, analysis
- **Medical Oncologist:** Using the CDS
- **System Administrator:** System management

## 🤝 Contributing

To contribute to the project:

1. Fork the repository
2. Create a branch (`git checkout -b feature/AmazingFeature`)
3. Commit (`git commit -m 'Add some AmazingFeature'`)
4. Push (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## ⚠️ Actual status and known limitations

- Automated test coverage is currently about 35%, not at a level that fully justifies a "Production Ready" claim.
- The test isolation problem of the rate limiter was recently fixed.
- Encryption-at-rest has been implemented only for some sensitive fields and has not yet been generalized to all sensitive fields.
- Exporting the model to ONNX/TensorRT format is mentioned only in the documentation as a future step and has not yet been implemented.
- A full accessibility audit according to the WCAG standard has not been performed; only a targeted check on a few pages has been done.

### Validation with real data and technology readiness level (TRL)

- **The prognostic module (`/cds/prognostic-score-v2`)** was validated on 391 real patients (TCGA-ESCA, GSE53624, ICGC-ESCC) with a pre-registered protocol and a leave-one-cohort-out design: pooled C-index **0.616**; all 8 acceptance criteria are met. Details: [`docs/validation/`](docs/validation/REAL_DATA_VALIDATION_REPORT_v2.md).
- The old rule-based score (`/cds/prognostic-score`) was **rejected** in the same validation (C-index 0.550; AJCC staging alone 0.599) and should no longer be used.
- Superiority of the new model over AJCC staging is **not proven**; 5-year survival was not validated; the validation is retrospective and is not a substitute for a prospective study or regulatory approval.
- **TRL:** prognostic module = 5 (adapted definition), **whole product = 4** (population risk, treatment response, imaging diagnosis and relevant-environment validation remain incomplete). Full assessment: [`docs/TRL_ASSESSMENT.md`](docs/TRL_ASSESSMENT.md). List of real data sources: `GET /api/v1/real-data/catalog`.

### 2026-12-30 real-data development update

Four real GEO expression matrices and one real TCIA CT series were acquired; independent RF tissue-classification evidence and failed model criteria are displayed under Patient Data > Real Data. Prognosis was revalidated. See [evidence, reproduction commands and remaining TRL gates](docs/validation/TRL5_PROGRESS_2026-12-30.md). New models are research only, not medical screening or treatment tools; whole integrated product remains TRL 4.

Follow-up (2026-12-31): reproduced the locked GEO and Cox runs, evaluated paired uncertainty of the frozen tissue forest and nested response CV. See [follow-up report](docs/validation/TRL5_PROGRESS_2026-12-31.md) and read-only `GET /api/v1/real-data/molecular-followup`.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📧 Contact

- **Email:** support@inescape.com
- **Documentation:** https://docs.inescape.com
- **Issues:** https://github.com/inescape/issues

## 🙏 Acknowledgments

We thank everyone who has contributed to the development of this project.

---

**Version:** 1.0.0
**Status:** Under active development - test coverage and security reviews need to be completed before Production deployment
**Last updated:** 2024-12-19

### Additional real-data research — 2026-12-31

Four new GEO cohorts, a platform annotation and the author-shared EEC-2022 archive were downloaded and hash-locked; aggregate research models and lesion localization were evaluated. See [additional research report](docs/validation/TRL5_ADDITIONAL_REAL_DATA_2026-12-31.md) and read-only `GET /api/v1/real-data/additional-validation`. No patient-level diagnostic release or treatment recommendation; whole system TRL stays 4.

### Independent source validation and dedicated classifier — 2026-12-31

New Oita pCR, UGIAD and GastroVision sources acquired and hash-locked. The source-only
pCR RF transport AUC is 0.770 with inadequate sensitivity; threshold optimization
trades it for poor specificity. UGIAD independent image-level lesion-alert performance
shows low specificity. Dedicated internal image classifier achieved 96.9% accuracy,
but cross-source normal stress-test specificity is 1.43%; this does not generalize.
See [external validation report](docs/validation/TRL5_EXTERNAL_REAL_DATA_2026-12-31.md)
and read-only `GET /api/v1/real-data/external-validation`. Whole product TRL 4.
