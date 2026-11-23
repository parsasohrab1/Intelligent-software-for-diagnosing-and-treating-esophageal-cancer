# System Administration Guide

This comprehensive guide is prepared for system administrators and developers.

## Table of Contents

1. [Installation and setup](#installation-and-setup)
2. [Database management](#database-management)
3. [Migration](#migration)
4. [User management](#user-management)
5. [System configuration](#system-configuration)
6. [Monitoring](#monitoring)
7. [Backup](#backup)

---

## Installation and Setup

### Prerequisites

- Python 3.8+
- PostgreSQL 12+ or SQLite
- Docker (optional)
- MongoDB (for the Model Registry)

### Installation

```bash
# Clone repository
git clone <repository-url>
cd Intelligent-software-for-diagnosing-and-treating-esophageal-cancer

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings
```

### Database setup

```bash
# Create database
createdb inescape_db

# Run migrations
alembic upgrade head

# Seed initial data
python scripts/seed_initial_data.py
```

---

## Database management

### Migration

#### Creating a new Migration

```bash
alembic revision --autogenerate -m "Description"
```

#### Applying a Migration

```bash
alembic upgrade head
```

#### Rollback

```bash
alembic downgrade -1
```

### Backup

```bash
# PostgreSQL
pg_dump -U username inescape_db > backup.sql

# Restore
psql -U username inescape_db < backup.sql
```

---

## User management

### Creating a new user

```bash
python scripts/create_admin_user.py \
    --username newuser \
    --email user@example.com \
    --password password123 \
    --role physician
```

### Available roles

- `admin`: System administrator
- `physician`: Physician
- `radiologist`: Radiologist
- `nurse`: Nurse
- `researcher`: Researcher
- `developer`: Developer

---

## System configuration

### Main settings

The `.env` file includes:

```env
# Database
DATABASE_URL=postgresql://user:pass@localhost/inescape_db

# Security
SECRET_KEY=your-secret-key
ENCRYPTION_KEY=your-encryption-key

# API
API_V1_PREFIX=/api/v1

# Features
REALTIME_ENABLED=true
XAI_ENABLED=true
```

---

## Monitoring

### Health Check

```bash
curl http://localhost:8000/api/v1/health
```

### Logs

```bash
# Application logs
tail -f logs/app.log

# Error logs
tail -f logs/error.log
```

---

## Backup

### Daily Backup

```bash
# Database backup
pg_dump -U username inescape_db > backup_$(date +%Y%m%d).sql

# Model files backup
tar -czf models_backup_$(date +%Y%m%d).tar.gz models/
```

---

**Version:** 1.0
**Last updated:** 2024-12-19

