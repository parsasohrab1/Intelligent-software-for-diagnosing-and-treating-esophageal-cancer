# 🚀 INEsCape MVP - Complete Guide

## 🎯 What is an MVP?

The **Minimum Viable Product (MVP)** is a minimal, usable version of INEsCape that includes all the core capabilities to get started.

## ✨ MVP capabilities

### ✅ Included in the MVP

1. **🔬 Synthetic data generation**
   - Generating 100-1000 realistic data samples
   - Automatic Validation
   - Export to CSV/JSON

2. **🤖 Machine learning models**
   - Random Forest
   - Logistic Regression
   - Training and evaluation
   - Model registry

3. **🏥 Clinical Decision Support (CDS)**
   - Cancer risk prediction
   - Treatment recommendations
   - Prognosis scoring

4. **🎨 Web user interface**
   - Interactive Dashboard
   - Interface for data generation
   - Interface for the CDS

5. **🔒 Basic security**
   - Authentication with JWT
   - Role-based access control
   - Audit logging

## 🚀 Quick installation and setup

### Prerequisites

```bash
# Check the versions
python --version  # must be 3.11+
docker --version
docker-compose --version
```

### Installation in 5 minutes

```bash
# 1. Clone repository
git clone <repository-url>
cd Intelligent-software-for-diagnosing-and-treating-esophageal-cancer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start services
docker-compose up -d

# 4. Wait for services (30 seconds)
sleep 30

# 5. Initialize
python scripts/init_database.py
python scripts/create_admin_user.py --username admin --email admin@example.com --password admin123

# 6. Start server
python scripts/run_server.py
```

### Access

- **API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Frontend:** http://localhost:3000 (if installed)

## 🎮 Using the MVP

### Example 1: Generating synthetic data

```python
from app.services.synthetic_data_generator import EsophagealCancerSyntheticData

generator = EsophagealCancerSyntheticData()
data = generator.generate_complete_dataset(n_patients=100, cancer_ratio=0.3)
data.to_csv("data.csv", index=False)
print(f"Generated {len(data)} patients")
```

### Example 2: Training a model

```python
from app.services.ml_training import MLTrainingPipeline
import pandas as pd

# Load data
data = pd.read_csv("data.csv")

# Train model
pipeline = MLTrainingPipeline()
X_train, y_train, X_val, y_val, X_test, y_test = pipeline.prepare_data(data, "has_cancer")
pipeline.train_model("RandomForest", X_train, y_train, X_val, y_val)

# Evaluate
metrics = pipeline.evaluate_model("RandomForest", X_test, y_test)
print(f"Accuracy: {metrics['accuracy']:.3f}")
```

### Example 3: Using the CDS

```python
from app.services.cds.risk_predictor import RiskPredictor
from app.services.cds.treatment_recommender import TreatmentRecommender

# Risk prediction
predictor = RiskPredictor()
risk = predictor.calculate_risk_score({
    "age": 65,
    "gender": "Male",
    "smoking": True,
    "gerd": True
})
print(f"Risk Score: {risk['risk_score']:.3f}")

# Treatment recommendation
recommender = TreatmentRecommender()
treatments = recommender.recommend_treatment(
    {"age": 65, "gender": "Male"},
    {"t_stage": "T3", "n_stage": "N1", "m_stage": "M0"}
)
print(f"Found {len(treatments['recommendations'])} recommendations")
```

### Example 4: Using the API

```bash
# 1. Login
TOKEN=$(curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123" | jq -r '.access_token')

# 2. Generate data
curl -X POST "http://localhost:8000/api/v1/synthetic-data/generate" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"n_patients": 100, "cancer_ratio": 0.3}'

# 3. Risk prediction
curl -X POST "http://localhost:8000/api/v1/cds/risk-prediction" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"patient_data": {"age": 65, "gender": "Male", "smoking": true}}'
```

## 📊 Complete Demo Workflow

```python
# Complete MVP workflow
import pandas as pd
from app.services.synthetic_data_generator import EsophagealCancerSyntheticData
from app.services.ml_training import MLTrainingPipeline
from app.services.cds.risk_predictor import RiskPredictor
from app.services.cds.treatment_recommender import TreatmentRecommender

print("=== INEsCape MVP Demo ===\n")

# Step 1: Generate synthetic data
print("1. Generating synthetic data...")
generator = EsophagealCancerSyntheticData()
data = generator.generate_complete_dataset(n_patients=500, cancer_ratio=0.3)
print(f"   ✅ Generated {len(data)} patients")
print(f"   ✅ Cancer patients: {data['has_cancer'].sum()}")
print(f"   ✅ Normal patients: {(~data['has_cancer']).sum()}\n")

# Step 2: Train ML model
print("2. Training ML model...")
pipeline = MLTrainingPipeline(experiment_name="mvp_demo")
X_train, y_train, X_val, y_val, X_test, y_test = pipeline.prepare_data(
    data, "has_cancer"
)
pipeline.train_model("RandomForest", X_train, y_train, X_val, y_val)
metrics = pipeline.evaluate_model("RandomForest", X_test, y_test)
print(f"   ✅ Model trained")
print(f"   ✅ Accuracy: {metrics['accuracy']:.3f}")
print(f"   ✅ ROC AUC: {metrics.get('roc_auc', 0):.3f}\n")

# Step 3: Risk prediction
print("3. Risk prediction...")
predictor = RiskPredictor()
risk = predictor.calculate_risk_score({
    "age": 65,
    "gender": "Male",
    "smoking": True,
    "gerd": True,
    "barretts_esophagus": True
})
print(f"   ✅ Risk Score: {risk['risk_score']:.3f}")
print(f"   ✅ Risk Category: {risk['risk_category']}")
print(f"   ✅ Recommendation: {risk['recommendation']}\n")

# Step 4: Treatment recommendation
print("4. Treatment recommendation...")
recommender = TreatmentRecommender()
treatments = recommender.recommend_treatment(
    {"age": 65, "gender": "Male"},
    {
        "cancer_type": "adenocarcinoma",
        "t_stage": "T3",
        "n_stage": "N1",
        "m_stage": "M0",
        "pdl1_status": "Positive"
    }
)
print(f"   ✅ Found {len(treatments['recommendations'])} recommendations")
for i, rec in enumerate(treatments['recommendations'][:3], 1):
    print(f"   {i}. {rec['type']}: {rec['regimen']}")

print("\n=== Demo Complete ===")
```

## 🧪 Testing the MVP

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Run tests
pytest tests/ -v

# Load test
python scripts/load_test.py --url http://localhost:8000 --endpoint /api/v1/health
```

## 📈 MVP success metrics

- ✅ System health check passing
- ✅ Synthetic data generation working
- ✅ ML model training successful (Accuracy > 0.8)
- ✅ CDS predictions accurate
- ✅ API response time < 2s
- ✅ Frontend accessible (if installed)
- ✅ Authentication working

## 🔧 Troubleshooting

### Problem: The Services do not start

```bash
# Check Docker
docker ps

# Restart
docker-compose restart

# Check logs
docker-compose logs
```

### Problem: Database connection failed

```bash
# Check services
python scripts/check_services.py

# Reinitialize
python scripts/init_database.py
```

### Problem: Import errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## 📚 More documentation

- [Quick Start Guide](QUICK_START_MVP.md) - 5-minute guide
- [Full README](README.md) - Complete documentation
- [API Documentation](docs/API_DOCUMENTATION.md) - API documentation
- [User Manual](docs/USER_MANUAL.md) - User manual
- [Deployment Guide](DEPLOYMENT.md) - Deployment guide

## 🎯 Next Steps

After the MVP, you can:

1. **Real data collection** from TCGA/GEO
2. **Advanced models** (Neural Networks)
3. **Advanced CDS** (Clinical trial matching)
4. Advanced **Analytics**
5. **Mobile app**

## 🎉 Summary

The MVP includes:
- ✅ Synthetic data generation
- ✅ Basic ML models
- ✅ Basic CDS
- ✅ User interface
- ✅ Security

**The MVP is ready for use!** 🚀

---

**MVP version:** 1.0.0
**Status:** ✅ Production Ready
**Date:** 2024-12-19
