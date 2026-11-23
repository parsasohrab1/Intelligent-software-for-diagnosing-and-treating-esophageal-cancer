# Troubleshooting: Failed to Load MRI Data

## Problem: "Failed to load MRI data"

This error usually occurs for these reasons:
1. There is no MRI data in the database
2. The Backend is not running
3. The API endpoint is not available
4. A problem in the Frontend's connection to the Backend

## Quick solutions

### 1. Check that data exists

```powershell
# Check the MRI data in the database
python scripts/check_mri_data.py
```

### 2. Generate MRI data

#### Option A: Using the Script (directly in the Database)

```powershell
python scripts/generate_and_display_mri_data.py
```

This script:
- Generates synthetic data
- Includes MRI images
- Saves directly in the database

#### Option B: Using the API

```powershell
# With curl
curl -X POST http://127.0.0.1:8001/api/v1/synthetic-data/generate `
  -H "Content-Type: application/json" `
  -d '{"n_patients": 50, "cancer_ratio": 0.4, "save_to_db": true}'

# Or with PowerShell
$body = @{
    n_patients = 50
    cancer_ratio = 0.4
    save_to_db = $true
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/synthetic-data/generate" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body
```

#### Option C: Using the API-based Script

```powershell
python scripts/generate_mri_data.py
```

### 3. Check the Backend

```powershell
# Test the Health endpoint
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/health"

# Test the MRI endpoint
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/imaging/mri"

# Test the Reports endpoint
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/imaging/mri/reports"
```

### 4. Check the Frontend

In the Browser DevTools (F12):
1. **Console tab:** Check for errors
2. **Network tab:** 
   - Check the request to `/api/v1/imaging/mri/reports`
   - Check the status code
   - Check the response

## Common Problems

### Problem 1: "No MRI data found"

**Cause:** There is no MRI data in the database

**Solution:**
```powershell
# Generate data
python scripts/generate_and_display_mri_data.py
```

### Problem 2: "Network Error" or "Failed to fetch"

**Cause:** The Backend is not running or the Frontend cannot connect to it

**Solution:**
```powershell
# 1. Check the Backend
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/health"

# 2. Start the Backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001

# 3. Check the API URL in frontend/.env
# It should be: VITE_API_BASE_URL=http://127.0.0.1:8001/api/v1
```

### Problem 3: "404 Not Found"

**Cause:** The API endpoint is wrong or the route is not registered

**Solution:**
```powershell
# Check the routes
Invoke-WebRequest -Uri "http://127.0.0.1:8001/docs"
# In Swagger UI, check the /api/v1/imaging/mri/reports endpoint
```

### Problem 4: "CORS Error"

**Cause:** The CORS configuration has a problem

**Solution:**
- Check `app/main.py` for the CORS settings
- Check `settings.CORS_ORIGINS` in `app/core/config.py`

### Problem 5: "Database connection error"

**Cause:** The Docker services are not running

**Solution:**
```powershell
# Start the Docker services
docker-compose up -d

# Check the services
docker ps
```

## Full check

### Step 1: Check the Database

```powershell
python scripts/check_mri_data.py
```

### Step 2: Check the Backend API

```powershell
# Health check
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/health"

# MRI endpoint
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/imaging/mri"

# Reports endpoint
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/imaging/mri/reports"
```

### Step 3: Check the Frontend

1. Open the Browser DevTools (F12)
2. Check the Console tab
3. Check the Network tab
4. Check the request to `/api/v1/imaging/mri/reports`

### Step 4: Generate data (if needed)

```powershell
python scripts/generate_and_display_mri_data.py
```

## API Endpoints

### GET `/api/v1/imaging/mri`
List of all MRI images

### GET `/api/v1/imaging/mri/reports`
List of all MRI reports with patient details

### GET `/api/v1/imaging/mri/{image_id}`
A specific MRI image

### GET `/api/v1/imaging/mri/{image_id}/report`
A specific MRI report with patient details

## Frontend Code

The Frontend uses this endpoint:
```typescript
// frontend/src/pages/MRIDashboard.tsx
const response = await api.get('/imaging/mri/reports', { params })
```

which is converted to this URL:
```
http://127.0.0.1:8001/api/v1/imaging/mri/reports
```

## Checklist

- [ ] The Docker services are running
- [ ] The Backend is running (port 8001)
- [ ] The Frontend is running (port 3000)
- [ ] MRI data exists in the database
- [ ] The API endpoint works
- [ ] The Frontend can connect to the Backend
- [ ] The CORS settings are correct

## If it still does not work

1. Check all the logs (Backend and Frontend)
2. Check Browser DevTools
3. Check the Database directly
4. Test the API directly (Postman or curl)
5. Check the Frontend code

