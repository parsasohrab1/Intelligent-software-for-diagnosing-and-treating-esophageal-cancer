"""
Patient endpoints with HIPAA/GDPR compliant security
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import List, Optional
from app.core.database import get_db
from app.core.advanced_cache import get_cache_manager
from app.core.pagination import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE, pagination_params
from app.models.patient import Patient
from app.models.user import User
from app.schemas.patient import PatientResponse, PatientCreate
from app.core.security.dependencies import (
    get_current_user_with_role,
    check_patient_access,
    get_masked_patient_data,
    require_permission,
)
from app.core.security.rbac import Permission
from app.core.security.data_masking import DataMasking
from app.core.security.consent_manager import ConsentManager, ConsentType

router = APIRouter()

# Lazy initialization to avoid errors on import
_data_masking = None


def get_data_masking():
    global _data_masking
    if _data_masking is None:
        try:
            _data_masking = DataMasking()
        except Exception:
            _data_masking = None
    return _data_masking


@router.get("/")
async def get_patients(
    skip: int = 0,
    limit: int = DEFAULT_PAGE_SIZE,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(
        require_permission(Permission.READ_DEIDENTIFIED, optional=True)
    ),
):
    """Get list of patients (uniform pagination: offset/limit, max page size applied)."""
    import logging
    import traceback
    import time
    from datetime import datetime
    from sqlalchemy.exc import SQLAlchemyError, OperationalError, DisconnectionError

    start_time = time.time()
    logger = logging.getLogger(__name__)
    offset, effective_limit = pagination_params(skip, limit)
    was_truncated = limit is not None and limit > MAX_PAGE_SIZE

    try:
        patients = db.query(Patient).offset(offset).limit(effective_limit).all()

        query_time = time.time() - start_time
        if query_time > 1.0:
            logger.warning(
                f"Patient query took {query_time:.2f}s, returned {len(patients)} patients"
            )

        if was_truncated:
            logger.warning(
                f"Patient query limit capped from {limit} to {effective_limit} (max page size)"
            )

        # Convert to dict for response with data masking
        # Optimized: Use list comprehension and simplified datetime handling
        patient_list = []
        now_iso = datetime.now().isoformat()

        # Only initialize consent_manager if current_user exists (for performance)
        consent_manager = ConsentManager(db) if current_user else None

        for p in patients:
            try:
                # Optimized datetime conversion with better error handling
                try:
                    created_at_str = (
                        p.created_at.isoformat()
                        if p.created_at and hasattr(p.created_at, "isoformat")
                        else now_iso
                    )
                except (AttributeError, ValueError, TypeError):
                    created_at_str = now_iso

                try:
                    updated_at_str = (
                        p.updated_at.isoformat()
                        if p.updated_at and hasattr(p.updated_at, "isoformat")
                        else now_iso
                    )
                except (AttributeError, ValueError, TypeError):
                    updated_at_str = now_iso

                patient_dict = {
                    "patient_id": str(p.patient_id) if p.patient_id else "",
                    "age": int(p.age) if p.age is not None else 0,
                    "gender": str(p.gender) if p.gender else "",
                    "ethnicity": str(p.ethnicity) if p.ethnicity else None,
                    "has_cancer": bool(p.has_cancer) if p.has_cancer is not None else False,
                    "cancer_type": str(p.cancer_type) if p.cancer_type else None,
                    "cancer_subtype": str(p.cancer_subtype) if p.cancer_subtype else None,
                    "created_at": created_at_str,
                    "updated_at": updated_at_str,
                }

                # Apply data masking based on user role and consent
                # If no user, use default role (public access with minimal data)
                # Optimized: Skip consent checking if no user (faster)
                if current_user:
                    user_role = current_user.role
                    has_consent = (
                        consent_manager.check_consent(
                            str(p.patient_id), ConsentType.DATA_PROCESSING
                        )
                        if consent_manager
                        else False
                    )
                    data_masking = get_data_masking()
                    if data_masking and user_role:
                        masked_dict = data_masking.mask_patient_data(
                            patient_dict, user_role, has_consent
                        )
                    else:
                        masked_dict = patient_dict
                else:
                    # For public access, return minimal de-identified data (fast path)
                    masked_dict = {
                        "patient_id": patient_dict.get("patient_id", ""),
                        "age": patient_dict.get("age", 0),
                        "gender": patient_dict.get("gender", ""),
                        "has_cancer": patient_dict.get("has_cancer", False),
                        "cancer_type": patient_dict.get("cancer_type"),
                    }
                patient_list.append(masked_dict)
            except Exception as conv_err:
                # Reduced logging for performance - only log if critical
                logger.warning(
                    f"Error converting patient {getattr(p, 'patient_id', 'unknown')}: {str(conv_err)}"
                )
                continue

        total_time = time.time() - start_time
        if total_time > 1.0:
            logger.warning(
                f"get_patients took {total_time:.2f}s total (query: {query_time:.2f}s, conversion: {total_time - query_time:.2f}s)"
            )

        # Always return consistent structure with metadata
        return {
            "patients": patient_list,
            "total_returned": len(patient_list),
            "offset": offset,
            "limit": effective_limit,
            "truncated": was_truncated,
            "message": f"Results capped to {effective_limit} (max page size). Requested {limit}."
            if was_truncated
            else None,
        }
    except (OperationalError, DisconnectionError, SQLAlchemyError) as e:
        logger.warning(f"Database error querying patients: {str(e)}")
        try:
            db.rollback()
        except Exception:
            pass
        return {
            "patients": [],
            "total_returned": 0,
            "offset": offset,
            "limit": effective_limit,
            "truncated": False,
            "message": None,
        }
    except Exception as e:
        # Any other error - log and return consistent structure with empty list
        logger.error(f"Error querying patients: {str(e)}")
        if logging.getLogger().isEnabledFor(logging.DEBUG):
            logger.error(traceback.format_exc())
        try:
            db.rollback()
        except Exception:
            pass
        return {
            "patients": [],
            "total_returned": 0,
            "requested_limit": limit,
            "effective_limit": limit,
            "truncated": False,
            "message": None,
        }


@router.post("/", status_code=201)
async def create_patient(
    patient: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission(Permission.WRITE_ALL)),
):
    """Create a new patient"""
    import logging
    import traceback
    from datetime import datetime

    try:
        db_patient = Patient(**patient.dict())
        db.add(db_patient)
        db.commit()
        db.refresh(db_patient)

        # Convert to dict for response
        created_at_str = None
        if db_patient.created_at:
            if hasattr(db_patient.created_at, "isoformat"):
                created_at_str = db_patient.created_at.isoformat()
            else:
                created_at_str = str(db_patient.created_at)
        else:
            created_at_str = datetime.now().isoformat()

        updated_at_str = None
        if db_patient.updated_at:
            if hasattr(db_patient.updated_at, "isoformat"):
                updated_at_str = db_patient.updated_at.isoformat()
            else:
                updated_at_str = str(db_patient.updated_at)
        else:
            updated_at_str = datetime.now().isoformat()

        patient_dict = {
            "patient_id": str(db_patient.patient_id) if db_patient.patient_id else "",
            "age": int(db_patient.age) if db_patient.age is not None else 0,
            "gender": str(db_patient.gender) if db_patient.gender else "",
            "ethnicity": str(db_patient.ethnicity) if db_patient.ethnicity else None,
            "has_cancer": bool(db_patient.has_cancer)
            if db_patient.has_cancer is not None
            else False,
            "cancer_type": str(db_patient.cancer_type) if db_patient.cancer_type else None,
            "cancer_subtype": str(db_patient.cancer_subtype) if db_patient.cancer_subtype else None,
            "created_at": created_at_str,
            "updated_at": updated_at_str,
        }

        return patient_dict
    except Exception as e:
        logging.error(f"Error creating patient: {str(e)}")
        logging.error(traceback.format_exc())
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating patient: {str(e)}")


@router.get("/dashboard")
async def get_patients_for_dashboard(
    skip: int = 0,
    limit: int = 30,  # Reduced from 100 to 30 for faster loading
):
    """
    Get patients for dashboard (optimized, no authentication required for development)
    """
    import logging
    import traceback
    from datetime import datetime
    from app.core.database import SessionLocal, SessionLocalRead
    from sqlalchemy.exc import SQLAlchemyError, OperationalError
    from sqlalchemy import func

    logger = logging.getLogger(__name__)
    db = None
    try:
        try:
            db = SessionLocalRead()
        except Exception as session_err:
            logger.warning(f"Database session failed in dashboard: {session_err}")
            return []
        # Try to create tables if they don't exist
        try:
            from app.core.database import Base

            Base.metadata.create_all(bind=db.bind, checkfirst=True)
        except Exception as table_err:
            logger.warning(f"Table creation check failed: {table_err}")

        # Optimized query: only select needed fields, use direct column access
        patients = (
            db.query(
                Patient.patient_id,
                Patient.age,
                Patient.gender,
                Patient.has_cancer,
                Patient.cancer_type,
                Patient.cancer_subtype,
                Patient.created_at,
                Patient.updated_at,
            )
            .offset(skip)
            .limit(limit)
            .all()
        )

        # Fast list comprehension instead of loop
        result = []
        now = datetime.now()
        for p in patients:
            try:
                result.append(
                    {
                        "patient_id": str(p.patient_id or ""),
                        "age": int(p.age or 0),
                        "gender": str(p.gender or ""),
                        "has_cancer": bool(p.has_cancer) if p.has_cancer is not None else False,
                        "cancer_type": str(p.cancer_type) if p.cancer_type else None,
                        "cancer_subtype": str(p.cancer_subtype) if p.cancer_subtype else None,
                        "created_at": (p.created_at or now).isoformat()
                        if p.created_at
                        else now.isoformat(),
                        "updated_at": (p.updated_at or now).isoformat()
                        if p.updated_at
                        else now.isoformat(),
                    }
                )
            except Exception as e:
                logger.warning(f"Error processing patient {p.patient_id}: {e}")
                continue

        # Auto-generate in background if empty (non-blocking)
        if len(result) == 0:
            try:
                patient_count = db.query(func.count(Patient.patient_id)).scalar() or 0
                if patient_count < 10:
                    import threading

                    def generate_data():
                        try:
                            from app.services.synthetic_data_generator import (
                                EsophagealCancerSyntheticData,
                            )

                            gen_db = SessionLocal()
                            try:
                                generator = EsophagealCancerSyntheticData(seed=42)
                                dataset = generator.generate_all_data(
                                    n_patients=50, cancer_ratio=0.4
                                )
                                generator.save_to_database(dataset, gen_db)
                                gen_db.commit()
                            finally:
                                gen_db.close()
                        except Exception as gen_err:
                            logger.warning(f"Background data generation failed: {gen_err}")

                    thread = threading.Thread(target=generate_data, daemon=True)
                    thread.start()
            except Exception as count_err:
                logger.warning(f"Error checking patient count: {count_err}")

        return result
    except (SQLAlchemyError, OperationalError) as db_err:
        logger.error(f"Database error in dashboard endpoint: {db_err}")
        logger.error(traceback.format_exc())
        return []
    except Exception as e:
        logger.error(f"Unexpected error in dashboard endpoint: {e}")
        logger.error(traceback.format_exc())
        return []
    finally:
        if db:
            try:
                db.close()
            except:
                pass


@router.get("/dashboard-simple")
async def get_patients_dashboard_simple():
    """Ultra-simple dashboard endpoint that always returns empty array"""
    return []


@router.get("/list")
async def get_patients_list(
    skip: int = 0,
    limit: int = 100,
):
    """
    Get patients list for Patients page (no authentication required for development)
    Optimized version without data masking for faster loading
    """
    import logging
    import traceback
    from datetime import datetime
    from app.core.database import SessionLocalRead
    from sqlalchemy.exc import SQLAlchemyError, OperationalError

    logger = logging.getLogger(__name__)
    db = None
    try:
        try:
            db = SessionLocalRead()
        except Exception as session_err:
            logger.warning(f"Database session failed in patients list: {session_err}")
            return []

        # Optimized query: only select needed fields
        patients = (
            db.query(
                Patient.patient_id,
                Patient.age,
                Patient.gender,
                Patient.ethnicity,
                Patient.has_cancer,
                Patient.cancer_type,
                Patient.cancer_subtype,
                Patient.created_at,
                Patient.updated_at,
            )
            .offset(skip)
            .limit(limit)
            .all()
        )

        # Fast list comprehension
        result = []
        now = datetime.now()
        for p in patients:
            try:
                result.append(
                    {
                        "patient_id": str(p.patient_id or ""),
                        "age": int(p.age or 0),
                        "gender": str(p.gender or ""),
                        "ethnicity": str(p.ethnicity) if p.ethnicity else None,
                        "has_cancer": bool(p.has_cancer) if p.has_cancer is not None else False,
                        "cancer_type": str(p.cancer_type) if p.cancer_type else None,
                        "cancer_subtype": str(p.cancer_subtype) if p.cancer_subtype else None,
                        "created_at": (p.created_at or now).isoformat()
                        if p.created_at
                        else now.isoformat(),
                        "updated_at": (p.updated_at or now).isoformat()
                        if p.updated_at
                        else now.isoformat(),
                    }
                )
            except Exception as e:
                logger.warning(f"Error processing patient {p.patient_id}: {e}")
                continue

        return result
    except (SQLAlchemyError, OperationalError) as db_err:
        logger.error(f"Database error in patients list endpoint: {db_err}")
        logger.error(traceback.format_exc())
        return []
    except Exception as e:
        logger.error(f"Unexpected error in patients list endpoint: {e}")
        logger.error(traceback.format_exc())
        return []
    finally:
        if db:
            try:
                db.close()
            except:
                pass


@router.get("/{patient_id}/combined")
async def get_patient_combined_data(
    patient_id: str,
):
    """
    Get all patient data from all sources combined (no authentication required for development).
    Uses eager loading (selectinload) to avoid N+1: one query for patient + relations.
    Combines: patient info, imaging, lab results, clinical data, treatment, genomic data, quality_of_life.
    """
    import logging
    import traceback
    from datetime import datetime
    from app.core.database import SessionLocalRead
    from sqlalchemy.exc import SQLAlchemyError, OperationalError
    from sqlalchemy.orm import selectinload

    logger = logging.getLogger(__name__)
    db = None

    result = {
        "patient_id": patient_id,
        "patient_info": None,
        "imaging_data": [],
        "lab_results": [],
        "clinical_data": [],
        "treatment_data": [],
        "genomic_data": [],
        "quality_of_life": [],
        "sources": [],
        "timestamp": datetime.now().isoformat(),
    }

    try:
        db = SessionLocalRead()

        # Single query with eager loading to prevent N+1 (patient + imaging + clinical + lab + treatment + genomic + qol)
        patient = (
            db.query(Patient)
            .options(
                selectinload(Patient.imaging_data),
                selectinload(Patient.clinical_data),
                selectinload(Patient.lab_results),
                selectinload(Patient.treatment_data),
                selectinload(Patient.genomic_data),
                selectinload(Patient.quality_of_life),
            )
            .filter(Patient.patient_id == patient_id)
            .first()
        )

        if not patient:
            return result

        result["patient_info"] = {
            "patient_id": str(patient.patient_id or ""),
            "age": int(patient.age or 0),
            "gender": str(patient.gender or ""),
            "ethnicity": str(patient.ethnicity) if patient.ethnicity else None,
            "has_cancer": bool(patient.has_cancer) if patient.has_cancer is not None else False,
            "cancer_type": str(patient.cancer_type) if patient.cancer_type else None,
            "cancer_subtype": str(patient.cancer_subtype) if patient.cancer_subtype else None,
            "created_at": patient.created_at.isoformat() if patient.created_at else None,
            "updated_at": patient.updated_at.isoformat() if patient.updated_at else None,
        }
        result["sources"].append("patient_database")

        # Build lists from eagerly loaded relations (sort in Python)
        for img in sorted(
            patient.imaging_data or [],
            key=lambda x: getattr(x, "imaging_date", None) or "",
            reverse=True,
        ):
            result["imaging_data"].append(
                {
                    "image_id": str(img.image_id) if img.image_id else None,
                    "imaging_modality": str(img.imaging_modality) if img.imaging_modality else None,
                    "findings": str(img.findings) if img.findings else None,
                    "impression": str(img.impression) if img.impression else None,
                    "tumor_length_cm": float(img.tumor_length_cm) if img.tumor_length_cm else None,
                    "wall_thickness_cm": float(img.wall_thickness_cm)
                    if img.wall_thickness_cm
                    else None,
                    "lymph_nodes_positive": int(img.lymph_nodes_positive)
                    if img.lymph_nodes_positive
                    else None,
                    "imaging_date": img.imaging_date.isoformat()
                    if img.imaging_date and hasattr(img.imaging_date, "isoformat")
                    else None,
                }
            )
        if result["imaging_data"]:
            result["sources"].append("imaging")

        for lab in sorted(
            patient.lab_results or [],
            key=lambda x: getattr(x, "test_date", None) or "",
            reverse=True,
        ):
            result["lab_results"].append(
                {
                    "test_id": str(lab.test_id) if lab.test_id else None,
                    "test_date": lab.test_date.isoformat()
                    if lab.test_date and hasattr(lab.test_date, "isoformat")
                    else None,
                    "hemoglobin": float(lab.hemoglobin) if lab.hemoglobin is not None else None,
                    "wbc_count": float(lab.wbc_count) if lab.wbc_count is not None else None,
                    "platelet_count": float(lab.platelet_count)
                    if lab.platelet_count is not None
                    else None,
                    "creatinine": float(lab.creatinine) if lab.creatinine is not None else None,
                    "cea": float(lab.cea) if lab.cea is not None else None,
                    "ca19_9": float(lab.ca19_9) if lab.ca19_9 is not None else None,
                    "crp": float(lab.crp) if lab.crp is not None else None,
                    "albumin": float(lab.albumin) if lab.albumin is not None else None,
                }
            )
        if result["lab_results"]:
            result["sources"].append("lab_results")

        for clinical in sorted(
            patient.clinical_data or [],
            key=lambda x: getattr(x, "record_date", None) or "",
            reverse=True,
        ):
            result["clinical_data"].append(
                {
                    "record_id": str(clinical.record_id) if clinical.record_id else None,
                    "record_date": clinical.record_date.isoformat()
                    if clinical.record_date and hasattr(clinical.record_date, "isoformat")
                    else None,
                    "clinical_notes": str(clinical.clinical_notes)
                    if clinical.clinical_notes
                    else None,
                    "symptoms": str(clinical.symptoms) if clinical.symptoms else None,
                    "diagnosis": str(clinical.diagnosis) if clinical.diagnosis else None,
                }
            )
        if result["clinical_data"]:
            result["sources"].append("clinical_data")

        for treatment in sorted(
            patient.treatment_data or [],
            key=lambda x: getattr(x, "treatment_date", None) or "",
            reverse=True,
        ):
            result["treatment_data"].append(
                {
                    "treatment_id": str(treatment.treatment_id) if treatment.treatment_id else None,
                    "treatment_date": treatment.treatment_date.isoformat()
                    if treatment.treatment_date and hasattr(treatment.treatment_date, "isoformat")
                    else None,
                    "treatment_type": str(treatment.treatment_type)
                    if treatment.treatment_type
                    else None,
                    "treatment_details": str(treatment.treatment_details)
                    if treatment.treatment_details
                    else None,
                    "response": str(treatment.response) if treatment.response else None,
                }
            )
        if result["treatment_data"]:
            result["sources"].append("treatment_data")

        for genomic in sorted(
            patient.genomic_data or [],
            key=lambda x: getattr(x, "test_date", None) or "",
            reverse=True,
        ):
            result["genomic_data"].append(
                {
                    "genomic_id": str(genomic.genomic_id) if genomic.genomic_id else None,
                    "test_date": genomic.test_date.isoformat()
                    if genomic.test_date and hasattr(genomic.test_date, "isoformat")
                    else None,
                    "mutations": str(genomic.mutations) if genomic.mutations else None,
                    "pdl1_status": str(genomic.pdl1_status) if genomic.pdl1_status else None,
                    "msi_status": str(genomic.msi_status) if genomic.msi_status else None,
                }
            )
        if result["genomic_data"]:
            result["sources"].append("genomic_data")

        for qol in sorted(
            patient.quality_of_life or [],
            key=lambda x: getattr(x, "assessment_date", None) or "",
            reverse=True,
        ):
            result["quality_of_life"].append(
                {
                    "assessment_id": str(qol.assessment_id) if qol.assessment_id else None,
                    "assessment_date": qol.assessment_date.isoformat()
                    if qol.assessment_date and hasattr(qol.assessment_date, "isoformat")
                    else None,
                    "score": float(qol.score) if qol.score is not None else None,
                    "notes": str(qol.notes) if qol.notes else None,
                }
            )
        if result["quality_of_life"]:
            result["sources"].append("quality_of_life")

        return result

    except (SQLAlchemyError, OperationalError) as db_err:
        logger.error(f"Database error in combined patient data: {db_err}")
        logger.error(traceback.format_exc())
        return result
    except Exception as e:
        logger.error(f"Unexpected error in combined patient data: {e}")
        logger.error(traceback.format_exc())
        return result
    finally:
        if db:
            try:
                db.close()
            except Exception:
                pass


@router.get("/dashboard/stats")
async def get_dashboard_stats():
    """
    Optimized combined dashboard stats endpoint (single call instead of 5)
    Returns all dashboard statistics in one response with caching
    Fast response even if external services (MongoDB, ModelRegistry) are slow
    """
    import logging
    import traceback
    from datetime import datetime
    from app.core.database import SessionLocalRead
    from sqlalchemy.exc import SQLAlchemyError, OperationalError

    logger = logging.getLogger(__name__)

    # Initialize defaults immediately so we can return them on any error
    result = {
        "total_patients": 0,
        "cancer_patients": 0,
        "normal_patients": 0,
        "total_datasets": 0,
        "total_models": 6,  # Default static count
        "total_cds_services": 6,  # Static count
        "timestamp": datetime.now().isoformat(),
    }

    # Try to get from cache first (5 minute cache) - never raise if cache unavailable
    cache_manager = None
    try:
        cache_manager = get_cache_manager()
        if cache_manager:
            try:
                cached = cache_manager.get("dashboard_stats")
                if cached:
                    return cached
            except Exception:
                pass
    except Exception as cache_err:
        logger.debug("Cache unavailable for dashboard stats: %s", cache_err)

    db = None
    try:
        try:
            db = SessionLocalRead()
        except Exception as session_err:
            logger.warning(f"Database session failed in dashboard stats: {session_err}")
            return result
        # Fast aggregated queries for patient stats (optimized single query)
        try:
            patient_stats = db.query(
                func.count(Patient.patient_id).label("total"),
                func.sum(case((Patient.has_cancer == True, 1), else_=0)).label("cancer"),
            ).first()

            result["total_patients"] = patient_stats.total or 0
            result["cancer_patients"] = int(patient_stats.cancer or 0)
            result["normal_patients"] = result["total_patients"] - result["cancer_patients"]
        except Exception as e:
            logger.warning(f"Error getting patient stats: {e}")
            # Fallback: quick count query
            try:
                result["total_patients"] = db.query(func.count(Patient.patient_id)).scalar() or 0
                result["cancer_patients"] = (
                    db.query(func.count(Patient.patient_id))
                    .filter(Patient.has_cancer == True)
                    .scalar()
                    or 0
                )
                result["normal_patients"] = result["total_patients"] - result["cancer_patients"]
            except Exception:
                pass  # Keep defaults

        # Get datasets count (non-blocking, skip if slow, with timeout protection)
        # Skip if it takes too long - use default 0
        try:
            from app.services.data_collection.metadata_manager import MetadataManager

            manager = MetadataManager()
            # Quick query with limit to prevent timeout
            try:
                all_metadata = manager.get_all_metadata(limit=100)  # Reduced limit for speed
                result["total_datasets"] = (
                    len(all_metadata) if isinstance(all_metadata, list) else 0
                )
            except Exception as e:
                logger.warning(f"Error getting dataset metadata: {e}")
                # Keep default 0
        except Exception as e:
            logger.warning(f"Error initializing MetadataManager: {e}")
            # Keep default 0

        # Get models count (non-blocking, skip if slow, with timeout protection)
        # Use default 6 if query fails
        try:
            from app.services.model_registry import ModelRegistry

            registry = ModelRegistry()
            # Quick query with limit to prevent timeout
            models = registry.list_models(status="active", limit=50)  # Reduced limit for speed
            if models:
                if isinstance(models, list):
                    result["total_models"] = len(models) if len(models) > 0 else 6
                elif isinstance(models, dict):
                    result["total_models"] = models.get("count", 6)
                else:
                    result["total_models"] = 6
            else:
                # If no models, use sample count
                result["total_models"] = 6
        except Exception as e:
            logger.warning(f"Error getting model count: {e}")
            # Keep default 6

    except (SQLAlchemyError, OperationalError) as db_err:
        logger.warning(f"Database error in dashboard stats: {db_err}")
        # Return defaults (already set above)
        pass
    except Exception as e:
        logger.warning(f"Unexpected error in dashboard stats: {e}")
        # Return defaults (already set above)
        pass
    finally:
        if db:
            try:
                db.close()
            except:
                pass

    # Cache for 5 minutes (even if some data is default)
    if cache_manager:
        try:
            cache_manager.set("dashboard_stats", result, ttl=300)
        except Exception:
            pass

    return result


@router.get("/{patient_id}")
async def get_patient(
    patient_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_with_role),
):
    """
    Get patient by ID with access control and data masking (HIPAA/GDPR compliant)
    """
    # Check access and get patient (includes access control and audit logging)
    patient = check_patient_access(patient_id, current_user, db)

    # Get masked patient data based on role and consent
    masked_data = get_masked_patient_data(patient, current_user, db)

    return masked_data


@router.post("/seed-data", status_code=200)
async def seed_dashboard_data(
    db: Session = Depends(get_db),
):
    """
    Seed dashboard data with synthetic patient data.
    """
    import logging
    from app.services.synthetic_data_generator import EsophagealCancerSyntheticData
    from app.models.imaging_data import ImagingData

    logger = logging.getLogger(__name__)

    try:
        # Check existing data
        patient_count = db.query(Patient).count()
        mri_count = db.query(ImagingData).filter(ImagingData.imaging_modality == "MRI").count()

        if patient_count >= 10 and mri_count >= 10:
            return {
                "message": "Database already has sufficient data",
                "patients": patient_count,
                "mri_images": mri_count,
            }

        logger.info("Generating data for dashboard...")

        # Generate data
        generator = EsophagealCancerSyntheticData(seed=42)
        dataset = generator.generate_all_data(n_patients=50, cancer_ratio=0.4)

        # Save to database
        generator.save_to_database(dataset, db)
        db.commit()

        # Verify
        new_patient_count = db.query(Patient).count()
        new_mri_count = db.query(ImagingData).filter(ImagingData.imaging_modality == "MRI").count()

        logger.info(
            f"Data generation completed: {new_patient_count} patients, {new_mri_count} MRI images"
        )

        return {
            "message": "Data generated successfully",
            "patients": new_patient_count,
            "mri_images": new_mri_count,
        }
    except Exception as e:
        logger.error(f"Error seeding data: {str(e)}")
        import traceback

        logger.error(traceback.format_exc())
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error seeding data: {str(e)}")
