# Server Startup Guide

## Problem: ERR_CONNECTION_REFUSED or ERR_FAILED

This error occurs when the Backend is not running or is not responding properly.

## Solution: Manual startup

### Step 1: Starting the Backend

In a new PowerShell terminal:

```powershell
# Make sure you are in the project directory
cd "C:\Users\asus\Documents\companies\ithub\AI\products\clones\cancer diagnosing\Intelligent-software-for-diagnosing-and-treating-esophageal-cancer"

# Start the Backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

**Note:** You should see the following message:
```
INFO:     Uvicorn running on http://0.0.0.0:8001 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Application startup complete.
```

### Step 2: Starting the Frontend

In another PowerShell terminal:

```powershell
# Go to the frontend directory
cd frontend

# Start the Frontend
npm run dev
```

**Note:** You should see the following message:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3000/
```

### Step 3: Checking

1. Check the Backend: http://localhost:8001/health
   - You should see `{"status":"healthy",...}`

2. Check the Frontend: http://localhost:3000
   - The Dashboard should open

3. Check the browser console (F12):
   - If you see an ERR_FAILED error, the Backend is not running
   - If you see a 500 error, PostgreSQL is not running

## Common Problems

### The Backend does not start
- Check that Python is installed: `python --version`
- Check that the dependencies are installed: `pip install -r requirements.txt`
- Check that port 8001 is free

### The Frontend does not connect to the Backend
- Check that the Backend is running on port 8001
- Check that the Frontend uses `/api/v1` (not `http://localhost:8001/api/v1`)
- Restart the Frontend

### 500 error from the API
- PostgreSQL must be running:
  ```powershell
  docker-compose up -d postgres
  ```
- Wait 30 seconds for PostgreSQL to be ready
- Restart the Backend

## Quick commands

```powershell
# Start everything
# Terminal 1:
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload

# Terminal 2:
cd frontend
npm run dev

# Terminal 3 (if PostgreSQL is needed):
docker-compose up -d postgres
```

