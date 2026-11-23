# Backend Connection Guide

## ⚠️ Problem: SSL error

If you see the following error:
```
Bad Request: You're speaking plain HTTP to an SSL-enabled server port
```

This means that:
- Port 8000 is being used by another service (probably Apache/httpd)
- That service expects HTTPS

## ✅ Solution

### Solution 1: Use port 8001 (recommended)

The backend is set up on port **8001**:

```powershell
# Start the server
uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

**Access:**
- API Docs: http://127.0.0.1:8001/docs
- Health: http://127.0.0.1:8001/api/v1/health
- Monitoring: http://127.0.0.1:8001/api/v1/monitoring/normal-ranges

### Solution 2: Stop Apache/httpd (requires Admin)

If you want to use port 8000:

```powershell
# Stop Apache (requires Admin rights)
# In PowerShell with Run as Administrator:
Stop-Service -Name "Apache2.4" -ErrorAction SilentlyContinue
# or
net stop Apache2.4
```

Then:
```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### Solution 3: Use the Script

```powershell
.\scripts\start_backend.ps1
```

This script automatically selects the appropriate port.

## 🔧 Frontend settings

If you use port 8001, create the file `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8001/api/v1
```

Or change it in `frontend/src/services/api.ts`:

```typescript
const api = axios.create({
  baseURL: 'http://127.0.0.1:8001/api/v1',
  // ...
})
```

## 📝 Important notes

1. **Always use http://** (not https://)
   - ✅ Correct: `http://127.0.0.1:8001/docs`
   - ❌ Wrong: `https://127.0.0.1:8001/docs`

2. **Clear the Browser Cache:**
   - Ctrl + Shift + Delete
   - Or Hard Refresh: Ctrl + F5

3. **Proxy Settings:**
   - If you use a proxy, disable it
   - Or bypass the proxy for localhost

4. **Firewall:**
   - Make sure the firewall does not block port 8001

## 🧪 Connection test

```powershell
# Test the Health endpoint
Invoke-WebRequest -Uri "http://127.0.0.1:8001/api/v1/health"

# Or with curl
curl http://127.0.0.1:8001/api/v1/health
```

## 🌐 Important URLs

After setup:

- **API Documentation:** http://127.0.0.1:8001/docs
- **ReDoc:** http://127.0.0.1:8001/redoc
- **Health Check:** http://127.0.0.1:8001/api/v1/health
- **Normal Ranges:** http://127.0.0.1:8001/api/v1/monitoring/normal-ranges
- **MRI API:** http://127.0.0.1:8001/api/v1/imaging/mri
- **Patient Monitoring:** http://127.0.0.1:8001/api/v1/monitoring/patients/{id}/monitoring

## 🔍 Troubleshooting

### Problem: I still see the SSL error

1. Make sure you are using `http://`
2. Clear the browser cache
3. Use Incognito/Private mode
4. Type the URL directly into the address bar

### Problem: Connection Refused

1. Check that the server is running:
   ```powershell
   netstat -ano | findstr :8001
   ```

2. Restart the server:
   ```powershell
   uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
   ```

### Problem: Port is in use

```powershell
# Find the process
netstat -ano | findstr :8001

# Stop the process (with Admin rights)
taskkill /PID <PID> /F
```

