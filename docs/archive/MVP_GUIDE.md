# MVP Guide - INEsCape

## 🎯 What is an MVP?

The MVP (Minimum Viable Product) is a minimal version of INEsCape that includes the core capabilities for initial use.

## ✨ MVP capabilities

### ✅ Included

1. **Synthetic data generation**
   - Generating 100-1000 data samples
   - Basic validation
   - Export to CSV

2. **Basic ML models**
   - Random Forest
   - Logistic Regression
   - Training and evaluation

3. **Basic CDS**
   - Risk prediction
   - Treatment recommendations
   - Prognostic scoring

4. **User interface**
   - Dashboard
   - Data generation interface
   - CDS interface

5. **Basic security**
   - Authentication
   - RBAC
   - Audit logging

### ⏳ Outside the MVP (for later versions)

- Real data collection from TCGA/GEO
- Advanced models (Neural Networks)
- Clinical trial matching
- Advanced analytics
- Mobile app

## 🚀 Quick MVP setup

### Step 1: Install the prerequisites

```bash
# Python 3.11+
python --version

# Docker & Docker Compose
docker --version
docker-compose --version
```

### Step 2: Clone and Setup

```bash
# Clone repository
git clone <repository-url>
cd Intelligent-software-for-diagnosing-and-treating-esophageal-cancer

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Start the Services

```bash
# Start Docker services
docker-compose up -d

# Wait for services to be ready
python scripts/check_services.py

# Initialize database
python scripts/init_database.py
```

### Step 4: Create an Admin User

```bash
python scripts/create_admin_user.py \
  --username admin \
  --email admin@example.com \
  --password admin123
```

### Step 5: Start the Backend

```bash
# Start FastAPI server
python scripts/run_server.py

# Or with uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 6: Start the Frontend (optional)

```bash
cd frontend
npm install
npm run dev
```

## 🎮 Using the MVP

### Scenario 1: Generating synthetic data

```bash
# Via the API
curl -X POST "http://localhost:8000/api/v1/synthetic-data/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "n_patients": 100,
    "cancer_ratio": 0.3,
    "seed": 42,
    "save_to_db": false
  }'

# Or via Python
python scripts/generate_synthetic_data.py \
  --n-patients 100 \
  --cancer-ratio 0.3 \
  --output synthetic_data.csv
```

### Scenario 2: Training a model

```bash
# Via the API
curl -X POST "http://localhost:8000/api/v1/ml-models/train" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "data_path": "synthetic_data.csv",
    "target_column": "has_cancer",
    "model_type": "RandomForest"
  }'

# Or via Python
python scripts/train_model.py \
  --data synthetic_data.csv \
  --target has_cancer \
  --model RandomForest
```

### Scenario 3: Using the CDS

```bash
# Risk Prediction
curl -X POST "http://localhost:8000/api/v1/cds/risk-prediction" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_data": {
      "age": 65,
      "gender": "Male",
      "smoking": true,
      "gerd": true
    }
  }'

# Treatment Recommendation
curl -X POST "http://localhost:8000/api/v1/cds/treatment-recommendation" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_data": {"age": 65, "gender": "Male"},
    "cancer_data": {"t_stage": "T3", "n_stage": "N1", "m_stage": "M0"}
  }'
```

### Scenario 4: Using the Frontend

1. Open http://localhost:3000
2. Log in with credentials
3. Use the Dashboard
4. Generate data from the Data Generation page
5. Use the CDS from the CDS page

## 📊 Demo Workflow

### Complete Workflow for the MVP

```python
# 1. Import libraries
from app.services.synthetic_data_generator import EsophagealCancerSyntheticData
from app.services.ml_training import MLTrainingPipeline
from app.services.cds.risk_predictor import RiskPredictor
from app.services.cds.treatment_recommender import TreatmentRecommender

# 2. Generate synthetic data
generator = EsophagealCancerSyntheticData()
data = generator.generate_complete_dataset(n_patients=500, cancer_ratio=0.3)
data.to_csv("mvp_data.csv", index=False)

# 3. Train ML model
pipeline = MLTrainingPipeline(experiment_name="mvp_experiment")
X_train, y_train, X_val, y_val, X_test, y_test = pipeline.prepare_data(
    data, "has_cancer"
)
pipeline.train_model("RandomForest", X_train, y_train, X_val, y_val)

# 4. Evaluate model
metrics = pipeline.evaluate_model("RandomForest", X_test, y_test)
print(f"Accuracy: {metrics['accuracy']:.3f}")
print(f"ROC AUC: {metrics.get('roc_auc', 0):.3f}")

# 5. Use CDS
predictor = RiskPredictor()
risk = predictor.calculate_risk_score({
    "age": 65,
    "gender": "Male",
    "smoking": True,
    "gerd": True
})
print(f"Risk Score: {risk['risk_score']:.3f}")
print(f"Risk Category: {risk['risk_category']}")

recommender = TreatmentRecommender()
treatments = recommender.recommend_treatment(
    {"age": 65, "gender": "Male"},
    {"t_stage": "T3", "n_stage": "N1", "m_stage": "M0"}
)
print(f"Found {len(treatments['recommendations'])} treatment recommendations")
```

## 🧪 Testing the MVP

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Run tests
pytest tests/ -v

# Load test
python scripts/load_test.py \
  --url http://localhost:8000 \
  --endpoint /api/v1/health \
  --requests 100 \
  --concurrency 10
```

## 📈 MVP success metrics

- ✅ System health check passing
- ✅ Synthetic data generation working
- ✅ ML model training successful
- ✅ CDS predictions accurate
- ✅ API response time < 2s
- ✅ Frontend accessible
- ✅ Authentication working

## 🔧 Troubleshooting MVP

### Problem: The Services do not start

```bash
# Check Docker
docker ps

# Check logs
docker-compose logs

# Restart services
docker-compose restart
```

### Problem: Database connection failed

```bash
# Check PostgreSQL
python scripts/check_services.py

# Reinitialize
python scripts/init_database.py
```

### Problem: API errors

```bash
# Check server logs
tail -f logs/app.log

# Test health endpoint
curl http://localhost:8000/api/v1/health
```

## 📝 Next Steps after the MVP

1. **Real data collection:** Connect to TCGA/GEO
2. **Advanced models:** Neural Networks, Transfer Learning
3. **Advanced CDS:** Clinical trial matching, Nanosystem design
4. **Analytics:** Advanced visualizations, Reports
5. **Mobile App:** iOS/Android applications

## 🎉 MVP summary

The MVP includes:
- ✅ Synthetic data generation
- ✅ Basic ML models
- ✅ Basic CDS
- ✅ User interface
- ✅ Security

**The MVP is ready for use!** 🚀

