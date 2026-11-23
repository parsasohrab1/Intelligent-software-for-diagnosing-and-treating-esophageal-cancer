# CI/CD/MLOps Pipeline for ML Models

This document is a complete guide to the CI/CD/MLOps system for regular model updates and monitoring performance in the production environment.

## Requirements

### Continuous monitoring
- **Data Drift Detection**: Detecting changes in the data distribution
- **Model Decay Detection**: Detecting a decline in model performance
- **Equipment Changes**: Detecting changes in imaging equipment
- **Population Changes**: Detecting changes in the patient population

### Regular updates
- **Automated Retraining**: Automatic retraining
- **CI/CD Pipeline**: A complete pipeline for deployment
- **A/B Testing**: Testing new models before production
- **Versioning & Rollback**: Version management and rollback capability

## Implemented systems

### 1. CI/CD Pipeline ✅

A complete pipeline for training, validating, testing and deploying models

**Stages:**
1. **Data Collection**: Collect data for training
2. **Data Validation**: Validate the data
3. **Model Training**: Train the model
4. **Model Validation**: Validate the model
5. **Model Testing**: Test the model
6. **A/B Testing**: Set up the A/B test
7. **Model Deployment**: Deploy the model
8. **Production Monitoring**: Set up monitoring

**API Endpoints:**
- `POST /api/v1/mlops/cicd/run-pipeline` - Run the pipeline
- `GET /api/v1/mlops/cicd/pipeline-history` - Pipeline history
- `GET /api/v1/mlops/cicd/check-retrain/{model_id}` - Check the need for retraining

### 2. Automated Retraining ✅

Condition-based automated retraining system

**Retraining triggers:**
- **Scheduled**: Scheduled (for example every 30 days)
- **Drift Detected**: Data drift detected
- **Decay Detected**: Model decay detected
- **Manual**: Manual
- **Data Accumulation**: New data accumulation

**API Endpoints:**
- `POST /api/v1/mlops/retraining/start` - Start automated retraining
- `POST /api/v1/mlops/retraining/stop` - Stop automated retraining
- `POST /api/v1/mlops/retraining/trigger` - Manually trigger retraining
- `GET /api/v1/mlops/retraining/history` - Retraining history
- `GET /api/v1/mlops/retraining/stats` - Retraining statistics

### 3. Production Model Monitoring ✅

Advanced monitoring of models in the production environment

**Checks:**
- **Data Drift**: Advanced drift check on the features
- **Model Performance**: Check model performance
- **Prediction Distribution**: Check the distribution of predictions
- **Feature Importance Drift**: Change in feature importance
- **Equipment Changes**: Changes in equipment
- **Population Changes**: Changes in the patient population

**API Endpoints:**
- `GET /api/v1/mlops/production-monitoring` - Monitor all models
- `GET /api/v1/mlops/production-monitoring/{model_id}` - Monitor a single model
- `GET /api/v1/mlops/production-monitoring/alerts` - Get the alerts

### 4. Advanced Alerting System ✅

Advanced alerting system for important events

**Alert levels:**
- **INFO**: Informational
- **WARNING**: Warning
- **CRITICAL**: Critical

**Alert types:**
- Data drift detected
- Model decay detected
- Equipment changes
- Population changes

### 5. Model Versioning & Rollback ✅

Model version management and rollback capability

**Features:**
- Semantic versioning (major.minor.patch)
- Version history
- Rollback to previous version
- Promotion workflow (Development → Staging → Production)

**API Endpoints:**
- `POST /api/v1/mlops/versioning/create-version` - Create a new version
- `GET /api/v1/mlops/versioning/{model_id}/versions` - Get the versions
- `POST /api/v1/mlops/versioning/{version_id}/promote-to-production` - Promote to production
- `POST /api/v1/mlops/versioning/{model_id}/rollback` - Rollback

### 6. A/B Testing ✅

Test new models before production

**Features:**
- Traffic splitting
- Performance comparison
- Statistical significance testing
- Automatic winner selection

## Usage

### Example: Running the CI/CD Pipeline
```python
from app.services.mlops.cicd_pipeline import MLModelCICDPipeline

pipeline = MLModelCICDPipeline()
result = pipeline.run_pipeline(
    model_type="RandomForest",
    trigger_reason="drift_detected"
)

print(f"Pipeline status: {result.status}")
print(f"New model ID: {result.model_id}")
```

### Example: Starting Automated Retraining
```python
from app.services.mlops.automated_retraining import AutomatedRetraining

retraining = AutomatedRetraining()
retraining.start_automated_retraining()

# System will automatically:
# - Check for drift every hour
# - Check for decay every hour
# - Run daily retraining check at 2 AM
```

### Example: Production Monitoring
```python
from app.services.mlops.production_monitoring import ProductionModelMonitoring

monitoring = ProductionModelMonitoring()
results = monitoring.monitor_production_models()

for model_id, result in results.items():
    print(f"Model {model_id}:")
    print(f"  Health Score: {result['overall_health']}")
    print(f"  Alerts: {len(result['alerts'])}")
```

### Example: Rollback
```python
from app.services.mlops.model_versioning import ModelVersioning

versioning = ModelVersioning()
previous_version = versioning.rollback_to_previous("RandomForest_20240101")

print(f"Rolled back to version {previous_version.version_number}")
```

## Suggested workflow

### 1. Continuous monitoring
```
Production Model → Monitoring → Detect Issues → Trigger Retraining
```

### 2. Automated Retraining
```
Drift/Decay Detected → Check Conditions → Run CI/CD Pipeline → A/B Test → Deploy
```

### 3. A/B Testing
```
New Model → A/B Test (10% traffic) → Monitor Performance → Increase Traffic → Full Deployment
```

### 4. Rollback
```
Issue Detected → Rollback to Previous Version → Investigate → Fix → Retrain
```

## Settings

### In config.py
```python
# Model Monitoring
MODEL_MONITORING_ENABLED: bool = True
DATA_DRIFT_THRESHOLD: float = 0.1
MODEL_DECAY_THRESHOLD: float = 0.05
MONITORING_WINDOW_SIZE: int = 1000
MONITORING_CHECK_INTERVAL: int = 3600  # 1 hour

# A/B Testing
AB_TESTING_ENABLED: bool = True
AB_TEST_DEFAULT_TRAFFIC_SPLIT: float = 0.5
```

## Best practices

1. **Continuous monitoring**: Monitor all production models
2. **Regular retraining**: Retrain based on conditions or a schedule
3. **A/B Testing**: Always test new models with an A/B test
4. **Versioning**: Keep all versions
5. **Rollback Plan**: Always have a plan for rollback
6. **Documentation**: Document all changes
7. **Alerting**: Set up appropriate alerts

## Key metrics

### Data Drift
- **Threshold**: 0.1 (Kolmogorov-Smirnov statistic)
- **Check Frequency**: Every 100 predictions or every hour
- **Action**: Retrain if drift detected

### Model Decay
- **Threshold**: 0.05 (5% accuracy drop)
- **Check Frequency**: Every 100 predictions with ground truth
- **Action**: Retrain if decay detected

### Health Score
- **Range**: 0.0 - 1.0
- **Good**: > 0.8
- **Warning**: 0.6 - 0.8
- **Critical**: < 0.6

## Status

All CI/CD/MLOps systems have been implemented successfully and are ready for use in monitoring and updating models in the production environment.

**Completion date:** 2024-12-19
**Status:** ✅ Completed

