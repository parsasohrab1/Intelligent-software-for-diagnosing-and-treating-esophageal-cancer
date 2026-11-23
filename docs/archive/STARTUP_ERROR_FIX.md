# Startup Error Fix Guide

## Error: Application startup failed

This error usually occurs because of a problem connecting to the Database (PostgreSQL).

## Possible causes

1. **The Docker services are not running**
2. **The PostgreSQL container is not running**
3. **PostgreSQL is not ready yet (still starting up)**
4. **DATABASE_URL is wrong**
5. **The .env file does not exist or is incorrect**

## Step-by-step solution

### Step 1: Check Docker

```powershell
# Check Docker Desktop
# Docker Desktop must be running

# Check the containers
docker ps

# You should see the PostgreSQL container
```

### Step 2: Start the Docker Services

```powershell
# Start all services
docker-compose up -d

# Check the status
docker-compose ps

# All services should be "Up"
```

### Step 3: Wait

PostgreSQL needs 10-15 seconds to start up completely.

```powershell
# Check the logs
docker-compose logs postgres

# You should see: "database system is ready to accept connections"
```

### Step 4: Check the Database Connection

```powershell
# Test the connection
python -c "from app.core.database import engine; conn = engine.connect(); print('OK'); conn.close()"
```

### Step 5: Check the .env File

```powershell
# Check that .env exists
Get-Content .env

# It should contain DATABASE_URL:
# DATABASE_URL=postgresql://inescape_user:inescape_password@localhost:5432/inescape
```

### Step 6: Start the Backend

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

## Using the Script

```powershell
.\scripts\fix_startup_error.ps1
```

This script automatically:
- Checks the Docker services
- Checks the .env file
- Tests the Database connection

## Common Problems

### Problem 1: "Connection refused"

**Cause:** PostgreSQL is not running

**Solution:**
```powershell
docker-compose up -d
# Wait 10-15 seconds
```

### Problem 2: "Connection timeout"

**Cause:** PostgreSQL is not ready yet

**Solution:**
```powershell
# Check the logs
docker-compose logs postgres

# Wait until you see:
# "database system is ready to accept connections"
```

### Problem 3: "Authentication failed"

**Cause:** The Username/Password is wrong

**Solution:**
```powershell
# Check the .env file
Get-Content .env | Select-String DATABASE_URL

# It must match docker-compose.yml
```

### Problem 4: "Database does not exist"

**Cause:** The Database has not been created

**Solution:**
```powershell
# The Database is created automatically
# But you can create it manually:
docker-compose exec postgres psql -U inescape_user -c "CREATE DATABASE inescape;"
```

## Checklist

- [ ] Docker Desktop is running
- [ ] `docker-compose up -d` has been run
- [ ] The PostgreSQL container is running (`docker ps`)
- [ ] PostgreSQL is ready (check the logs)
- [ ] The `.env` file exists
- [ ] `DATABASE_URL` in `.env` is correct
- [ ] You have waited 10-15 seconds

## Useful Commands

```powershell
# Check the containers' status
docker-compose ps

# Check the logs
docker-compose logs postgres

# Restart services
docker-compose restart

# Stop and Start again
docker-compose down
docker-compose up -d

# Check the connection
python -c "from app.core.database import engine; engine.connect()"
```

## If it still does not work

1. **Restart Docker Desktop**
2. **Stop and start all the containers:**
   ```powershell
   docker-compose down
   docker-compose up -d
   ```
3. **Check the logs:**
   ```powershell
   docker-compose logs
   ```
4. **Check the port:**
   ```powershell
   netstat -ano | findstr :5432
   ```

## Important Notes

1. **Always start Docker first**
2. **Wait 10-15 seconds** for PostgreSQL to be ready
3. **Check the logs** to make sure it is ready
4. **Start the Backend after Docker**

