"""
Script to create initial training modules
Create the initial training modules
"""
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
from app.core.database import SessionLocal
from app.services.training.training_system import TrainingSystem, TrainingType

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_initial_modules():
    """Create the initial training modules"""
    db = SessionLocal()
    training_system = TrainingSystem(db)
    
    modules = [
        {
            "title": "System Introduction",
            "training_type": TrainingType.SYSTEM_OVERVIEW,
            "description": "Introduction to the esophageal cancer diagnosis and treatment system",
            "content": """
# System Introduction

This system is a comprehensive platform for the diagnosis and treatment of esophageal cancer, which includes:

- Patient management
- Medical image analysis
- Clinical decision support
- Treatment response prediction
- Real-Time surgical guidance
            """,
            "duration_minutes": 30,
            "difficulty_level": "beginner",
            "order": 1
        },
        {
            "title": "Patient Management",
            "training_type": TrainingType.PATIENT_MANAGEMENT,
            "description": "Training on using the patient management system",
            "content": """
# Patient Management

This module includes:
- Adding a new patient
- Viewing patient information
- Adding clinical data
- Managing consent forms
            """,
            "duration_minutes": 45,
            "difficulty_level": "beginner",
            "order": 2
        },
        {
            "title": "Medical Image Analysis",
            "training_type": TrainingType.IMAGING_ANALYSIS,
            "description": "Training on using the image analysis system",
            "content": """
# Medical Image Analysis

This module includes:
- Uploading images
- Automatic analysis
- Interpreting results
- Using Explainable AI
            """,
            "duration_minutes": 60,
            "difficulty_level": "intermediate",
            "order": 3
        },
        {
            "title": "Clinical Decision Support (CDS)",
            "training_type": TrainingType.CDS_USAGE,
            "description": "Training on using the CDS system",
            "content": """
# Clinical Decision Support

This module includes:
- Risk prediction
- Treatment recommendations
- Prognostic score
- Matching with clinical trials
            """,
            "duration_minutes": 45,
            "difficulty_level": "intermediate",
            "order": 4
        },
        {
            "title": "Real-Time Surgical Guidance",
            "training_type": TrainingType.ADVANCED_FEATURES,
            "description": "Training on using the surgical guidance system",
            "content": """
# Real-Time Surgical Guidance

This module includes:
- Tumor boundary detection
- Estimating the depth of invasion
- Calculating the safe margin
- Use during surgery
            """,
            "duration_minutes": 60,
            "difficulty_level": "advanced",
            "order": 5
        },
        {
            "title": "Security and Privacy",
            "training_type": TrainingType.SECURITY,
            "description": "Training on data security and privacy",
            "content": """
# Security and Privacy

This module includes:
- Access control
- Data encryption
- Consent management
- HIPAA/GDPR compliance
            """,
            "duration_minutes": 30,
            "difficulty_level": "beginner",
            "order": 6
        },
        {
            "title": "Using the API",
            "training_type": TrainingType.API_USAGE,
            "description": "Training on using the API for developers",
            "content": """
# Using the API

This module includes:
- Authentication
- Main Endpoints
- Usage examples
- Integration
            """,
            "duration_minutes": 90,
            "difficulty_level": "advanced",
            "order": 7
        }
    ]
    
    created_count = 0
    for module_data in modules:
        try:
            training_system.create_module(
                title=module_data["title"],
                training_type=module_data["training_type"],
                description=module_data["description"],
                content=module_data["content"],
                duration_minutes=module_data["duration_minutes"],
                difficulty_level=module_data["difficulty_level"],
                order=module_data["order"]
            )
            created_count += 1
            logger.info(f"✅ Created module: {module_data['title']}")
        except Exception as e:
            logger.warning(f"Could not create module {module_data['title']}: {str(e)}")
    
    logger.info(f"✅ Created {created_count} training modules")
    db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("Creating Initial Training Modules")
    print("=" * 60)
    create_initial_modules()
    print("=" * 60)

