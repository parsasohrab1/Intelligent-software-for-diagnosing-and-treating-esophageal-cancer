# ⚡ Quick Development Setup

## 🎯 Start in 3 steps

### Step 1: Start Docker Desktop

**⚠️ Important:** Docker Desktop must be running!

1. Open Docker Desktop
2. Wait until the Docker engine starts (the Docker icon in the system tray turns green)
3. Check:

```bash
docker ps
```

If it gives an error, restart Docker Desktop.

### Step 2: Start the Services

```bash
# Start all services
docker-compose up -d

# Wait 30 seconds for services to start
timeout /t 30

# Check services status
python scripts/check_services.py
```

### Step 3: Initialize and Start

```bash
# Initialize database
python scripts/init_database.py

# Create admin user
python scripts/create_admin_user.py --username admin --email admin@example.com --password admin123

# Start development server
python scripts/run_server.py
```

## ✅ Verification

Open in the browser:
- **API:** http://localhost:8000/api/v1/health
- **API Docs:** http://localhost:8000/docs

## 🚀 Or use the Script

### Windows PowerShell:

```powershell
.\scripts\start_dev.ps1
```

### Linux/Mac:

```bash
chmod +x scripts/start_dev.sh
./scripts/start_dev.sh
```

## 🐛 Common problems

### Docker Desktop not running

```
Error: Cannot connect to Docker daemon
```

**Solution:** Open Docker Desktop and wait for it to start.

### Port already in use

```
Error: Address already in use
```

**Solution:**
```bash
# Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or change port in .env
API_PORT=8001
```

### Database connection failed

```
Error: connection refused
```

**Solution:**
```bash
# Restart PostgreSQL
docker-compose restart postgres

# Wait and retry
python scripts/check_services.py
```

## 📝 Development Tips

### Hot Reload

The server automatically reloads with the `--reload` flag.

### API Testing

Use Swagger UI: http://localhost:8000/docs

### Logs

```bash
# View all logs
docker-compose logs -f

# View specific service
docker-compose logs -f app
```

---

**For more information:** [DEVELOPMENT_SETUP.md](DEVELOPMENT_SETUP.md)

