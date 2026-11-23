# Troubleshooting: ERR_CONNECTION_REFUSED

## Problem: ERR_CONNECTION_REFUSED

If you see an `ERR_CONNECTION_REFUSED` error, it means that:
- The server is not running
- Or the port is not available

## Quick solutions

### 1. Check the Servers status

```powershell
# Check the ports
Get-NetTCPConnection -LocalPort 8001  # Backend
Get-NetTCPConnection -LocalPort 3000  # Frontend

# Check the processes
Get-Process python | Where-Object { $_.CommandLine -like "*uvicorn*" }
Get-Process node
```

### 2. Start the Servers

#### Backend:
```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

#### Frontend:
```powershell
cd frontend
npm run dev
```

Or use the script:
```powershell
.\scripts\start_all.ps1
```

### 3. Check the Docker Services

The Backend needs the Docker services:

```powershell
# Check the Docker services
docker ps

# Start the Docker services
docker-compose up -d
```

### 4. Check the Browser

1. **Hard Refresh:** `Ctrl + F5`
2. **Clear Cache:** `Ctrl + Shift + Delete`
3. **Incognito Mode:** `Ctrl + Shift + N`
4. **Retype the URL:** `http://localhost:3000`

### 5. Check the Firewall

```powershell
# Check the firewall rules
Get-NetFirewallRule | Where-Object { $_.DisplayName -like "*Python*" -or $_.DisplayName -like "*Node*" }
```

## Common Problems

### Problem 1: The Backend does not start

**Possible causes:**
- The Docker services are not running
- Port 8001 is being used by another process
- The dependencies are not installed

**Solution:**
```powershell
# 1. Check Docker
docker ps

# 2. Start Docker
docker-compose up -d

# 3. Check the port
netstat -ano | findstr :8001

# 4. Stop the process (if necessary)
taskkill /PID <PID> /F
```

### Problem 2: The Frontend does not start

**Possible causes:**
- `node_modules` is not installed
- Port 3000 is in use
- An error in `package.json`

**Solution:**
```powershell
# 1. Install the dependencies
cd frontend
npm install

# 2. Check the port
netstat -ano | findstr :3000

# 3. Start
npm run dev
```

### Problem 3: The Backend works but the Frontend cannot connect to it

**Possible causes:**
- CORS issue
- The API URL is wrong
- The Backend is on another port

**Solution:**
```powershell
# 1. Check the API URL in frontend/.env
cat frontend/.env

# It should be:
# VITE_API_BASE_URL=http://127.0.0.1:8001/api/v1

# 2. Test the Backend
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/health"
```

## Full check

### Step 1: Check the Services

```powershell
# Docker
docker ps

# Python/Uvicorn
Get-Process python | Where-Object { $_.CommandLine -like "*uvicorn*" }

# Node
Get-Process node
```

### Step 2: Test the connection

```powershell
# Backend
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/health"

# Frontend
Invoke-WebRequest -Uri "http://localhost:3000"
```

### Step 3: Check the Logs

```powershell
# Backend logs (in the PowerShell window)
# You should see:
# INFO:     Uvicorn running on http://127.0.0.1:8001

# Frontend logs (in the PowerShell window)
# You should see:
# VITE v5.x.x  ready in xxx ms
# ➜  Local:   http://localhost:3000/
```

## Complete startup

### Option 1: Using the Script

```powershell
.\scripts\start_all.ps1
```

### Option 2: Manual startup

**Terminal 1 (Backend):**
```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

**Terminal 2 (Frontend):**
```powershell
cd frontend
npm run dev
```

## URLs

- **Frontend:** http://localhost:3000
- **Backend API Docs:** http://127.0.0.1:8001/docs
- **Backend Health:** http://127.0.0.1:8001/api/v1/health

## Important Notes

1. **Always use `http://`** (not `https://`)
2. **The Backend is on `127.0.0.1`** (not `localhost`)
3. **The Frontend is on `localhost`**
4. **The Docker services must be running** for the Backend

## If it still does not work

1. Stop all processes
2. Restart the Docker services
3. Reinstall the dependencies
4. Check the logs
5. Use the script: `.\scripts\start_all.ps1`

