# 🚀 Start Here - INEsCape MVP

## Welcome!

This file is a quick guide to getting started with the INEsCape MVP.

## ⚡ Quick start (5 minutes)

### 1. Install the prerequisites

```bash
# Check the versions
python --version  # must be 3.11+
docker --version
```

### 2. Setup

```bash
# Clone and install
git clone <repository-url>
cd Intelligent-software-for-diagnosing-and-treating-esophageal-cancer
pip install -r requirements.txt

# Start the services
docker-compose up -d

# Initialize
python scripts/init_database.py
python scripts/create_admin_user.py --username admin --email admin@example.com --password admin123

# Start server
python scripts/run_server.py
```

### 3. Test

```bash
# Health check
curl http://localhost:8000/api/v1/health

# API Documentation
# Open http://localhost:8000/docs in the browser
```

## 📚 Documentation

### For a quick start:
- **[QUICK_START_MVP.md](QUICK_START_MVP.md)** - 5-minute guide
- **[MVP_GUIDE.md](MVP_GUIDE.md)** - Complete MVP guide

### For usage:
- **[README.md](README.md)** - Main documentation
- **[docs/USER_MANUAL.md](docs/USER_MANUAL.md)** - User manual
- **[docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)** - API documentation

### For deployment:
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Deployment guide
- **[docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)** - Complete guide

## 🎯 MVP capabilities

✅ Synthetic data generation
✅ ML models (Random Forest, Logistic Regression)
✅ Clinical decision support
✅ Web user interface
✅ Security and authentication

## 🔑 Access

- **API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Frontend:** http://localhost:3000 (if installed)

**Default Credentials:**
- Username: `admin`
- Password: `admin123`

## 🎮 Usage example

```python
# Generate data
from app.services.synthetic_data_generator import EsophagealCancerSyntheticData
generator = EsophagealCancerSyntheticData()
data = generator.generate_complete_dataset(n_patients=100)

# Risk prediction
from app.services.cds.risk_predictor import RiskPredictor
predictor = RiskPredictor()
risk = predictor.calculate_risk_score({"age": 65, "gender": "Male", "smoking": True})
```

## 📞 Help

- Documentation: `docs/` directory
- Issues: Create issue in repository
- Email: support@inescape.com

---

**Ready to get started?** See [QUICK_START_MVP.md](QUICK_START_MVP.md)! 🚀
