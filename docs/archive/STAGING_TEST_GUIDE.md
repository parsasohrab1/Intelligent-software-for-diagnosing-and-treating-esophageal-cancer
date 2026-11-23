# Staging Environment Testing Guide

## 🧪 Testing the Staging Environment

### Prerequisites

1. ✅ Docker Desktop is running
2. ✅ The `.env.staging` file exists
3. ✅ Ports are free (8001, 9091, 3002, 9002, 9003)

## 🚀 Testing methods

### Method 1: Using the Test Script (recommended)

#### Windows PowerShell:

```powershell
.\scripts\test_staging.ps1
```

#### Linux/Mac:

```bash
chmod +x scripts/test_staging.sh
./scripts/test_staging.sh
```

### Method 2: Manual testing

#### 1. Starting the Services

```bash
# Start services
docker-compose -f docker-compose.staging.yml up -d

# Wait for services
timeout /t 30  # Windows
# or
sleep 30  # Linux/Mac
```

#### 2. Checking the Services status

```bash
# Check service status
docker-compose -f docker-compose.staging.yml ps

# Check logs
docker-compose -f docker-compose.staging.yml logs -f
```

#### 3. Testing the Health Endpoint

```bash
# Windows PowerShell
Invoke-WebRequest -Uri "http://localhost:8001/api/v1/health" -UseBasicParsing

# Linux/Mac
curl http://localhost:8001/api/v1/health
```

#### 4. Testing the API Documentation

```bash
# Open in browser
start http://localhost:8001/docs  # Windows
# or
open http://localhost:8001/docs  # Mac
```

#### 5. Testing the Database Connections

```bash
# PostgreSQL
docker-compose -f docker-compose.staging.yml exec postgres pg_isready -U inescape_staging_user

# MongoDB
docker-compose -f docker-compose.staging.yml exec mongodb mongosh --eval "db.adminCommand('ping')"

# Redis
docker-compose -f docker-compose.staging.yml exec redis redis-cli ping
```

## ✅ Testing Checklist

### Services
- [ ] All services have started
- [ ] All services are healthy
- [ ] No service has failed

### API
- [ ] The health endpoint responds (200 OK)
- [ ] API docs are accessible
- [ ] The OpenAPI schema is accessible
- [ ] The root endpoint works

### Databases
- [ ] PostgreSQL is ready
- [ ] MongoDB is ready
- [ ] Redis is ready

### Monitoring
- [ ] Grafana is accessible (http://localhost:3002)
- [ ] Prometheus is accessible (http://localhost:9091)
- [ ] Metrics are being collected

### Storage
- [ ] MinIO is accessible (http://localhost:9003)

## 🔍 Troubleshooting

### Services do not start

```bash
# Check Docker
docker ps

# Check logs
docker-compose -f docker-compose.staging.yml logs

# Restart services
docker-compose -f docker-compose.staging.yml restart
```

### Port conflicts

```bash
# Find process using port
netstat -ano | findstr :8001  # Windows
# or
lsof -i :8001  # Linux/Mac

# Kill process
taskkill /PID <PID> /F  # Windows
# or
kill -9 <PID>  # Linux/Mac
```

### Database connection errors

```bash
# Check database logs
docker-compose -f docker-compose.staging.yml logs postgres
docker-compose -f docker-compose.staging.yml logs mongodb

# Restart database
docker-compose -f docker-compose.staging.yml restart postgres
```

### API not responding

```bash
# Check app logs
docker-compose -f docker-compose.staging.yml logs app

# Check app health
docker-compose -f docker-compose.staging.yml exec app curl http://localhost:8000/api/v1/health

# Restart app
docker-compose -f docker-compose.staging.yml restart app
```

## 📊 Expected Results

### Health Endpoint Response

```json
{
  "status": "ok"
}
```

### Service Status

```
NAME                          STATUS
inescape-app-staging          Up (healthy)
inescape-postgres-staging     Up (healthy)
inescape-mongodb-staging      Up (healthy)
inescape-redis-staging        Up (healthy)
inescape-minio-staging        Up
inescape-prometheus-staging   Up
inescape-grafana-staging      Up
```

## 🎯 Next Steps

After a successful test:

1. ✅ Check the logs for errors
2. ✅ Test various API endpoints
3. ✅ Check the monitoring dashboards
4. ✅ Test database operations
5. ✅ Test authentication

---

**For a quick test:** `.\scripts\test_staging.ps1` (Windows) or `./scripts/test_staging.sh` (Linux/Mac)

