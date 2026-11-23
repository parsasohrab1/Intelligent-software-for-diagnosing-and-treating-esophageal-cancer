# Next Steps - Setting Up the MLOps Features

## ✅ Work Done

1. ✅ Implement Model Monitoring
2. ✅ Implement Real-time Messaging (Kafka/RabbitMQ)
3. ✅ Implement the A/B Testing Framework
4. ✅ Implement Multi-Modality Data Processing
5. ✅ Create the API Endpoints
6. ✅ Update docker-compose.yml
7. ✅ Create the setup and test scripts
8. ✅ Create the complete documentation

## 🚀 Next steps (for you)

### Step 1: Install the dependencies

```bash
# Method 1: Using the automated script
python scripts/setup_mlops.py

# Method 2: Manual installation
pip install -r requirements.txt
```

### Step 2: Configure the .env file

If the `.env` file does not exist, copy it from `.env.example`:

```bash
# Windows PowerShell
Copy-Item .env.example .env

# Or create it manually and add the following settings:
```

Suggested content for `.env`:

```env
# Message Queue
MESSAGE_QUEUE_TYPE=rabbitmq
RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
RABBITMQ_USER=guest
RABBITMQ_PASSWORD=guest

# Model Monitoring
MODEL_MONITORING_ENABLED=True
DATA_DRIFT_THRESHOLD=0.1
MODEL_DECAY_THRESHOLD=0.05

# A/B Testing
AB_TESTING_ENABLED=True

# Multi-Modality
MULTI_MODALITY_ENABLED=True
```

### Step 3: Start the services

```bash
# Start all services (recommended)
docker-compose up -d

# Or only the MLOps services
docker-compose up -d rabbitmq mongodb

# Check the status
docker-compose ps
```

**⏱️ Wait:** 30-60 seconds until the services are fully ready.

### Step 4: Check the connectivity

#### RabbitMQ Management UI

Open in the browser:
```
http://localhost:15672
```

Log in:
- Username: `guest`
- Password: `guest`

#### MongoDB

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

```bash
# Full test with the script
python scripts/test_mlops.py

# Or manual testing
curl http://localhost:8001/api/v1/mlops/messaging/status
curl http://localhost:8001/api/v1/mlops/monitoring
curl http://localhost:8001/api/v1/mlops/ab-testing
```

## 📋 Checklist

- [ ] The dependencies are installed (`pip install -r requirements.txt`)
- [ ] The `.env` file is created and configured
- [ ] Docker Desktop is running
- [ ] The Docker services are started (`docker-compose up -d`)
- [ ] MongoDB is running
- [ ] RabbitMQ is running (or Kafka)
- [ ] The Application is started
- [ ] The tests ran successfully

## 📚 Documentation

For more information:

- **[MLOPS_FEATURES.md](docs/MLOPS_FEATURES.md)** - Complete guide to using the features
- **[MLOPS_SETUP_GUIDE.md](MLOPS_SETUP_GUIDE.md)** - Detailed setup guide
- **[MLOPS_IMPLEMENTATION_SUMMARY.md](MLOPS_IMPLEMENTATION_SUMMARY.md)** - Implementation summary

## 🔍 New API Endpoints

### Model Monitoring
- `GET /api/v1/mlops/monitoring` - Monitoring status for all models
- `GET /api/v1/mlops/monitoring/{model_id}` - Monitoring status for one model
- `POST /api/v1/mlops/monitoring/{model_id}/record` - Record a prediction

### A/B Testing
- `POST /api/v1/mlops/ab-testing/create` - Create an A/B test
- `GET /api/v1/mlops/ab-testing` - List active tests
- `GET /api/v1/mlops/ab-testing/{test_id}` - Test results
- `POST /api/v1/mlops/ab-testing/{test_id}/select-model` - Select a model
- `POST /api/v1/mlops/ab-testing/{test_id}/record` - Record a result
- `POST /api/v1/mlops/ab-testing/{test_id}/stop` - Stop a test

### Messaging
- `POST /api/v1/mlops/messaging/publish` - Publish a message
- `GET /api/v1/mlops/messaging/status` - Connection status

### Multi-Modality
- `POST /api/v1/multi-modality/process-image` - Process an image
- `POST /api/v1/multi-modality/process-text` - Process text
- `POST /api/v1/multi-modality/process-multi-modality` - Simultaneous processing

## 🎯 Usage examples

### Example 1: Recording a prediction for Monitoring

```python
import requests

response = requests.post(
    "http://localhost:8001/api/v1/mlops/monitoring/model_123/record",
    json={
        "features": {"age": 65, "bmi": 25},
        "prediction": 1,
        "probability": [0.2, 0.8],
        "ground_truth": 1
    }
)
```

### Example 2: Creating an A/B test

```python
response = requests.post(
    "http://localhost:8001/api/v1/mlops/ab-testing/create",
    json={
        "test_name": "New Model Test",
        "control_model_id": "model_v1",
        "treatment_model_id": "model_v2",
        "traffic_split": 0.5
    }
)
test_id = response.json()["test_id"]
```

### Example 3: Processing text

```python
response = requests.post(
    "http://localhost:8001/api/v1/multi-modality/process-text",
    json={
        "text": "CT scan shows mass in esophagus. Tumor size: 2.5 cm.",
        "report_type": "radiology"
    }
)
entities = response.json()["extracted_entities"]
```

## 🆘 Troubleshooting

If a problem occurs:

1. **Check the Docker logs:**
   ```bash
   docker-compose logs rabbitmq
   docker-compose logs mongodb
   ```

2. **Check the Application logs:**
   - The logs are displayed in the console

3. **Run the tests:**
   ```bash
   python scripts/test_mlops.py
   ```

4. **Check the documentation:**
   - [MLOPS_SETUP_GUIDE.md](MLOPS_SETUP_GUIDE.md) - Troubleshooting section

## ✨ Important notes

1. **Model Monitoring**: For better performance, at least 100 predictions are needed
2. **A/B Testing**: For statistically valid results, at least 1000 predictions per variant are recommended
3. **Message Queue**: In the production environment, use persistent queues
4. **Multi-Modality**: DICOM and NIfTI files may be large

---

**Good luck! 🎉**

