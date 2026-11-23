# MLOps Features Setup Guide

This guide explains step by step the installation and setup of the MLOps features.

## 📋 Prerequisites

- Python 3.8+
- Docker Desktop (for RabbitMQ, Kafka, MongoDB)
- pip (Python package manager)

## 🚀 Setup steps

### Step 1: Install the dependencies

#### Method 1: Using the automated script

```bash
python scripts/setup_mlops.py
```

This script automatically:
- Installs the required dependencies
- Creates the `.env` file
- Checks the status of the services

#### Method 2: Manual installation

```bash
pip install -r requirements.txt
```

### Step 2: Configure the .env file

If the `.env` file does not exist, copy it from `.env.example`:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

Then edit the `.env` file and check the following settings:

```env
# Message Queue
MESSAGE_QUEUE_TYPE=rabbitmq  # or "kafka"

# RabbitMQ
RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
RABBITMQ_USER=guest
RABBITMQ_PASSWORD=guest

# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:9092

# Model Monitoring
MODEL_MONITORING_ENABLED=True
DATA_DRIFT_THRESHOLD=0.1
MODEL_DECAY_THRESHOLD=0.05

# A/B Testing
AB_TESTING_ENABLED=True

# Multi-Modality
MULTI_MODALITY_ENABLED=True
```

### Step 3: Start the services with Docker

#### Start all services (recommended)

```bash
docker-compose up -d
```

This command starts all the services:
- PostgreSQL
- MongoDB
- Redis
- RabbitMQ
- Kafka + Zookeeper
- MinIO
- Prometheus
- Grafana

#### Start only the MLOps services

```bash
# RabbitMQ only
docker-compose up -d rabbitmq mongodb

# Or Kafka only
docker-compose up -d kafka zookeeper mongodb

# Or both
docker-compose up -d rabbitmq kafka zookeeper mongodb
```

#### Checking the status of the services

```bash
docker-compose ps
```

Wait until all the services are `healthy` (30-60 seconds).

### Step 4: Check the connectivity of the services

#### RabbitMQ Management UI

Open in the browser:
```
http://localhost:15672
```

Log in with:
- Username: `guest`
- Password: `guest`

#### Kafka

Check with:
```bash
docker exec -it inescape_kafka kafka-topics --list --bootstrap-server localhost:9092
```

#### MongoDB

Check with:
```bash
docker exec -it inescape_mongodb mongosh -u inescape_user -p inescape_password
```

### Step 5: Start the Application

```bash
# Method 1: Using the script
python scripts/run_server.py

# Method 2: Directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

### Step 6: Testing

#### Testing with the script

```bash
python scripts/test_mlops.py
```

#### Manual testing

```bash
# Test the API health
curl http://localhost:8001/api/v1/health

# Test messaging status
curl http://localhost:8001/api/v1/mlops/messaging/status

# Test monitoring
curl http://localhost:8001/api/v1/mlops/monitoring

# Test A/B testing
curl http://localhost:8001/api/v1/mlops/ab-testing

# Test multi-modality (text)
curl -X POST http://localhost:8001/api/v1/multi-modality/process-text \
  -H "Content-Type: application/json" \
  -d '{"text": "CT scan shows mass.", "report_type": "radiology"}'
```

## 🔍 Troubleshooting

### Problem: The Docker services do not start

```bash
# Check the logs
docker-compose logs rabbitmq
docker-compose logs kafka
docker-compose logs mongodb

# Restart the service
docker-compose restart rabbitmq
```

### Problem: Port is in use

```bash
# Windows: Find the process
netstat -ano | findstr :5672
netstat -ano | findstr :9092

# Linux/Mac: Find the process
lsof -i :5672
lsof -i :9092

# Change the port in docker-compose.yml or .env
```

### Problem: The dependencies do not install

```bash
# Update pip
python -m pip install --upgrade pip

# Install separately
pip install pika==1.3.2
pip install kafka-python==2.0.2
pip install pydicom==2.4.4
pip install nibabel==5.2.1
pip install opencv-python==4.8.1.78
pip install Pillow==10.1.0
```

### Problem: MongoDB connection failed

```bash
# Check MongoDB
docker-compose ps mongodb

# Restart MongoDB
docker-compose restart mongodb

# Check the logs
docker-compose logs mongodb
```

### Problem: The Message Queue does not connect

1. Check that the service is running:
   ```bash
   docker-compose ps rabbitmq
   # or
   docker-compose ps kafka
   ```

2. Check the settings in `.env`:
   ```env
   MESSAGE_QUEUE_TYPE=rabbitmq  # or kafka
   RABBITMQ_HOST=localhost
   RABBITMQ_PORT=5672
   ```

3. Test the connection:
   ```python
   # For RabbitMQ
   import pika
   connection = pika.BlockingConnection(
       pika.ConnectionParameters('localhost', 5672)
   )
   
   # For Kafka
   from kafka import KafkaProducer
   producer = KafkaProducer(bootstrap_servers=['localhost:9092'])
   ```

## ✅ Setup Checklist

- [ ] Python 3.8+ is installed
- [ ] Docker Desktop is running
- [ ] The dependencies are installed (`pip install -r requirements.txt`)
- [ ] The `.env` file is created and configured
- [ ] The Docker services are started
- [ ] MongoDB is running
- [ ] RabbitMQ or Kafka is running
- [ ] The Application is started
- [ ] The tests ran successfully

## 📚 More resources

- [Complete MLOps Features documentation](docs/MLOPS_FEATURES.md)
- [Implementation summary](MLOPS_IMPLEMENTATION_SUMMARY.md)
- [API Documentation](http://localhost:8001/docs)

## 🆘 Support

If a problem occurs:
1. Check the Docker logs
2. Check the Application logs
3. Run the `test_mlops.py` script
4. Create an Issue in the repository

