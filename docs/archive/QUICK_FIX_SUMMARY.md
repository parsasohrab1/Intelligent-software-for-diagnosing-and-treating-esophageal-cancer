# Dashboard Fix Guide

## Problem
The Dashboard and Patients data were not displayed in the Frontend.

## Cause
1. Apache was running on port 8000
2. Redis/MongoDB was unavailable, which caused a 500 error

## Solutions applied

### 1. Changing the Backend port
- The Backend was changed from port 8000 to **8001**
- Updated files:
  - `frontend/vite.config.ts` - proxy to port 8001
  - `frontend/src/services/api.ts` - baseURL to port 8001

### 2. Fixing the Cache problem
- `app/core/cache.py` - now works without Redis
- `app/core/redis_client.py` - returns None if Redis is unavailable

## Next steps

### 1. Restart Frontend
```powershell
cd frontend
# If it is running, press Ctrl+C
npm run dev
```

### 2. Check the Backend
The Backend should be running on port 8001:
```powershell
python scripts/run_server.py
# or
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### 3. Accessing the Dashboard
- Frontend: http://localhost:3000
- Backend API: http://localhost:8001
- API Docs: http://localhost:8001/docs

## Database status
- ✅ 50 patients exist in the database
- ✅ PostgreSQL is running (Docker)

## Notes
- If Redis/MongoDB is unavailable, the cache is disabled but the API works
- The Frontend must be restarted for the port changes to take effect

