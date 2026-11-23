# Staging Environment Setup - INEsCape

## 🎯 Purpose

The Staging environment is used for final testing before deployment to production.

## 📋 Prerequisites

- Docker Desktop
- Docker Compose
- Python 3.10+
- Internet access (to download images)

## 🚀 Quick Start

### Windows PowerShell:

```powershell
# 1. Copy .env.staging
Copy-Item .env.staging .env.staging.local

# 2. Edit .env.staging.local and change the passwords

# 3. Deploy
.\scripts\deploy_staging.ps1
```

### Linux/Mac:

```bash
# 1. Copy .env.staging
cp .env.staging .env.staging.local

# 2. Edit .env.staging.local and change the passwords

# 3. Deploy
chmod +x scripts/deploy_staging.sh
./scripts/deploy_staging.sh
```

## ⚙️ Settings

### The .env.staging file

Edit the `.env.staging` file and change the following values:

```env
# Security - Important: Change these values!
STAGING_SECRET_KEY=your-strong-secret-key-here
STAGING_ENCRYPTION_KEY=your-encryption-key-here

# Database passwords
STAGING_POSTGRES_PASSWORD=strong-password-here
STAGING_MONGODB_PASSWORD=strong-password-here
STAGING_REDIS_PASSWORD=strong-password-here

# Grafana
STAGING_GRAFANA_PASSWORD=admin-password-here
```

## 🔧 Commands

### Start Staging

```bash
docker-compose -f docker-compose.staging.yml up -d
```

### Stop Staging

```bash
docker-compose -f docker-compose.staging.yml down
```

### View Logs

```bash
# All services
docker-compose -f docker-compose.staging.yml logs -f

# Specific service
docker-compose -f docker-compose.staging.yml logs -f app
```

### Restart Service

```bash
docker-compose -f docker-compose.staging.yml restart app
```

### Access Services

- **API:** http://localhost:8001
- **API Docs:** http://localhost:8001/docs
- **Grafana:** http://localhost:3002
- **Prometheus:** http://localhost:9091
- **MinIO Console:** http://localhost:9003

## 🗄️ Database Management

### Backup Database

```bash
# PostgreSQL
docker-compose -f docker-compose.staging.yml exec postgres pg_dump -U inescape_staging_user inescape_staging > backup.sql

# MongoDB
docker-compose -f docker-compose.staging.yml exec mongodb mongodump --out /backup
```

### Restore Database

```bash
# PostgreSQL
docker-compose -f docker-compose.staging.yml exec -T postgres psql -U inescape_staging_user inescape_staging < backup.sql

# MongoDB
docker-compose -f docker-compose.staging.yml exec mongodb mongorestore /backup
```

## 🔄 Database Migrations

```bash
# Run migrations
docker-compose -f docker-compose.staging.yml exec app alembic upgrade head

# Create new migration
docker-compose -f docker-compose.staging.yml exec app alembic revision --autogenerate -m "description"

# Rollback
docker-compose -f docker-compose.staging.yml exec app alembic downgrade -1
```

## 🧪 Testing in Staging

### Run Tests

```bash
docker-compose -f docker-compose.staging.yml exec app pytest -v
```

### Load Testing

```bash
docker-compose -f docker-compose.staging.yml exec app python scripts/load_test.py --url http://localhost:8001
```

## 📊 Monitoring

### Grafana

1. Open http://localhost:3002
2. Login with:
   - Username: `admin`
   - Password: (from .env.staging)

### Prometheus

1. Open http://localhost:9091
2. Query metrics:
   - `up` - Service status
   - `http_requests_total` - Request count

## 🔒 Security Checklist

- [ ] Change `STAGING_SECRET_KEY`
- [ ] Change `STAGING_ENCRYPTION_KEY`
- [ ] Change the database passwords
- [ ] Change the Redis password
- [ ] Change the Grafana password
- [ ] Check the CORS settings
- [ ] Check the firewall rules
- [ ] Enable SSL/TLS (for production)

## 🐛 Troubleshooting

### Services not starting

```bash
# Check logs
docker-compose -f docker-compose.staging.yml logs

# Check service status
docker-compose -f docker-compose.staging.yml ps

# Restart services
docker-compose -f docker-compose.staging.yml restart
```

### Database connection errors

```bash
# Check database health
docker-compose -f docker-compose.staging.yml exec postgres pg_isready -U inescape_staging_user

# Check MongoDB
docker-compose -f docker-compose.staging.yml exec mongodb mongosh --eval "db.adminCommand('ping')"
```

### Port conflicts

If the ports are in use, change them in `.env.staging`:
- `API_PORT=8002` (and in docker-compose.staging.yml)
- `PROMETHEUS_PORT=9092`
- `GRAFANA_PORT=3003`

## 📝 Notes

- The Staging environment uses a separate database
- Ports are different from development and production
- Logs are saved in `./logs/staging`
- Data is saved in `./data/staging`

## 🔗 Resources

- [Development Setup](DEVELOPMENT_SETUP.md)
- [Production Deployment](DEPLOYMENT.md)
- [Testing Guide](TESTING_GUIDE.md)

---

**To set up:** `.\scripts\deploy_staging.ps1` (Windows) or `./scripts/deploy_staging.sh` (Linux/Mac)

