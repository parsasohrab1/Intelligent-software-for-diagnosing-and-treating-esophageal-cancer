# Predicting Response to Neoadjuvant Treatment

This document is a guide to the system for predicting a patient's response to neoadjuvant chemotherapy or radiotherapy.

## Requirement

The system must, based on:
- **Biomarker features**: PD-L1, MSI, HER2, mutations, CNV, gene expression
- **Radiomics**: Features extracted from medical images

predict, with high accuracy and before treatment begins (neoadjuvant), the probability of a patient's successful response.

## Implemented systems

### 1. Radiomics Feature Extraction ✅

Extracting radiomics features from medical images

**Feature categories:**
- **First-Order Features**: Mean, Std, Variance, Skewness, Kurtosis, Entropy
- **Shape Features**: Area, Perimeter, Compactness, Sphericity, Eccentricity
- **Texture Features**: GLCM-based (Contrast, Homogeneity, Energy, Correlation)
- **Wavelet Features**: Multi-resolution analysis
- **Gradient Features**: Edge and gradient-based features

**Files:**
- `app/services/radiomics/radiomics_extractor.py`

### 2. Treatment Response Predictor ✅

Predicting the response to neoadjuvant treatment

**Features:**
- Combining biomarkers and radiomics
- Prediction with an ML model or rule-based
- Calculating the contribution of each factor
- Identifying key factors
- Generating clinical recommendations

**Files:**
- `app/services/treatment_response/treatment_response_predictor.py`

## API Endpoints

### Treatment response prediction
```
POST /api/v1/treatment-response/predict
```

**Request Body:**
```json
{
  "patient_id": "CAN001",
  "treatment_type": "Chemotherapy",
  "model_id": "optional_model_id",
  "use_imaging": true
}
```

**Response:**
```json
{
  "patient_id": "CAN001",
  "treatment_type": "Chemotherapy",
  "response_probability": 0.75,
  "response_category": "High",
  "confidence": 0.85,
  "biomarkers_contribution": {
    "PD-L1": 0.8,
    "MSI-H": 0.0,
    "HER2": 0.0,
    "Mutation_Burden": 0.3
  },
  "radiomics_contribution": {
    "Texture_Homogeneity": 0.7,
    "First_Order_Entropy": 0.6,
    "Shape_Compactness": 0.5
  },
  "key_factors": [
    "PD-L1 (contribution: 0.80)",
    "Texture_Homogeneity (contribution: 0.70)"
  ],
  "recommendation": "High probability (75.0%) of successful response to Chemotherapy. Neoadjuvant Chemotherapy is strongly recommended. Key predictive factors: PD-L1 (contribution: 0.80), Texture_Homogeneity (contribution: 0.70).",
  "timestamp": "2024-12-19T10:30:00"
}
```

### Prediction with an image
```
POST /api/v1/treatment-response/predict-with-image
```

**Parameters:**
- `patient_id`: patient ID
- `treatment_type`: treatment type (Chemotherapy or Radiotherapy)
- `file`: image for extracting radiomics
- `model_id`: model ID (optional)

### Prediction history
```
GET /api/v1/treatment-response/patient/{patient_id}/history
```

## Usage

### Example: Treatment response prediction
```python
from app.services.treatment_response.treatment_response_predictor import TreatmentResponsePredictor

predictor = TreatmentResponsePredictor()

# Prepare biomarkers
biomarkers = {
    "pdl1_status": "positive",
    "pdl1_percentage": 60.0,
    "msi_status": "MSS",
    "her2_status": "negative",
    "mutations": {
        "TP53": True,
        "PIK3CA": False
    },
    "copy_number_variations": {},
    "gene_expression": {}
}

# Predict
prediction = predictor.predict_response(
    patient_id="CAN001",
    biomarkers=biomarkers,
    treatment_type="Chemotherapy"
)

print(f"Response probability: {prediction.response_probability:.1%}")
print(f"Category: {prediction.response_category}")
print(f"Recommendation: {prediction.recommendation}")
```

### Example: Extracting radiomics
```python
from app.services.radiomics.radiomics_extractor import RadiomicsExtractor
import cv2

extractor = RadiomicsExtractor()

# Load image
image = cv2.imread("ct_scan.jpg")

# Extract features
features = extractor.extract_features(
    image=image,
    modality="CT"
)

print(f"First-order features: {features['first_order']}")
print(f"Texture features: {features['texture']}")
```

## Prediction factors

### Biomarkers

1. **PD-L1**
   - Positive: Increased probability of response
   - Percentage: The higher, the better

2. **MSI-H**
   - MSI-H: Significantly increased probability of response
   - MSS: Moderate probability

3. **HER2**
   - Positive: For targeted therapy

4. **Mutation Burden**
   - High (>5 mutations): Increased probability of response

### Radiomics

1. **Texture Homogeneity**
   - Higher: Better probability of response

2. **First-Order Entropy**
   - Moderate (2-6): Better probability of response

3. **Shape Compactness**
   - Higher: Better probability of response

## Response categorization

- **High** (≥70%): High response - neoadjuvant treatment is strongly recommended
- **Moderate** (40-70%): Moderate response - treatment with close monitoring
- **Low** (<40%): Low response - consider alternative strategies

## Integration with CDS

The treatment response prediction system is integrated with the existing CDS system and can be used in treatment recommendations.

## Best practices

1. **Complete data**: Use both biomarkers and radiomics for better accuracy
2. **ML model**: Use trained models for higher accuracy
3. **Validation**: Always review the prediction with a physician
4. **Monitoring**: Monitor actual outcomes to improve the model

## Settings

### In config.py
```python
# Treatment Response Prediction
TREATMENT_RESPONSE_ENABLED: bool = True
TREATMENT_RESPONSE_DEFAULT_MODEL: str = "treatment_response_v1"
TREATMENT_RESPONSE_HIGH_THRESHOLD: float = 0.7
TREATMENT_RESPONSE_MODERATE_THRESHOLD: float = 0.4
```

## Status

All treatment response prediction systems have been implemented successfully and are ready for use in predicting patients' response to neoadjuvant treatment.

**Radiomics Extraction**: ✅  
**Biomarker Integration**: ✅  
**Treatment Response Prediction**: ✅  
**ML Model Support**: ✅  
**Clinical Recommendations**: ✅

**Completion date:** 2024-12-19
**Status:** ✅ Completed

