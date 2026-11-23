"""
Real-Time Processing Module
Real-time processing module for use in the endoscopy room
"""
from app.services.realtime.video_processor import (
    VideoFrameProcessor,
    VideoStreamProcessor,
    ProcessingResult
)
from app.services.realtime.edge_computing import (
    EdgeComputingManager,
    EdgeDeviceType
)

__all__ = [
    "VideoFrameProcessor",
    "VideoStreamProcessor",
    "ProcessingResult",
    "EdgeComputingManager",
    "EdgeDeviceType",
]

