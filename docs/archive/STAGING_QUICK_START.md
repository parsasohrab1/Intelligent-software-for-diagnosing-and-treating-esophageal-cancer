# ⚡ Staging Quick Setup

## 🚀 In 3 steps

### Step 1: Configure Environment Variables

```powershell
# Windows
Copy-Item .env.staging .env.staging.local
# Then edit .env.staging.local and change the passwords
```

```bash
# Linux/Mac
cp .env.staging .env.staging.local
# Then edit .env.staging.local
```

### Step 2: Deploy

**Windows:**
```powershell
.\scripts\deploy_staging.ps1
```

**Linux/Mac:**
```bash
chmod +x scripts/deploy_staging.sh
./scripts/deploy_staging.sh
```

### Step 3: Check

Open in the browser:
- **API:** http://localhost:8001/api/v1/health
- **API Docs:** http://localhost:8001/docs
- **Grafana:** http://localhost:3002
- **Prometheus:** http://localhost:9091

## ✅ Quick check

```bash
# Check services
docker-compose -f docker-compose.staging.yml ps

# Check logs
docker-compose -f docker-compose.staging.yml logs -f app

# Health check
curl http://localhost:8001/api/v1/health
```

## 🔧 Useful commands

```bash
# Start
docker-compose -f docker-compose.staging.yml up -d

# Stop
docker-compose -f docker-compose.staging.yml down

# Restart
docker-compose -f docker-compose.staging.yml restart

# View logs
docker-compose -f docker-compose.staging.yml logs -f
```

## ⚠️ Important Notes

1. **Change the passwords!**
2. **Change the secret keys!**
3. **Check the ports** (8001, 9091, 3002)
4. **Docker Desktop must be running**

---

**For more information:** [STAGING_SETUP.md](STAGING_SETUP.md)

