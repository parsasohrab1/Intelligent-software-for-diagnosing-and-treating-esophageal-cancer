import json
from pathlib import Path
from scripts.validate_imaging_manifest import validate_manifest

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = json.loads((ROOT / "data/real_world/imaging_sources_registry.json").read_text(encoding="utf-8"))

def record(**overrides):
    item = {
        "source_id": "TCIA-TCGA-ESCA", "subject_key": "subj-pseudo-001",
        "study_key": "study-pseudo-001", "series_key": "series-pseudo-001",
        "modality": "CT", "anatomy": "esophagus", "histology": "ESCC",
        "diagnosis_label": "confirmed", "label_source": "pathology_report",
        "relative_path": "case001/series001", "sha256": "a" * 64,
        "access_status": "public_verified", "license_id": "CC-BY-3.0",
        "permission_verified": True, "intended_use": ["ingestion_qc", "research_validation"],
        "split": "external_test", "qc_status": "pending",
    }
    item.update(overrides)
    return item

def manifest(*records):
    return {"schema_version": "1.0", "records": list(records)}

def test_empty_manifest_is_valid_without_fabricated_assets():
    assert validate_manifest(manifest(), REGISTRY) == []

def test_valid_manifest_record_passes():
    assert validate_manifest(manifest(record()), REGISTRY) == []

def test_unverified_permissions_are_blocked():
    assert any("permission_verified" in e for e in validate_manifest(manifest(record(permission_verified=False)), REGISTRY))

def test_same_patient_cannot_cross_splits():
    errors = validate_manifest(manifest(record(split="train"), record(series_key="series-2", split="test")), REGISTRY)
    assert any("patient-level leakage" in e for e in errors)

def test_external_test_source_cannot_mix_with_development():
    errors = validate_manifest(manifest(record(), record(subject_key="subj-2", series_key="series-2", split="train")), REGISTRY)
    assert any("mixes external_test" in e for e in errors)

def test_direct_identifier_fields_are_rejected():
    payload = manifest(record())
    payload["records"][0]["patient_name"] = "Example"
    assert any("direct-identifier" in e for e in validate_manifest(payload, REGISTRY))

def test_invalid_checksum_is_rejected():
    assert any("sha256" in e for e in validate_manifest(manifest(record(sha256="bad")), REGISTRY))

def test_unknown_source_is_rejected():
    assert any("source_id" in e for e in validate_manifest(manifest(record(source_id="UNKNOWN")), REGISTRY))

def test_path_traversal_is_rejected_even_without_filesystem_check():
    errors = validate_manifest(manifest(record(relative_path="../outside/series")), REGISTRY)
    assert any("cannot traverse" in e for e in errors)
