# Troubleshooting Guide: Data Not Displayed in the Dashboard

## Problem

Data is not displayed in the Dashboard or is empty.

## Possible causes

1. **The Backend is not running**
2. **API endpoints are not available**
3. **The Frontend cannot connect to the Backend**
4. **The Database is empty (there is no data)**
5. **The API Base URL is wrong**
6. **CORS issue**

## Step-by-step solutions

### Step 1: Check the Backend

```powershell
# Test the Health endpoint
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/health"

# If it gives an error, start the Backend:
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

### Step 2: Check the API Endpoints

```powershell
# Patients
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/patients"

# Data Collection
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/data-collection/metadata/statistics"

# ML Models
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/ml-models/models"
```

### Step 3: Check the Frontend Configuration

```powershell
# Check the .env file
Get-Content frontend/.env

# If it does not exist, create it:
Set-Content -Path "frontend/.env" -Value "VITE_API_BASE_URL=http://127.0.0.1:8001/api/v1"
```

**Important:** After changing `.env`, restart the Frontend!

### Step 4: Check the Database

```powershell
# Check that data exists
python scripts/check_mri_data.py

# If it is empty, generate it:
python scripts/generate_and_display_mri_data.py
```

### Step 5: Check the Browser

1. **Open DevTools (F12)**
2. **Console tab:**
   - Check for JavaScript errors
   - Check for API errors
3. **Network tab:**
   - Check the request to `/api/v1/patients`
   - Check the status code
   - Check the response
4. **Hard Refresh:**
   - `Ctrl + F5` or `Ctrl + Shift + R`

## Using the Script

```powershell
.\scripts\fix_dashboard_data.ps1
```

This script automatically:
- Checks the Backend
- Tests the API endpoints
- Checks/creates the Frontend .env
- Checks the Database data

## Common Problems

### Problem 1: "Network Error" or "Failed to fetch"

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

### Problem 2: "404 Not Found"

**Cause:** The API endpoint is wrong or the route is not registered

**Solution:**
```powershell
# Check the routes in Swagger UI
Start-Process "http://127.0.0.1:8001/docs"
```

### Problem 3: "CORS Error"

**Cause:** The CORS configuration has a problem

**Solution:**
- Check `app/main.py` for the CORS settings
- Check `settings.CORS_ORIGINS` in `app/core/config.py`
- It must include `http://localhost:3000`

### Problem 4: The Dashboard is empty but the API works

**Cause:**
- The Frontend component has a problem
- The data format is wrong
- Error handling has a problem

**Solution:**
1. Check the Browser DevTools
2. Check the Console errors
3. Check the Network tab
4. Check the response data

### Problem 5: "0" for all statistics

**Cause:** The Database is empty

**Solution:**
```powershell
# Generate data
python scripts/generate_and_display_mri_data.py
```

## Improvements made

### Dashboard Component

1. **Better Error Handling:**
   - `.catch()` for each API call
   - Default values in case of error

2. **Cancer Patients Calculation:**
   - Uses the `has_cancer` field
   - Calculated automatically

3. **Data Validation:**
   - Checks that data is an array
   - Fallback values in case of undefined

## Checklist

- [ ] The Backend is running (port 8001)
- [ ] The Frontend is running (port 3000)
- [ ] `frontend/.env` exists and is correct
- [ ] The API endpoints work
- [ ] The Database has data
- [ ] Browser DevTools shows no errors
- [ ] Network requests are successful
- [ ] CORS settings are correct

## Final test

```powershell
# 1. Backend Health
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/health"

# 2. Patients Data
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/patients"

# 3. Frontend
Start-Process "http://localhost:3000"
```

## If it still does not work

1. Check all the logs (Backend and Frontend)
2. Check Browser DevTools
3. Check the Database directly
4. Test the API directly (Postman or curl)
5. Check the Frontend code

## Important Notes

1. **Always use `http://`** (not `https://`)
2. **The Backend is on `127.0.0.1`** (not `localhost`)
3. **The Frontend is on `localhost`**
4. **After changing `.env`, restart the Frontend**
5. **Hard Refresh after changes**

