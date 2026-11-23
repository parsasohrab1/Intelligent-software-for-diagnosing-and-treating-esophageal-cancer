# Real-Time Processing

This document is a guide to the real-time processing system for use in the endoscopy room.

## Requirements

### Latency
- **Maximum latency**: Under 200 milliseconds
- **Goal**: Instantaneous processing to assist diagnosis
- **Target FPS**: 30 frames per second

### Hardware
- **GPU/TPU**: For fast processing
- **Edge Computing**: Support for edge devices
- **Optimization**: To reduce latency

## Implemented features

### 1. Video Frame Processing
Processing video frames with low latency

**Features:**
- Optimized preprocessing
- Resolution reduction for more speed
- Automatic normalization
- GPU/TPU support

**Class:** `VideoFrameProcessor`

### 2. Video Stream Processing
Real-time video stream processing

**Features:**
- Multi-threaded processing
- Frame buffering
- Asynchronous processing
- Result queue management

**Class:** `VideoStreamProcessor`

### 3. Edge Computing Support
Edge Computing support

**Supported devices:**
- NVIDIA Jetson (TensorRT)
- Google Coral (Edge TPU)
- Raspberry Pi (TensorFlow Lite)
- Apple Silicon (Metal)
- Intel NUC (OpenVINO)

**Class:** `EdgeComputingManager`

## API Endpoints

### Single frame processing
```
POST /api/v1/realtime/video/process-frame
```

**Parameters:**
- `file`: image file (frame)
- `model_id`: model ID (optional)
- `max_latency_ms`: maximum latency (default: 200ms)

**Response:**
```json
{
  "frame_id": 0,
  "processing_time_ms": 45.2,
  "total_time_ms": 52.1,
  "prediction": {...},
  "confidence": 0.95,
  "annotations": [...],
  "meets_latency_requirement": true
}
```

### WebSocket for the video stream
```
WS /api/v1/realtime/video/stream
```

**Usage:**
- Client sends video frames as bytes
- Server returns processing results in real-time

### Performance statistics
```
GET /api/v1/realtime/video/stats
```

**Response:**
```json
{
  "total_frames": 1000,
  "avg_latency_ms": 45.2,
  "min_latency_ms": 12.5,
  "max_latency_ms": 198.3,
  "p95_latency_ms": 95.4,
  "p99_latency_ms": 145.2,
  "fps": 22.1,
  "latency_violations": 5,
  "violation_rate": 0.5,
  "device": "gpu"
}
```

### Edge device information
```
GET /api/v1/realtime/edge/device-info
```

### Start/stop the stream
```
POST /api/v1/realtime/video/start-stream
POST /api/v1/realtime/video/stop-stream
```

## Usage

### Example: Processing a single frame
```python
from app.services.realtime.video_processor import VideoFrameProcessor
import cv2

# Load frame
frame = cv2.imread("frame.jpg")

# Create processor
processor = VideoFrameProcessor(
    target_fps=30,
    max_latency_ms=200.0
)

# Process frame
result = processor.process_frame(frame, model=None, frame_id=0)

print(f"Processing time: {result.processing_time_ms}ms")
print(f"Meets requirement: {result.processing_time_ms <= 200}")
```

### Example: Processing a video stream
```python
from app.services.realtime.video_processor import VideoStreamProcessor

# Create stream processor
processor = VideoStreamProcessor(
    model=model,
    target_fps=30,
    max_latency_ms=200.0
)

# Start processing
processor.start_processing()

# Add frames
for frame in video_frames:
    processor.add_frame(frame)
    
    # Get result
    result = processor.get_result(timeout=0.1)
    if result:
        print(f"Frame {result.frame_id}: {result.processing_time_ms}ms")

# Stop processing
processor.stop_processing()

# Get stats
stats = processor.get_performance_stats()
print(f"Average latency: {stats['avg_latency_ms']}ms")
```

### Example: Optimizing for Edge
```python
from app.services.realtime.edge_computing import EdgeComputingManager

# Create edge manager
edge_manager = EdgeComputingManager()

# Get device info
info = edge_manager.get_device_info()
print(f"Device: {info['device_type']}")

# Optimize model
optimized_model = edge_manager.optimize_model_for_edge(
    model=original_model,
    model_format="tensorflow"
)
```

## Optimizations

### 1. Preprocessing
- Reduce resolution for large frames
- Fast normalization
- Optimized color conversion

### 2. Inference
- Use of GPU/TPU
- Batch processing (even for a single frame)
- FP16 precision for more speed

### 3. Threading
- Multi-threaded processing
- Buffering to prevent blocking
- Queue management

### 4. Edge Optimization
- TensorRT for NVIDIA Jetson
- Edge TPU for Google Coral
- TensorFlow Lite for Raspberry Pi
- Metal for Apple Silicon
- OpenVINO for Intel

## Performance Monitoring

### Key metrics
- **Average Latency**: Mean latency
- **P95/P99 Latency**: Latency at the 95th/99th percentile
- **FPS**: Frames processed per second
- **Violation Rate**: Percentage of frames with excessive latency

### Targets
- Average latency < 100ms
- P95 latency < 150ms
- P99 latency < 200ms
- Violation rate < 1%

## Settings

### In config.py
```python
REALTIME_ENABLED: bool = True
REALTIME_TARGET_FPS: int = 30
REALTIME_MAX_LATENCY_MS: float = 200.0
REALTIME_BUFFER_SIZE: int = 5
REALTIME_USE_GPU: bool = True
REALTIME_USE_TPU: bool = False
REALTIME_OPTIMIZATION_LEVEL: str = "high"
```

## Best practices

1. **Optimized model**: Use optimized models for fast inference
2. **GPU/TPU**: Use dedicated hardware
3. **Resolution**: Reduce the resolution as much as possible
4. **Batch Size**: Use batch size = 1 for low latency
5. **Precision**: Use FP16 instead of FP32
6. **Caching**: Cache the model in memory
7. **Monitoring**: Continuously monitor latency

## Use in the endoscopy room

### Suggested architecture
```
Endoscopy Camera → Edge Device → Real-Time Processing → Display
                                    ↓
                              Results (< 200ms)
```

### Hardware requirements
- **Edge Device**: NVIDIA Jetson Nano/Xavier or Google Coral
- **GPU**: For fast processing
- **Network**: Low latency for streaming

### Workflow
1. Receive a frame from the endoscopy camera
2. Fast preprocessing
3. Inference with the optimized model
4. Display results in under 200ms

## Status

The real-time processing system has been implemented successfully and is ready for use in the endoscopy room.

**Target latency**: < 200ms
**Target FPS**: 30 fps
**Edge support**: ✅
**GPU/TPU optimization**: ✅

