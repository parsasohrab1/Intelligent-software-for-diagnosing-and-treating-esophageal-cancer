# Complete System Setup Guide

This document contains all the steps for setting up the system.

## ✅ Setup steps

### 1. Migration: Creating the database tables ✅

#### Method 1: Using the Script

**Windows (PowerShell):**
```powershell
.\scripts\run_migrations.ps1
```

**Linux/Mac:**
```bash
chmod +x scripts/run_migrations.sh
./scripts/run_migrations.sh
```

#### Method 2: Manually

```bash
# Create the initial migration
alembic revision --autogenerate -m "Initial migration: Create all tables"

# Apply migrations
alembic upgrade head
```

#### Checking

```bash
# Check the migration status
alembic current

# View the history
alembic history
```

---

### 2. Initial Setup: Importing the initial data ✅

#### Running the Script

```bash
python scripts/seed_initial_data.py
```

This script:
- ✅ Creates the tables (if they do not exist)
- ✅ Creates the initial users (admin, doctor, radiologist, nurse, researcher)
- ✅ Imports 50 sample patients
- ✅ Creates the initial compliance data

#### Default users

| Username | Password | Role |
|----------|----------|------|
| admin | admin123 | Admin |
| doctor1 | doctor123 | Physician |
| radiologist1 | radio123 | Radiologist |
| nurse1 | nurse123 | Nurse |
| researcher1 | research123 | Researcher |

⚠️ **Important:** Be sure to change the passwords in production!

---

### 3. Training: Training the team ✅

#### Creating the training modules

```bash
python scripts/create_initial_training_modules.py
```

This script creates the following modules:
1. System introduction (30 minutes)
2. Patient management (45 minutes)
3. Medical image analysis (60 minutes)
4. Clinical decision support (45 minutes)
5. Real-Time surgical guidance (60 minutes)
6. Security and privacy (30 minutes)
7. Using the API (90 minutes)

#### Using the training system

**API Endpoints:**
- `GET /api/v1/training/modules` - List the modules
- `POST /api/v1/training/enroll` - Enroll in a module
- `GET /api/v1/training/progress` - User progress
- `POST /api/v1/training/update-progress` - Update progress
- `POST /api/v1/training/complete` - Complete training

**Usage example:**
```python
# Enroll in a module
POST /api/v1/training/enroll
{
  "module_id": "TRAIN_system_overview_20241219_120000"
}

# Update progress
POST /api/v1/training/update-progress
{
  "enrollment_id": "ENR_user123_...",
  "progress_percentage": 50,
  "status": "in_progress"
}
```

---

### 4. Documentation: Completing the user documentation ✅

#### Available documentation

1. **User guide** (`docs/USER_GUIDE.md`)
   - Getting started
   - Patient management
   - Image analysis
   - Using the CDS
   - Surgical guidance

2. **Administration guide** (`docs/ADMIN_GUIDE.md`)
   - Installation and setup
   - Database management
   - Migration
   - Configuration

3. **Training guide** (`docs/TRAINING_GUIDE.md`)
   - Training modules
   - Training program
   - Exams

4. **API documentation** (`/docs`)
   - Swagger UI at `/docs`
   - ReDoc at `/redoc`

#### Specialized documentation

- `docs/DATA_SECURITY.md` - Data security
- `docs/REGULATORY_COMPLIANCE.md` - Regulatory compliance
- `docs/REALTIME_PROCESSING.md` - Real-Time processing
- `docs/MLOPS_CICD_PIPELINE.md` - MLOps
- `docs/CLINICAL_INTEGRATION.md` - Clinical integration
- `docs/EXPLAINABLE_AI.md` - Explainable AI
- `docs/TREATMENT_RESPONSE_PREDICTION.md` - Treatment response prediction
- `docs/SURGICAL_GUIDANCE.md` - Surgical guidance
- `docs/MULTIMODAL_FUSION.md` - Multimodal fusion
- `docs/FEW_SHOT_LEARNING.md` - Few-Shot Learning

---

## 🚀 Quick Start

### All steps in one command

**Windows:**
```powershell
# 1. Migration
.\scripts\run_migrations.ps1

# 2. Seed data
python scripts/seed_initial_data.py

# 3. Training modules
python scripts/create_initial_training_modules.py

# 4. Start server
uvicorn app.main:app --reload
```

**Linux/Mac:**
```bash
# 1. Migration
./scripts/run_migrations.sh

# 2. Seed data
python scripts/seed_initial_data.py

# 3. Training modules
python scripts/create_initial_training_modules.py

# 4. Start server
uvicorn app.main:app --reload
```

---

## ✅ Verifying the setup

### 1. Checking the database

```bash
# Connect to the database
psql -U username -d inescape_db

# Check the tables
\dt

# Check the users
SELECT username, role FROM users;

# Check the patients
SELECT COUNT(*) FROM patients;
```

### 2. Checking the API

```bash
# Health check
curl http://localhost:8000/api/v1/health

# API Documentation
open http://localhost:8000/docs
```

### 3. Checking the training

```bash
# List the modules
curl -X GET "http://localhost:8000/api/v1/training/modules" \
  -H "Authorization: Bearer <token>"
```

---

## 📋 Setup Checklist

- [ ] Install dependencies (`pip install -r requirements.txt`)
- [ ] Configure `.env`
- [ ] Run migrations (`alembic upgrade head`)
- [ ] Seed the initial data (`python scripts/seed_initial_data.py`)
- [ ] Create the training modules (`python scripts/create_initial_training_modules.py`)
- [ ] Change the default passwords
- [ ] Check the Health Check
- [ ] Check the API Documentation
- [ ] Test login with various users
- [ ] Check the permissions

---

## 🆘 Troubleshooting

### Problem: Migration does not run

**Solution:**
1. Check the database connection in `.env`
2. Check that Alembic exists: `pip install alembic`
3. Check the `alembic.ini` file

### Problem: The initial data is not imported

**Solution:**
1. Check the logs
2. Check the database connection
3. Run manually: `python scripts/seed_initial_data.py`

### Problem: The training modules are not created

**Solution:**
1. Check the `training_modules` and `training_enrollments` tables
2. Run manually: `python scripts/create_initial_training_modules.py`

---

## 📞 Support

For problems and questions:
- Check the documentation
- Check the logs
- Contact the development team

---

**Creation date:** 2024-12-19
**Status:** ✅ Completed

