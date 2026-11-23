# Guide to Generating MRI Data and Displaying It in the Dashboard

## 📋 Setup steps

### Step 1: Start Docker Desktop

1. **Open Docker Desktop**
2. **Wait** until the Docker engine starts (the icon turns green)

### Step 2: Start the Services

```powershell
# Start all Docker services (PostgreSQL, MongoDB, Redis)
docker-compose up -d

# Wait for services to be ready (30 seconds)
timeout /t 30

# Check services status
docker-compose ps
```

### Step 3: Initialize the Database

```powershell
# Initialize database tables
python scripts/init_database.py

# Create admin user (optional)
python scripts/create_admin_user.py --username admin --email admin@example.com --password admin123
```

### Step 4: Generate Synthetic data with MRI

**Method 1: Using the Script (recommended)**

```powershell
python scripts/generate_and_display_mri_data.py
```

**Method 2: Using the API (after starting the server)**

```powershell
# First, start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Then in another terminal, use the API script
python scripts/generate_mri_data.py
```

**Method 3: Using the API directly**

```powershell
# Using curl or Postman
curl -X POST "http://localhost:8000/api/v1/synthetic-data/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "n_patients": 50,
    "cancer_ratio": 0.4,
    "seed": 42,
    "save_to_db": true
  }'
```

### Step 5: Start the FastAPI Server

```powershell
# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or use the script
.\scripts\start_server.ps1
```

### Step 6: Start the Frontend (optional)

```powershell
cd frontend
npm install
npm run dev
```

## ✅ Checking the data

### Checking via the API

```powershell
# Check MRI images
curl http://localhost:8000/api/v1/imaging/mri

# Check MRI reports
curl http://localhost:8000/api/v1/imaging/mri/reports
```

### Checking via the Browser

- **API Docs:** http://localhost:8000/docs
- **MRI API:** http://localhost:8000/api/v1/imaging/mri
- **Frontend Dashboard:** http://localhost:3000/mri (if the frontend is running)

## 🎯 Quick commands (all at once)

```powershell
# 1. Start Docker services
docker-compose up -d

# 2. Wait 30 seconds
timeout /t 30

# 3. Initialize database
python scripts/init_database.py

# 4. Generate data
python scripts/generate_and_display_mri_data.py

# 5. Start server (in new terminal)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📊 Generated data

After generating the data, you will have:

- **50 patients** with complete information
- **40% with cancer** (20 patients)
- **60% without cancer** (30 patients)
- **MRI images** for each patient
- **MRI reports** with findings and impression
- **Measurements:** Tumor Length, Wall Thickness, Lymph Nodes

## 🔍 Troubleshooting

### Error: Connection refused to PostgreSQL

**Solution:**
```powershell
# Check if Docker is running
docker ps

# If not, start Docker Desktop and then:
docker-compose up -d
```

### Error: Port 8000 already in use

**Solution:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or use different port
uvicorn app.main:app --reload --port 8001
```

### Error: No MRI data in dashboard

**Solution:**
1. Check that `save_to_db: true` is in the request
2. Check that the database has been initialized
3. Generate the data again

## 📝 Important notes

1. **Docker Desktop must be running** before anything else
2. **The Services must be fully started** before generating data
3. **The Database must be initialized** before saving data
4. **The Server must be running** to access the API and the Dashboard

