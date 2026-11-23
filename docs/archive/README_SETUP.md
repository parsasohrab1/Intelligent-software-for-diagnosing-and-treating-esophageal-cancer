# INEsCape Project Setup Guide

This guide is for setting up the development environment of the INEsCape project.

## Prerequisites

- Python 3.9 or higher
- Docker and Docker Compose
- Git
- (Optional) Node.js 18+ for the frontend

## Installation and Setup

### 1. Clone the project

```bash
git clone <repository-url>
cd Intelligent-software-for-diagnosing-and-treating-esophageal-cancer
```

### 2. Create a Python virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install the dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### 4. Configure the environment variables

```bash
cp .env.example .env
# Edit the .env file and set the appropriate values
```

### 5. Start the database services with Docker

```bash
docker-compose up -d
```

This command starts the following services:
- PostgreSQL (port 5432)
- MongoDB (port 27017)
- Redis (port 6379)
- MinIO (ports 9000, 9001)
- Prometheus (port 9090)
- Grafana (port 3000)

### 6. Check the status of the services

```bash
docker-compose ps
```

### 7. Set up the database

```bash
# Run migrations
alembic upgrade head

# Or use the script
python scripts/init_database.py
```

### 8. Start the API service

```bash
# Development mode
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or using the script
python scripts/run_server.py
```

### 9. Accessing the services

- **API Documentation:** http://localhost:8000/docs
- **API Health Check:** http://localhost:8000/health
- **Grafana:** http://localhost:3000 (admin/admin)
- **MinIO Console:** http://localhost:9001 (minioadmin/minioadmin)
- **Prometheus:** http://localhost:9090

## Project Structure

```
.
├── app/                    # Main application code
│   ├── api/               # API endpoints
│   ├── core/              # Settings and utilities
│   ├── models/            # Database models
│   ├── schemas/           # Pydantic schemas
│   ├── services/          # Business logic
│   └── main.py            # FastAPI app
├── scripts/               # Helper scripts
├── tests/                 # Tests
├── monitoring/            # Monitoring settings
├── alembic/               # Database migrations
├── docker-compose.yml     # Docker services
├── requirements.txt       # Python dependencies
└── README_SETUP.md        # This file
```

## Useful Commands

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Roll back to the previous migration
alembic downgrade -1
```

### Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# Specific tests
pytest tests/test_specific.py
```

### Code Quality

```bash
# Format code
black app/

# Check linting
flake8 app/

# Type checking
mypy app/

# Sort imports
isort app/
```

### Docker Commands

```bash
# View logs
docker-compose logs -f

# Stop the services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Rebuild the containers
docker-compose up -d --build
```

## Troubleshooting

### Database connection problem

1. Check that the Docker containers are running:
   ```bash
   docker-compose ps
   ```

2. Check the PostgreSQL logs:
   ```bash
   docker-compose logs postgres
   ```

3. Test the connection:
   ```bash
   python scripts/test_db_connection.py
   ```

### Port already in use

If a port is in use, you can change the port in `docker-compose.yml`.

### Dependency installation problem

```bash
# Update pip
pip install --upgrade pip setuptools wheel

# Reinstall
pip install -r requirements.txt --no-cache-dir
```

## Next steps

After a successful setup:

1. Check that all the services are running
2. Check the API documentation at http://localhost:8000/docs
3. Run the initial tests
4. Move on to Phase 2 (synthetic data generation)

## Support

If a problem occurs, please create an issue in the repository.

