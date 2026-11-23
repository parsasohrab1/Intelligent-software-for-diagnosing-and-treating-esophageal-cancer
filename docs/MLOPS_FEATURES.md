# Guide to MLOps and Multimodal Processing Features

This document is a guide to using the new MLOps and multimodal processing features that have been added to the system.

## Table of Contents

1. [Model Monitoring](#model-monitoring)
2. [Real-time Messaging](#real-time-messaging)
3. [A/B Testing Framework](#ab-testing-framework)
4. [Multi-Modality Data Processing](#multi-modality-data-processing)

---

## Model Monitoring

### Checking Data Drift and Model Decay

The model monitoring system automatically tracks changes in the data distribution (Data Drift) and the decline in model performance (Model Decay).

### Settings

In the file `app/core/config.py`:

```python
MODEL_MONITORING_ENABLED: bool = True
DATA_DRIFT_THRESHOLD: float = 0.1  # threshold for detecting drift
MODEL_DECAY_THRESHOLD: float = 0.05  # threshold for detecting performance decline
MONITORING_WINDOW_SIZE: int = 1000  # number of predictions for monitoring
```

### API Endpoints

#### Getting the monitoring status for a single model

```http
GET /api/v1/mlops/monitoring/{model_id}
```

**Response:**
```json
{
  "model_id": "RandomForest_20240101_120000",
  "drift_status": {
    "drift_detected": false,
    "timestamp": "2024-01-01T12:00:00",
    "feature_drifts": {}
  },
  "decay_status": {
    "decay_detected": false,
    "current_accuracy": 0.95,
    "baseline_accuracy": 0.96,
    "accuracy_decay": 0.01
  },
  "recent_alerts": []
}
```

#### Getting the monitoring status for all models

```http
GET /api/v1/mlops/monitoring
```

#### Recording a prediction for monitoring

```http
POST /api/v1/mlops/monitoring/{model_id}/record
Content-Type: application/json

{
  "features": {
    "age": 65,
    "bmi": 25.5,
    "smoking_years": 20
  },
  "prediction": 1,
  "probability": [0.2, 0.8],
  "ground_truth": 1
}
```

### Automatic use

When you use the `/api/v1/ml-models/predict` endpoint, predictions are recorded automatically for monitoring (if `MODEL_MONITORING_ENABLED=True`).

---

## Real-time Messaging

### Kafka and RabbitMQ support

The system supports both the Kafka and RabbitMQ messaging platforms.

### Settings

In the file `app/core/config.py`:

```python
MESSAGE_QUEUE_TYPE: str = "rabbitmq"  # or "kafka"

# RabbitMQ settings
RABBITMQ_HOST: str = "localhost"
RABBITMQ_PORT: int = 5672
RABBITMQ_USER: str = "guest"
RABBITMQ_PASSWORD: str = "guest"

# Kafka settings
KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
KAFKA_TOPIC_PATIENT_DATA: str = "patient-data"
KAFKA_TOPIC_IMAGING_DATA: str = "imaging-data"
KAFKA_TOPIC_ALERTS: str = "alerts"
```

### API Endpoints

#### Sending a message

```http
POST /api/v1/mlops/messaging/publish
Content-Type: application/json

{
  "topic": "patient_data",
  "message": {
    "patient_id": "P001",
    "event_type": "new_imaging",
    "data": {
      "modality": "CT",
      "timestamp": "2024-01-01T12:00:00"
    }
  }
}
```

#### Getting the messaging status

```http
GET /api/v1/mlops/messaging/status
```

**Response:**
```json
{
  "queue_type": "rabbitmq",
  "connected": true
}
```

### Usage in code

```python
from app.services.messaging.message_queue import get_message_queue

queue = get_message_queue()

# Send a message
queue.publish("patient_data", {
    "patient_id": "P001",
    "event": "new_data"
})

# Receive a message (in a background worker)
def process_message(message):
    print(f"Received: {message}")

queue.subscribe("patient_data", process_message)
```

---

## A/B Testing Framework

### Creating and managing A/B tests

This framework makes it possible to deploy and test new model versions alongside the current model.

### API Endpoints

#### Creating an A/B test

```http
POST /api/v1/mlops/ab-testing/create
Content-Type: application/json

{
  "test_name": "New RandomForest Model Test",
  "control_model_id": "RandomForest_20240101_120000",
  "treatment_model_id": "RandomForest_20240102_120000",
  "traffic_split": 0.5,
  "metric": "accuracy"
}
```

**Response:**
```json
{
  "test_id": "ab_test_20240102_120000",
  "message": "A/B test created successfully"
}
```

#### List of active tests

```http
GET /api/v1/mlops/ab-testing
```

#### Selecting a model for the A/B test

```http
POST /api/v1/mlops/ab-testing/{test_id}/select-model?user_id=user123
```

**Response:**
```json
{
  "model_id": "RandomForest_20240102_120000",
  "variant": "treatment",
  "test_id": "ab_test_20240102_120000"
}
```

#### Recording a test result

```http
POST /api/v1/mlops/ab-testing/{test_id}/record
Content-Type: application/json

{
  "variant": "treatment",
  "prediction": 1,
  "ground_truth": 1,
  "metrics": {
    "confidence": 0.95
  }
}
```

#### Getting the test results

```http
GET /api/v1/mlops/ab-testing/{test_id}
```

**Response:**
```json
{
  "test_id": "ab_test_20240102_120000",
  "test_name": "New RandomForest Model Test",
  "status": "active",
  "control": {
    "model_id": "RandomForest_20240101_120000",
    "predictions": 1000,
    "accuracy": 0.92
  },
  "treatment": {
    "model_id": "RandomForest_20240102_120000",
    "predictions": 1000,
    "accuracy": 0.95
  },
  "improvement": 0.03,
  "statistical_significance": {
    "chi2": 8.5,
    "p_value": 0.003,
    "significant": true
  }
}
```

#### Stopping an A/B test

```http
POST /api/v1/mlops/ab-testing/{test_id}/stop?winner=treatment
```

### Workflow

1. Create an A/B test with a control model and a new model
2. Use the `select-model` endpoint to select a model on each request
3. Record the prediction results
4. Review the results and statistical analysis
5. Stop the test and choose the winner

---

## Multi-Modality Data Processing

### Processing medical images and text reports

This system makes it possible to process medical images (CT, MRI, DICOM, NIfTI) and unstructured text reports simultaneously.

### Supported formats

- **Images:** DICOM (.dcm), NIfTI (.nii, .nii.gz), PNG, JPG, TIFF
- **Reports:** Raw text, radiology reports, clinical reports

### Settings

```python
MULTI_MODALITY_ENABLED: bool = True
IMAGE_PROCESSING_BACKEND: str = "opencv"  # or "pillow"
TEXT_PROCESSING_BACKEND: str = "spacy"  # or "nltk"
MAX_IMAGE_SIZE_MB: int = 50
SUPPORTED_IMAGE_FORMATS: List[str] = ["dicom", "nifti", "png", "jpg", "jpeg", "tiff"]
```

### API Endpoints

#### Image processing

```http
POST /api/v1/multi-modality/process-image
Content-Type: multipart/form-data

file: [image file]
modality: CT
text_report: "Findings: Mass in esophagus..."
```

**Response:**
```json
{
  "modality": "CT",
  "processed_at": "2024-01-01T12:00:00",
  "image": {
    "file_path": "/tmp/image.dcm",
    "format": "dicom",
    "file_size_mb": 2.5,
    "dicom_metadata": {
      "patient_id": "P001",
      "study_date": "20240101",
      "modality": "CT"
    },
    "image_statistics": {
      "shape": [512, 512, 100],
      "mean_value": 125.5,
      "std_value": 45.2
    }
  },
  "text_report": {
    "text_length": 500,
    "word_count": 80,
    "extracted_entities": {
      "pathologies": ["tumor", "mass"],
      "anatomical_structures": ["esophagus"]
    },
    "findings": [
      "Mass in esophagus",
      "Wall thickness increased"
    ],
    "measurements": [
      {"value": 2.5, "unit": "cm", "text": "2.5 cm"}
    ]
  }
}
```

#### Text processing

```http
POST /api/v1/multi-modality/process-text
Content-Type: application/json

{
  "text": "CT scan shows mass in esophagus...",
  "report_type": "radiology"
}
```

#### Multimodal processing (image + text)

```http
POST /api/v1/multi-modality/process-multi-modality
Content-Type: multipart/form-data

file: [image file]
modality: MRI
text_report: "MRI findings: ..."
```

### Usage in code

```python
from app.services.data_processing.multi_modality import MultiModalityProcessor

processor = MultiModalityProcessor()

# Image processing
result = processor.process_imaging_data(
    image_path="path/to/image.dcm",
    modality="CT",
    text_report="Findings: ..."
)

# Text processing
text_result = processor.process_text_only(
    text="Clinical report...",
    report_type="clinical"
)
```

---

## Installation and Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setting up the Message Queue

#### RabbitMQ

```bash
# With Docker
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management

# Or with docker-compose
docker-compose up -d rabbitmq
```

#### Kafka

```bash
# With Docker
docker-compose up -d kafka zookeeper
```

### 3. Setting the environment variables

Create the `.env` file:

```env
MESSAGE_QUEUE_TYPE=rabbitmq
RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
MODEL_MONITORING_ENABLED=true
MULTI_MODALITY_ENABLED=true
```

### 4. Setting up MongoDB (for the Model Registry and Monitoring)

```bash
docker-compose up -d mongodb
```

---

## Usage examples

### Example 1: Model monitoring

```python
from app.services.mlops.model_monitoring import ModelMonitoring

monitoring = ModelMonitoring()

# Record a prediction
monitoring.record_prediction(
    model_id="model_123",
    features={"age": 65, "bmi": 25},
    prediction=1,
    ground_truth=1
)

# Check the status
status = monitoring.get_monitoring_status("model_123")
print(status)
```

### Example 2: A/B testing

```python
from app.services.mlops.ab_testing import ABTestManager

ab_manager = ABTestManager()

# Create a test
test_id = ab_manager.create_ab_test(
    test_name="New Model Test",
    control_model_id="model_v1",
    treatment_model_id="model_v2",
    traffic_split=0.5
)

# Select a model
model_id, variant = ab_manager.select_model(test_id, user_id="user123")

# Record a result
ab_manager.record_prediction_result(
    test_id=test_id,
    variant=variant,
    prediction=1,
    ground_truth=1
)

# Get the results
results = ab_manager.get_test_results(test_id)
print(results)
```

### Example 3: Multimodal processing

```python
from app.services.data_processing.multi_modality import MultiModalityProcessor

processor = MultiModalityProcessor()

# Process a DICOM image with a report
result = processor.process_imaging_data(
    image_path="patient_scan.dcm",
    modality="CT",
    text_report="CT scan shows esophageal mass..."
)

print(result["image"]["dicom_metadata"])
print(result["text_report"]["extracted_entities"])
```

---

## Important Notes

1. **Model Monitoring**: For better performance, at least 100 predictions are needed to check for drift and decay.

2. **A/B Testing**: For statistically valid results, at least 1000 predictions per variant are recommended.

3. **Message Queue**: In the production environment, use persistent queues so that messages are not lost on restart.

4. **Multi-Modality**: DICOM and NIfTI files may be large. Set the maximum size in the settings.

---

## Troubleshooting

### Problem: Model Monitoring does not work

- Check that MongoDB is available
- Check that `MODEL_MONITORING_ENABLED=True`
- Check the logs for errors

### Problem: The Message Queue does not connect

- Check that RabbitMQ or Kafka is running
- Check the connection settings in `.env`
- Check the connection logs

### Problem: Image processing gives an error

- Check that the required libraries are installed (pydicom, nibabel, opencv-python)
- Check the file size (it must not exceed `MAX_IMAGE_SIZE_MB`)
- Check the file format (it must be in `SUPPORTED_IMAGE_FORMATS`)

---

## Support

For questions and issues, please create an issue in the repository.

