# Complete System Setup Guide

This comprehensive guide is for the complete setup of the system.

## 🚀 Quick Start

### All steps in one command

**Windows PowerShell:**
```powershell
# 1. Migration
.\scripts\run_migrations.ps1

# 2. Seed initial data
python scripts/seed_initial_data.py

# 3. Create training modules
python scripts/create_initial_training_modules.py

# 4. Start server
uvicorn app.main:app --reload
```

**Linux/Mac:**
```bash
# 1. Migration
chmod +x scripts/run_migrations.sh
./scripts/run_migrations.sh

# 2. Seed initial data
python scripts/seed_initial_data.py

# 3. Create training modules
python scripts/create_initial_training_modules.py

# 4. Start server
uvicorn app.main:app --reload
```

---

## 📋 Detailed steps

### 1. Migration: Creating the database tables

#### Prerequisites
- PostgreSQL or SQLite
- Alembic installed: `pip install alembic`

#### Running

**Method 1: Using the Script**
```bash
# Windows
.\scripts\run_migrations.ps1

# Linux/Mac
./scripts/run_migrations.sh
```

**Method 2: Manually**
```bash
# Create the initial migration
alembic revision --autogenerate -m "Initial migration: Create all tables"

# Apply migrations
alembic upgrade head
```

#### Checking
```bash
# Current status
alembic current

# History
alembic history
```

---

### 2. Initial Setup: Importing the initial data

#### Running
```bash
python scripts/seed_initial_data.py
```

#### What is created?

**Users:**
- `admin` / `admin123` (Admin)
- `doctor1` / `doctor123` (Physician)
- `radiologist1` / `radio123` (Radiologist)
- `nurse1` / `nurse123` (Nurse)
- `researcher1` / `research123` (Researcher)

**Data:**
- 50 sample patients
- Clinical data
- Lab results
- Medical images
- Compliance data

⚠️ **Important:** Be sure to change the passwords in production!

---

### 3. Training: Training the team

#### Creating the training modules
```bash
python scripts/create_initial_training_modules.py
```

#### Modules created

1. **System introduction** (30 minutes)
   - General familiarization with the system
   - Main features

2. **Patient management** (45 minutes)
   - Adding and managing patients
   - Clinical data

3. **Medical image analysis** (60 minutes)
   - Uploading and analyzing images
   - Explainable AI

4. **Clinical decision support** (45 minutes)
   - Risk prediction
   - Treatment recommendations

5. **Real-Time surgical guidance** (60 minutes)
   - Use during surgery
   - Interpreting results

6. **Security and privacy** (30 minutes)
   - Security principles
   - Compliance with standards

7. **Using the API** (90 minutes)
   - For developers
   - Integration

#### Using the API

```bash
# List the modules
GET /api/v1/training/modules

# Enrollment
POST /api/v1/training/enroll
{
  "module_id": "TRAIN_system_overview_..."
}

# Progress
GET /api/v1/training/progress
```

---

### 4. Documentation: Completing the user documentation

#### Available documentation

**For users:**
- `docs/USER_GUIDE.md` - Complete user guide
- `docs/TRAINING_GUIDE.md` - Training guide

**For administrators:**
- `docs/ADMIN_GUIDE.md` - Administration guide
- `SETUP_COMPLETE.md` - Setup guide

**For developers:**
- `/docs` - Swagger UI
- `/redoc` - ReDoc

**Specialized documentation:**
- `docs/DATA_SECURITY.md`
- `docs/REGULATORY_COMPLIANCE.md`
- `docs/REALTIME_PROCESSING.md`
- `docs/MLOPS_CICD_PIPELINE.md`
- `docs/CLINICAL_INTEGRATION.md`
- `docs/EXPLAINABLE_AI.md`
- `docs/TREATMENT_RESPONSE_PREDICTION.md`
- `docs/SURGICAL_GUIDANCE.md`
- `docs/MULTIMODAL_FUSION.md`
- `docs/FEW_SHOT_LEARNING.md`

---

## ✅ Setup Checklist

- [ ] Install dependencies
- [ ] Configure `.env`
- [ ] Run migrations
- [ ] Seed the initial data
- [ ] Create the training modules
- [ ] Change the passwords
- [ ] Check the Health Check
- [ ] Check the API Documentation
- [ ] Test login
- [ ] Check the permissions

---

## 🔍 Verifying the setup

### 1. Checking the database
```bash
psql -U username -d inescape_db -c "SELECT COUNT(*) FROM users;"
psql -U username -d inescape_db -c "SELECT COUNT(*) FROM patients;"
```

### 2. Checking the API
```bash
curl http://localhost:8000/api/v1/health
```

### 3. Checking the training
```bash
curl -X GET "http://localhost:8000/api/v1/training/modules" \
  -H "Authorization: Bearer <token>"
```

---

## 📞 Support

For problems:
1. Check the documentation
2. Check the logs
3. Contact the development team

---

**Date:** 2024-12-19
**Status:** ✅ Completed

