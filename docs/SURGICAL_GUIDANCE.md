# Real-Time Surgical Guidance

This document is a guide to the Real-Time surgical guidance system for endoscopy.

## Requirement

During surgery, the tool must:
- Delineate the tumor boundaries in Real-Time in endoscopy images (NBI/WLI)
- Estimate the possible depth of invasion
- Determine the safe resection margin
- Help the surgeon or endoscopy specialist determine the safe resection margin

## Implemented systems

### 1. Tumor Segmentation ✅

Real-Time tumor boundary detection

**Features:**
- NBI (Narrow Band Imaging) support
- WLI (White Light Imaging) support
- Automatic endoscopy mode detection
- Segmentation with an ML model or rule-based
- Extraction of tumor boundaries (contours)
- Area and perimeter calculation
- Bounding boxes

**Files:**
- `app/services/surgical_guidance/tumor_segmentation.py`

### 2. Depth Estimation ✅

Estimating the possible depth of tumor invasion

**Features:**
- Depth estimation based on intensity and texture
- Depth map
- Invasion level categorization:
  - **Superficial**: < 1mm (mucosa)
  - **Moderate**: 1-3mm (submucosa)
  - **Deep**: > 3mm (muscularis propria or beyond)
- Computing the confidence in the estimate

**Files:**
- `app/services/surgical_guidance/depth_estimation.py`

### 3. Safe Margin Calculator ✅

Calculating the safe resection margin

**Features:**
- Calculating the safe margin based on the depth of invasion
- Margin standards:
  - Superficial: 2mm
  - Moderate: 5mm
  - Deep: 10mm
- Calculating the resection area
- Safety Score
- Generating clinical recommendations

**Files:**
- `app/services/surgical_guidance/safe_margin_calculator.py`

### 4. Surgical Guidance System ✅

Comprehensive surgical guidance system

**Features:**
- Integration of all systems
- Real-Time processing (< 200ms)
- Creating a comprehensive overlay
- Text annotation

**Files:**
- `app/services/surgical_guidance/surgical_guidance_system.py`

## API Endpoints

### Processing a single frame
```
POST /api/v1/surgical-guidance/process-frame
```

**Parameters:**
- `file`: endoscopy image
- `endoscopy_mode`: endoscopy mode (nbi, wli, auto)
- `custom_margin_mm`: custom margin (millimeters)

**Response:**
```json
{
  "frame_id": 0,
  "processing_time_ms": 150.5,
  "tumor_count": 1,
  "tumor_boundaries": [
    {
      "area": 1250.5,
      "perimeter": 150.2,
      "centroid": [320, 240],
      "bbox": [200, 150, 240, 180],
      "confidence": 0.85
    }
  ],
  "depth_estimation": {
    "mean_depth_mm": 2.5,
    "max_depth_mm": 4.0,
    "min_depth_mm": 1.0,
    "invasion_level": "moderate",
    "confidence": 0.75
  },
  "safe_margin": {
    "margin_distance_mm": 5.0,
    "resection_area_mm2": 2500.0,
    "safety_score": 0.82,
    "recommendations": [
      "Recommended safe margin: 5.0mm (moderate invasion)",
      "Estimated invasion depth: 2.5mm (range: 1.0-4.0mm)",
      "High safety score: Resection margin appears adequate"
    ]
  },
  "overlay_image_base64": "...",
  "segmentation_confidence": 0.85
}
```

### Real-Time WebSocket Stream
```
WS /api/v1/surgical-guidance/real-time-stream
```

**Usage:**
- Client sends video frames as bytes
- Server returns surgical guidance results in JSON
- Latency: < 200ms per frame

### Getting the margin standards
```
GET /api/v1/surgical-guidance/margin-standards
```

## Usage

### Example: Processing a single frame
```python
from app.services.surgical_guidance.surgical_guidance_system import (
    SurgicalGuidanceSystem,
    EndoscopyMode
)
import cv2

# Load image
frame = cv2.imread("endoscopy_frame.jpg")

# Create system
guidance_system = SurgicalGuidanceSystem(endoscopy_mode=EndoscopyMode.NBI)

# Process
result = guidance_system.process_frame(
    frame=frame,
    frame_id=0
)

# Access results
print(f"Tumor count: {len(result.segmentation.tumor_boundaries)}")
print(f"Mean depth: {result.depth_estimation.mean_depth_mm}mm")
print(f"Safe margin: {result.safe_margin.margin_distance_mm}mm")
print(f"Safety score: {result.safe_margin.safety_score:.1%}")

# Save overlay
cv2.imwrite("guidance_overlay.jpg", result.overlay_image)
```

### Example: Real-Time Processing
```python
from app.services.realtime.video_processor import VideoFrameProcessor

processor = VideoFrameProcessor(target_fps=30, max_latency_ms=200.0)

# Process frame with surgical guidance
result = processor.process_frame(
    frame=frame,
    model=model,
    frame_id=0,
    include_surgical_guidance=True
)

# Access surgical guidance
if result.surgical_guidance:
    guidance = result.surgical_guidance
    print(f"Tumor count: {guidance['tumor_count']}")
    print(f"Depth: {guidance['mean_depth_mm']}mm")
    print(f"Margin: {guidance['margin_distance_mm']}mm")
```

## Overlay Visualization

### Colors
- **Red**: Tumor boundaries
- **Yellow**: Safe resection margin
- **Green**: Suggested resection contour
- **Blue-red**: Depth map (blue = superficial, red = deep)

### Annotation
- Number of tumors
- Depth of invasion
- Safe margin
- Resection area

## Safe margin standards

### Superficial Invasion (< 1mm)
- **Margin**: 2mm
- **Description**: Superficial invasion - mucosa only

### Moderate Invasion (1-3mm)
- **Margin**: 5mm
- **Description**: Moderate invasion - submucosa

### Deep Invasion (> 3mm)
- **Margin**: 10mm
- **Description**: Deep invasion - muscularis propria or beyond

## Integration with Real-Time Processing

The surgical guidance system is integrated with the Real-Time processing system and can be used during surgery.

## Best practices

1. **Real-Time**: Use a GPU for faster processing
2. **Calibration**: Calibrate pixels_per_mm based on the endoscope
3. **Validation**: Always review the results with a physician
4. **Safety**: Always use a safe margin
5. **Monitoring**: Monitor latency during surgery

## Settings

### In config.py
```python
# Surgical Guidance
SURGICAL_GUIDANCE_ENABLED: bool = True
SURGICAL_GUIDANCE_PIXELS_PER_MM: float = 10.0  # Calibration factor
SURGICAL_GUIDANCE_MARGIN_SUPERFICIAL: float = 2.0  # mm
SURGICAL_GUIDANCE_MARGIN_MODERATE: float = 5.0  # mm
SURGICAL_GUIDANCE_MARGIN_DEEP: float = 10.0  # mm
```

## Status

All surgical guidance systems have been implemented successfully and are ready for use in assisting the surgeon during surgery.

**Tumor Segmentation**: ✅  
**Depth Estimation**: ✅  
**Safe Margin Calculation**: ✅  
**Real-Time Processing**: ✅  
**WebSocket Support**: ✅

**Completion date:** 2024-12-19
**Status:** ✅ Completed

