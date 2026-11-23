"""
Multi-Modal Fusion Module
Multimodal fusion module with an Attention Mechanism
"""
from app.services.multimodal_fusion.attention_fusion import (
    MultiModalAttentionFusion,
    CrossModalAttentionLayer,
    ModalitySpecificEncoder,
    MultiModalInput
)
from app.services.multimodal_fusion.fusion_service import (
    MultiModalFusionService
)

__all__ = [
    "MultiModalAttentionFusion",
    "CrossModalAttentionLayer",
    "ModalitySpecificEncoder",
    "MultiModalInput",
    "MultiModalFusionService",
]

