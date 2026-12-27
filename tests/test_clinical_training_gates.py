import pandas as pd
from pathlib import Path
from scripts.train_endoscopy_image_classifier import validate_manifest
from scripts.train_treatment_response_model import validate_cohort

def test_treatment_cohort_requires_independent_external_source():
    frame = pd.DataFrame([
        {"patient_key":"p1","source_id":"site-a","split":"train","treatment_regimen":"A","response_label":0,"baseline_age":61},
        {"patient_key":"p2","source_id":"site-a","split":"validation","treatment_regimen":"A","response_label":1,"baseline_age":65},
        {"patient_key":"p3","source_id":"site-a","split":"external_test","treatment_regimen":"B","response_label":1,"baseline_age":59},
    ])
    assert any("independent" in e for e in validate_cohort(frame))

def test_treatment_cohort_rejects_direct_identifiers():
    frame = pd.DataFrame([
        {"patient_key":"p1","patient_id":"123","source_id":"site-a","split":"train","treatment_regimen":"A","response_label":0,"baseline_age":61},
        {"patient_key":"p2","patient_id":"456","source_id":"site-a","split":"validation","treatment_regimen":"A","response_label":1,"baseline_age":65},
        {"patient_key":"p3","patient_id":"789","source_id":"site-b","split":"external_test","treatment_regimen":"B","response_label":1,"baseline_age":59},
    ])
    assert any("identifier" in e for e in validate_cohort(frame))

def test_image_manifest_requires_actual_files_and_permission_gate(tmp_path):
    image = tmp_path / "img.jpg"
    image.write_bytes(b"not-a-real-image")
    frame = pd.DataFrame([{
        "source_id":"site-a","subject_key":"p1","relative_path":"img.jpg","diagnosis_label":"normal",
        "label_source":"expert","anatomy":"esophagus","modality":"endoscopy","split":"train",
        "permission_verified":True,"qc_status":"pass","sha256":"a"*64
    },{
        "source_id":"site-b","subject_key":"p2","relative_path":"img.jpg","diagnosis_label":"lesion",
        "label_source":"expert","anatomy":"esophagus","modality":"endoscopy","split":"external_test",
        "permission_verified":False,"qc_status":"pass","sha256":"b"*64
    }])
    errors = validate_manifest(frame, tmp_path, verify_hashes=False)
    assert any("permission_verified" in e for e in errors)
