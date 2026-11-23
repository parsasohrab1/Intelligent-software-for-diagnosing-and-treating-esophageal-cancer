# Native Integration with Clinic Systems

This document is a guide to integrating with existing clinic systems.

## Supported systems

### 1. PACS (Picture Archiving and Communication System) ✅

Integration with PACS systems for receiving and sending DICOM images

**Features:**
- C-STORE: Store DICOM images
- C-FIND: Search studies
- C-MOVE: Move studies
- DICOM networking support

**API Endpoints:**
- `POST /api/v1/integration/pacs/connect` - Connect to PACS
- `POST /api/v1/integration/pacs/store-image` - Store a DICOM image
- `GET /api/v1/integration/pacs/find-studies` - Search studies

### 2. Endoscopy Software ✅

Integration with endoscopy software

**Supported systems:**
- Olympus
- Pentax
- Fujifilm
- Karl Storz
- Generic (for other systems)

**Features:**
- Receive a live video stream
- Receive procedure data
- Send analysis results
- Get the list of a patient's procedures

**API Endpoints:**
- `POST /api/v1/integration/endoscopy/connect` - Connect to the endoscopy system
- `GET /api/v1/integration/endoscopy/video-stream` - Get the video stream
- `POST /api/v1/integration/endoscopy/send-analysis` - Send the analysis result

### 3. EHR (Electronic Health Records) ✅

Integration with EHR systems using HL7 FHIR

**Supported systems:**
- Epic
- Cerner
- Allscripts
- Athenahealth
- Generic FHIR
- HL7 v2

**Features:**
- Get patient information (FHIR Patient)
- Create an Observation (FHIR Observation)
- Create a Diagnostic Report (FHIR DiagnosticReport)
- Search patients
- Get a patient's Observations

**API Endpoints:**
- `POST /api/v1/integration/ehr/connect` - Connect to the EHR
- `GET /api/v1/integration/ehr/patient/{patient_id}` - Get patient information
- `POST /api/v1/integration/ehr/create-observation` - Create an Observation
- `POST /api/v1/integration/ehr/create-diagnostic-report` - Create a Diagnostic Report

## Adapter Pattern

The system uses the Adapter pattern to simplify integration with different systems.

**Benefits:**
- Unified interface for different systems
- Add new systems without changing existing code
- Centralized connection management

## Integration Manager

Centralized management of all integrations

**Features:**
- Register and manage adapters
- Simultaneous connect/disconnect
- Get data from all systems
- Send results to all systems

## Unified API Endpoints

### Connection status
```
GET /api/v1/integration/status
```

### Connect/disconnect
```
POST /api/v1/integration/connect-all
POST /api/v1/integration/disconnect-all
```

### Get data from all systems
```
GET /api/v1/integration/patient/{patient_id}/all-systems
```

### Send results to all systems
```
POST /api/v1/integration/patient/{patient_id}/send-results
```

## Usage

### Example: Connecting to PACS
```python
from app.services.integration.pacs_integration import PACSIntegration, PACSConnection

connection = PACSConnection(
    host="pacs.hospital.com",
    port=11112,
    ae_title="INESCAPE"
)

pacs = PACSIntegration(connection)

# Store image
result = pacs.store_image("image.dcm")

# Find studies
studies = pacs.find_studies(patient_id="P12345")
```

### Example: Connecting to the endoscopy system
```python
from app.services.integration.endoscopy_integration import (
    EndoscopyIntegration,
    EndoscopyConnection,
    EndoscopySystemType
)

connection = EndoscopyConnection(
    system_type=EndoscopySystemType.OLYMPUS,
    api_endpoint="http://endoscopy.hospital.com/api"
)

endoscopy = EndoscopyIntegration(connection)

# Get video stream
stream_url = endoscopy.get_live_video_stream()

# Send analysis result
endoscopy.send_analysis_result(
    procedure_id="PROC001",
    analysis_result={"diagnosis": "esophageal_cancer", "confidence": 0.95}
)
```

### Example: Connecting to the EHR
```python
from app.services.integration.ehr_integration import (
    EHRIntegration,
    EHRConnection,
    EHRSystemType
)

connection = EHRConnection(
    system_type=EHRSystemType.EPIC,
    fhir_base_url="https://fhir.epic.com/api/FHIR/R4",
    client_id="client_id",
    client_secret="client_secret",
    use_oauth=True
)

ehr = EHRIntegration(connection)
ehr.authenticate()

# Get patient
patient = ehr.get_patient("P12345")

# Create observation
observation = ehr.create_observation(
    patient_id="P12345",
    observation_data={
        "code": "33747-0",
        "display": "Esophageal cancer risk score",
        "value": 0.85,
        "unit": "score"
    }
)
```

### Example: Using the Integration Manager
```python
from app.services.integration.integration_adapter import (
    IntegrationManager,
    PACSAdapter,
    EndoscopyAdapter,
    EHRAdapter,
    IntegrationType
)

# Create manager
manager = IntegrationManager()

# Register adapters
pacs_adapter = PACSAdapter(pacs_connection)
endoscopy_adapter = EndoscopyAdapter(endoscopy_connection)
ehr_adapter = EHRAdapter(ehr_connection)

manager.register_adapter(IntegrationType.PACS, pacs_adapter)
manager.register_adapter(IntegrationType.ENDOSCOPY, endoscopy_adapter)
manager.register_adapter(IntegrationType.EHR, ehr_adapter)

# Connect all
manager.connect_all()

# Get patient data from all systems
patient_data = manager.get_patient_data_from_all("P12345")

# Send results to all systems
manager.send_results_to_all("P12345", {
    "analysis": {"diagnosis": "esophageal_cancer"},
    "annotations": [...]
})
```

## Unified workflow

### 1. Get data from the systems
```
Patient ID → Integration Manager → PACS + Endoscopy + EHR
    ↓
Combined Patient Data
```

### 2. Processing and analysis
```
Combined Data → ML Model → Analysis Results
```

### 3. Send results to the systems
```
Analysis Results → Integration Manager → PACS + Endoscopy + EHR
```

## Settings

### In config.py
```python
# PACS
PACS_ENABLED: bool = True
PACS_HOST: str = "localhost"
PACS_PORT: int = 11112
PACS_AE_TITLE: str = "INESCAPE"

# Endoscopy
ENDOSCOPY_ENABLED: bool = True
ENDOSCOPY_SYSTEM_TYPE: str = "generic"

# EHR
EHR_ENABLED: bool = True
EHR_SYSTEM_TYPE: str = "generic_fhir"
EHR_FHIR_BASE_URL: str = ""
EHR_USE_OAUTH: bool = True
```

## Best practices

1. **Authentication**: Use OAuth 2.0 for the EHR
2. **Error Handling**: Handle errors so the workflow is not disrupted
3. **Caching**: Cache connections for better performance
4. **Monitoring**: Monitor the connection status
5. **Fallback**: A fallback system in case of disconnection
6. **Security**: Encrypt data in transit

## Security

- **TLS/SSL**: Use TLS for connections
- **OAuth 2.0**: Authentication for the EHR
- **API Keys**: Use API keys for the different systems
- **Access Control**: Access control based on user role

## Status

All integration systems have been implemented successfully and are ready for integration with existing clinic systems.

**Completion date:** 2024-12-19
**Status:** ✅ Completed

