# Backend Startup Guide

## Problem
The Dashboard does not display data because the Backend is not running.

## Solution

### 1. Starting the Backend

In a PowerShell terminal, run the following command:

```powershell
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
```

Or:

```powershell
python scripts/run_server.py
```

**Note:** If you use `scripts/run_server.py`, you must change the port to 8001 in `app/core/config.py` or run directly with uvicorn.

### 2. Checking the Backend status

After starting, you should see the following message:
```
INFO:     Uvicorn running on http://0.0.0.0:8001 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### 3. Testing the Backend

In another terminal, run the following command:

```powershell
python -c "import requests; r = requests.get('http://localhost:8001/api/v1/patients/'); print('Status:', r.status_code); print('Count:', len(r.json()) if r.status_code == 200 else 0)"
```

You should see `Status: 200` and `Count: 50`.

### 4. Restart Frontend

If the Frontend is running, stop it (Ctrl+C) and run it again:

```powershell
cd frontend
npm run dev
```

### 5. Checking the Dashboard

Go to http://localhost:3000 and check the Dashboard.

## Possible problems

### The Backend does not start
- Check that PostgreSQL is running: `docker-compose ps`
- Check that port 8001 is free
- Check the error logs

### 500 error from the API
- Check whether Redis/MongoDB are unavailable (this is OK, the cache is disabled)
- Check that PostgreSQL is running

### The Frontend does not receive data
- Open the browser console (F12) and check the errors
- Check that the Backend is running on port 8001
- Check that `frontend/vite.config.ts` and `frontend/src/services/api.ts` point to port 8001

