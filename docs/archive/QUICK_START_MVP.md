# MVP Quick Guide - INEsCape

## ⚡ Quick start in 5 minutes

### 1. Install Docker (if you don't have it)

```bash
# Windows: Download Docker Desktop
# Mac: brew install docker
# Linux: sudo apt-get install docker docker-compose
```

### 2. Clone and Setup

```bash
git clone <repository-url>
cd Intelligent-software-for-diagnosing-and-treating-esophageal-cancer
```

### 3. Start Services

```bash
# Start all services
docker-compose up -d

# Wait 30 seconds for services to start
sleep 30

# Check services
python scripts/check_services.py
```

### 4. Initialize

```bash
# Install Python dependencies
pip install -r requirements.txt

# Initialize database
python scripts/init_database.py

# Create admin user
python scripts/create_admin_user.py \
  --username admin \
  --email admin@example.com \
  --password admin123
```

### 5. Start Server

```bash
# Start backend
python scripts/run_server.py

# In another terminal: Start frontend (optional)
cd frontend && npm install && npm run dev
```

### 6. Test it!

```bash
# Health check
curl http://localhost:8000/api/v1/health

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"

# Generate data
curl -X POST "http://localhost:8000/api/v1/synthetic-data/generate" \
  -H "Content-Type: application/json" \
  -d '{"n_patients": 10, "cancer_ratio": 0.3}'
```

## 🎯 MVP Features Checklist

- [x] Docker setup
- [x] Database initialization
- [x] Admin user creation
- [x] API server running
- [x] Health check passing
- [x] Synthetic data generation
- [x] Basic ML models
- [x] CDS functionality
- [x] Frontend (optional)

## 📱 Access

- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Frontend:** http://localhost:3000
- **Grafana:** http://localhost:3001
- **Prometheus:** http://localhost:9090

## 🔑 Default Credentials

```
Username: admin
Password: admin123
Email: admin@example.com
```

**⚠️ Important:** Be sure to change the password in production!

## 🐛 Common problems

### Services do not start
```bash
docker-compose down
docker-compose up -d
```

### Database connection error
```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Restart
docker-compose restart postgres
```

### Port already in use
```bash
# Change ports in docker-compose.yml
# Or stop the service that is using the port
```

## ✅ Verification

After setup, check the following:

```bash
# 1. Health check
curl http://localhost:8000/api/v1/health
# Should return {"status": "healthy"}

# 2. Database
python scripts/check_services.py
# All services should be healthy

# 3. API Documentation
# Open http://localhost:8000/docs in the browser
```

## 🎉 Good luck!

Your MVP is ready to use! For more information:
- [MVP Guide](MVP_GUIDE.md)
- [Full Documentation](README.md)
- [API Docs](http://localhost:8000/docs)

