# ✅ Staging Environment Setup Complete

## 🎉 Summary

The Staging environment for INEsCape was set up successfully.

## 📁 Files created

### Configuration Files
- ✅ `docker-compose.staging.yml` - Docker Compose configuration for staging
- ✅ `.env.staging` - Environment variables for staging
- ✅ `monitoring/prometheus.staging.yml` - Prometheus config for staging

### Deployment Scripts
- ✅ `scripts/deploy_staging.sh` - Deployment script for Linux/Mac
- ✅ `scripts/deploy_staging.ps1` - Deployment script for Windows

### Documentation
- ✅ `STAGING_SETUP.md` - Complete staging guide
- ✅ `STAGING_QUICK_START.md` - Quick guide
- ✅ `STAGING_CHECKLIST.md` - Checklist for deployment
- ✅ `STAGING_COMPLETE.md` - This file

## 🚀 Staging Environment features

### Services
- **API:** Port 8001 (different from development)
- **PostgreSQL:** Separate database (`inescape_staging`)
- **MongoDB:** Separate database (`inescape_staging_metadata`)
- **Redis:** Separate instance
- **MinIO:** Ports 9002/9003
- **Prometheus:** Port 9091
- **Grafana:** Port 3002

### Isolation
- ✅ Database separate from development and production
- ✅ Different ports to prevent conflicts
- ✅ Separate volumes for data and logs
- ✅ Separate network

## 📋 Deployment steps

### 1. Configure Environment Variables

```powershell
# Edit .env.staging and change the passwords
notepad .env.staging
```

**Important:** Change these values:
- `STAGING_SECRET_KEY`
- `STAGING_ENCRYPTION_KEY`
- `STAGING_POSTGRES_PASSWORD`
- `STAGING_MONGODB_PASSWORD`
- `STAGING_REDIS_PASSWORD`
- `STAGING_GRAFANA_PASSWORD`

### 2. Deploy

**Windows:**
```powershell
.\scripts\deploy_staging.ps1
```

**Linux/Mac:**
```bash
chmod +x scripts/deploy_staging.sh
./scripts/deploy_staging.sh
```

### 3. Checking

```bash
# Check services
docker-compose -f docker-compose.staging.yml ps

# Health check
curl http://localhost:8001/api/v1/health
```

## 🔗 Accessing the Services

- **API:** http://localhost:8001
- **API Docs:** http://localhost:8001/docs
- **Grafana:** http://localhost:3002 (admin / password from .env.staging)
- **Prometheus:** http://localhost:9091
- **MinIO Console:** http://localhost:9003

## 🔧 Useful commands

### Start/Stop

```bash
# Start
docker-compose -f docker-compose.staging.yml up -d

# Stop
docker-compose -f docker-compose.staging.yml down

# Restart
docker-compose -f docker-compose.staging.yml restart
```

### Logs

```bash
# All services
docker-compose -f docker-compose.staging.yml logs -f

# Specific service
docker-compose -f docker-compose.staging.yml logs -f app
```

### Database

```bash
# Run migrations
docker-compose -f docker-compose.staging.yml exec app alembic upgrade head

# Create admin user
docker-compose -f docker-compose.staging.yml exec app python scripts/create_admin_user.py \
    --username admin --email admin@staging.example.com --password admin123
```

## ✅ Checklist

Before using staging:

- [ ] `.env.staging` has been edited and the passwords changed
- [ ] Docker Desktop is running
- [ ] Ports are free (8001, 9091, 3002, 9002, 9003)
- [ ] Services have started
- [ ] Health check passed
- [ ] Database initialized
- [ ] Admin user created

## 📚 Documentation

- [STAGING_SETUP.md](STAGING_SETUP.md) - Complete guide
- [STAGING_QUICK_START.md](STAGING_QUICK_START.md) - Quick guide
- [STAGING_CHECKLIST.md](STAGING_CHECKLIST.md) - Deployment checklist

## 🎯 Next Steps

1. **Edit `.env.staging`** and change the passwords
2. **Run the deployment script**
3. **Check the health check**
4. **Test the API endpoints**
5. **Check the monitoring dashboards**

---

**✅ The Staging environment is ready!**

To get started: `.\scripts\deploy_staging.ps1` (Windows) or `./scripts/deploy_staging.sh` (Linux/Mac)

