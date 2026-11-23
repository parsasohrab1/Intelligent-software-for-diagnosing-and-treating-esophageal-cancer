# Troubleshooting Guide: No Data in the Tabs

## Problem

All tabs in the sidebar have no data:
- Dashboard has no data
- Patients has no data
- Data generation has no data
- ML model has no data
- MRI report has no data

## Causes

1. **The Backend is not running**
2. **Docker services (PostgreSQL) are not running**
3. **The Database is empty (no data has been generated)**
4. **The Frontend cannot connect to the Backend**

## Step-by-step solution

### Step 1: Start the Docker Services

```powershell
# Check Docker
docker ps

# Start the Docker services
docker-compose up -d

# Check the status
docker ps
```

**Note:** The PostgreSQL container must be running.

### Step 2: Start the Backend

```powershell
# In a new Terminal
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

**Or from the script:**
```powershell
.\scripts\start_backend.ps1
```

**Check:**
```powershell
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/health"
```

### Step 3: Generate data

#### Option A: Using the API (recommended)

```powershell
$body = @{
    n_patients = 100
    cancer_ratio = 0.4
    save_to_db = $true
    seed = 42
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/synthetic-data/generate" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body `
  -TimeoutSec 300
```

#### Option B: Using the Script

```powershell
.\scripts\generate_all_data.ps1
```

#### Option C: Using the Frontend

1. Go to the **Data Generation** page: http://localhost:3000/data-generation
2. Enter the number of patients (for example 100)
3. Set the Cancer ratio (for example 0.4)
4. **Important:** Check **Save to Database**
5. Click **Generate Data**

### Step 4: Check the generated data

```powershell
# Check Patients
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/patients"

# Check MRI Images
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/imaging/mri"

# Check MRI Reports
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/imaging/mri/reports"
```

### Step 5: Refresh Frontend

1. **Hard Refresh:** `Ctrl + F5`
2. Or close the Browser and reopen it
3. Or restart the Frontend

## Using the integrated Script

```powershell
.\scripts\start_all.ps1
```

This script:
- Starts the Docker services
- Starts the Backend
- Starts the Frontend

**But it does not generate data!** You must generate the data after startup.

## Checklist

Before checking the Frontend, make sure:

- [ ] The Docker services are running (`docker ps`)
- [ ] The Backend is running (port 8001)
- [ ] The Frontend is running (port 3000)
- [ ] Data exists in the database
- [ ] The API endpoints work
- [ ] Frontend `.env` is correct (`VITE_API_BASE_URL=http://127.0.0.1:8001/api/v1`)

## Troubleshooting

### Problem 1: The Backend does not start

**Causes:**
- The Docker services are not running
- Port 8001 is in use
- Dependencies are not installed

**Solution:**
```powershell
# 1. Check Docker
docker ps

# 2. Start Docker
docker-compose up -d

# 3. Check the port
netstat -ano | findstr :8001

# 4. Start the Backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

### Problem 2: Data is not generated

**Causes:**
- The Backend is not running
- Database connection error
- The API endpoint has a problem

**Solution:**
```powershell
# 1. Check the Backend
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/health"

# 2. Check the Database
docker ps | Select-String postgres

# 3. Generate data with the API
$body = @{ n_patients = 100; cancer_ratio = 0.4; save_to_db = $true } | ConvertTo-Json
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/synthetic-data/generate" -Method POST -ContentType "application/json" -Body $body
```

### Problem 3: The Frontend does not see data

**Causes:**
- The API URL is wrong
- CORS issue
- Browser cache

**Solution:**
1. Check `frontend/.env`:
   ```
   VITE_API_BASE_URL=http://127.0.0.1:8001/api/v1
   ```

2. Restart the Frontend

3. Clear the Browser cache:
   - `Ctrl + Shift + Delete`
   - Or Hard Refresh: `Ctrl + F5`

4. Check Browser DevTools (F12):
   - Console tab: Errors
   - Network tab: API requests

## Quick commands

### Full startup (3 Terminals)

**Terminal 1 - Docker:**
```powershell
docker-compose up -d
```

**Terminal 2 - Backend:**
```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

**Terminal 3 - Frontend:**
```powershell
cd frontend
npm run dev
```

**Terminal 4 - Generate data:**
```powershell
$body = @{ n_patients = 100; cancer_ratio = 0.4; save_to_db = $true } | ConvertTo-Json
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/synthetic-data/generate" -Method POST -ContentType "application/json" -Body $body
```

## After generating data

1. **Dashboard:** http://localhost:3000/dashboard
   - The number of patients should be displayed

2. **Patients:** http://localhost:3000/patients
   - The list of patients should be displayed

3. **Data Generation:** http://localhost:3000/data-generation
   - You can generate more data

4. **ML Models:** http://localhost:3000/ml-models
   - If you have trained a model, it is displayed

5. **MRI Report:** http://localhost:3000/mri
   - MRI images and reports should be displayed

## Important Notes

1. **Always start Docker first**
2. **Then start the Backend**
3. **Then generate data**
4. **Finally refresh the Frontend**

5. **Important:** On the Data Generation page, be sure to enable **Save to Database**!

## If it still does not work

1. Check all the logs
2. Check Browser DevTools
3. Test the API endpoints directly
4. Check the Database directly

