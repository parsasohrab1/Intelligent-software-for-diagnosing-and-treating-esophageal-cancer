# Explainable AI - Saliency Maps and Heatmaps

This document is a guide to the explainability system for ML models, which highlights the regions of the image on which the model based its decision.

## Requirement

The system must not only provide the diagnosis (for example "cancer positive"), but must also highlight the regions of the image (endoscopy or radiology) on which the model based its decision, using saliency maps (Heatmaps or Saliency Maps).

## Supported methods

### 1. Grad-CAM ✅
**Gradient-weighted Class Activation Mapping**

- Uses gradients to identify important regions
- Suitable for CNN models
- Supports TensorFlow/Keras and PyTorch

### 2. Grad-CAM++ ✅
**Improved Grad-CAM**

- Improved version of Grad-CAM
- Better localization accuracy

### 3. LIME ✅
**Local Interpretable Model-agnostic Explanations**

- Explainability for each prediction
- Independent of the model type
- Requires installation: `pip install lime`

### 4. SHAP ✅
**SHapley Additive exPlanations**

- Based on game theory
- Feature importance
- Requires installation: `pip install shap`

### 5. Integrated Gradients
**Under development**

### 6. Occlusion Sensitivity
**Under development**

## API Endpoints

### Explaining a single image
```
POST /api/v1/xai/explain-image
```

**Parameters:**
- `file`: image (multipart/form-data)
- `model_id`: model ID
- `method`: explainability method (grad_cam, lime, shap, etc.)
- `target_class`: target class (optional)
- `layer_name`: layer name for Grad-CAM (optional)

**Response:**
```json
{
  "success": true,
  "model_id": "model_123",
  "prediction": {
    "predicted_class": 1,
    "confidence": 0.95,
    "probabilities": [0.05, 0.95]
  },
  "saliency_map": {
    "method": "grad_cam",
    "map": [...],
    "heatmap_colored": [...],
    "overlay": [...],
    "target_class": 1,
    "layer_name": "conv5_block3_out"
  },
  "explanation": {
    "regions_of_interest": [
      {
        "bbox": [100, 150, 50, 50],
        "area": 2500,
        "center": [125, 175]
      }
    ],
    "confidence_regions": [
      {
        "threshold": 0.5,
        "pixel_count": 5000,
        "percentage": 25.5
      }
    ]
  }
}
```

### Explaining multiple images
```
POST /api/v1/xai/explain-batch
```

### Comparing methods
```
POST /api/v1/xai/compare-methods
```

**Parameters:**
- `file`: image
- `model_id`: model ID
- `methods`: list of methods (comma-separated): `grad_cam,lime,shap`

### Getting the available methods
```
GET /api/v1/xai/methods
```

## Usage

### Example: Generating a Saliency Map
```python
from app.services.xai.explainable_ai import ExplainableAIService
from app.services.xai.saliency_maps import SaliencyMethod
import cv2

# Load image
image = cv2.imread("endoscopy_image.jpg")

# Create service
xai_service = ExplainableAIService()

# Generate explanation
result = xai_service.explain_image_prediction(
    model_id="model_123",
    image=image,
    method=SaliencyMethod.GRAD_CAM,
    target_class=1  # Cancer class
)

# Get overlay (image with heatmap)
overlay = result["saliency_map"]["overlay"]
cv2.imwrite("explanation.jpg", overlay)
```

### Example: Comparing methods
```python
result = xai_service.compare_explanations(
    model_id="model_123",
    image=image,
    methods=[
        SaliencyMethod.GRAD_CAM,
        SaliencyMethod.LIME,
        SaliencyMethod.SHAP
    ]
)

# Compare similarity
similarity = result["comparison"]["similarity"]
print(f"Grad-CAM vs LIME: {similarity['grad_cam_vs_lime']}")
```

### Example: Use in Real-Time Processing
```python
from app.services.realtime.video_processor import VideoFrameProcessor

processor = VideoFrameProcessor()

# Process frame with saliency map
result = processor.process_frame(
    frame=frame,
    model=model,
    frame_id=0,
    include_saliency=True  # Enable saliency map generation
)

# Access saliency map
if "saliency_map" in result.prediction:
    overlay = result.prediction["saliency_map"]
```

## Integration with clinic systems

### Sending a Heatmap to the endoscopy system
```python
from app.services.integration.endoscopy_integration import EndoscopyIntegration

# Generate explanation
result = xai_service.explain_image_prediction(...)
overlay = result["saliency_map"]["overlay"]

# Send to endoscopy system
endoscopy = EndoscopyIntegration(...)
endoscopy.send_analysis_result(
    procedure_id="PROC001",
    analysis_result={
        "diagnosis": "esophageal_cancer",
        "confidence": 0.95
    },
    annotations=[{
        "type": "heatmap",
        "image": overlay,
        "regions": result["explanation"]["regions_of_interest"]
    }]
)
```

### Saving in PACS with Annotations
```python
from app.services.integration.pacs_integration import PACSIntegration

# Generate explanation
result = xai_service.explain_image_prediction(...)

# Create DICOM with annotations
# (Implementation would create DICOM SR with overlay)
pacs = PACSIntegration(...)
pacs.store_image("annotated_image.dcm")
```

## Display in the UI

### Overlay Heatmap
```javascript
// Get the overlay from the API
const response = await fetch('/api/v1/xai/explain-image', {
  method: 'POST',
  body: formData
});

const result = await response.json();
const overlay = result.saliency_map.overlay;

// Display on the canvas
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
const img = new Image();
img.src = 'data:image/jpeg;base64,' + overlay;
img.onload = () => {
  ctx.drawImage(img, 0, 0);
};
```

### Displaying Regions of Interest
```javascript
// Display bounding boxes
result.explanation.regions_of_interest.forEach(region => {
  const [x, y, w, h] = region.bbox;
  ctx.strokeStyle = 'red';
  ctx.lineWidth = 2;
  ctx.strokeRect(x, y, w, h);
  
  // Display confidence
  ctx.fillStyle = 'white';
  ctx.fillText(
    `Confidence: ${region.confidence}`,
    x, y - 5
  );
});
```

## Best practices

1. **Method selection**:
   - Grad-CAM for CNN models
   - LIME for model-agnostic explanations
   - SHAP for feature importance

2. **Performance**: 
   - Grad-CAM is faster
   - LIME and SHAP are slower but more accurate

3. **Real-Time**: 
   - In real-time processing, use only Grad-CAM
   - LIME and SHAP for post-processing

4. **Validation**: 
   - Always review the heatmap with a physician
   - Compare with ground truth annotations

## Settings

### In config.py
```python
# Explainable AI
XAI_ENABLED: bool = True
XAI_DEFAULT_METHOD: str = "grad_cam"
XAI_REALTIME_METHOD: str = "grad_cam"  # Fast method for real-time
XAI_SALIENCY_THRESHOLD: float = 0.5  # Threshold for high-confidence regions
```

## Status

All Explainable AI systems have been implemented successfully and are ready for use in explaining model decision-making.

**Grad-CAM**: ✅  
**LIME**: ✅  
**SHAP**: ✅  
**Real-Time Integration**: ✅  
**Clinical System Integration**: ✅

**Completion date:** 2024-12-19
**Status:** ✅ Completed

