# INEsCape — imaging data intake and validation gate

## Purpose and current boundary

This workflow converts the imaging-source registry into a controlled, auditable intake process. It does not download data, authorize use, establish image labels, or claim diagnostic performance. The repository currently registers three candidate collections; registration is not evidence that images have been acquired.

## Required sequence

1. Confirm the exact collection, subject, study and series against the provider portal.
2. Review license and terms at asset/category level. For controlled assets, retain approval evidence in the controlled institutional record, not Git.
3. De-identify and pseudonymize using an approved workflow. The manifest uses opaque subject, study and series keys only.
4. Store image pixels in approved storage outside this Git repository. The manifest path is relative to that external image root.
5. Verify file hashes, modality, anatomy, histology and label provenance. Metadata rows and unlabelled images are not labeled training examples.
6. Assign splits at patient level. For cohort-held-out external testing, hold the entire source out from development.
7. Only records with verified permission may pass intake. Permission for viewing/research does not automatically imply model-training or commercial permission.
8. Keep counts separate: discovered, authorized, downloaded, readable, labeled, QC-passing and model-eligible subjects.

## Manifest format

Use JSON with schema_version "1.0" and a records array. Each record requires source_id, pseudonymous subject_key/study_key/series_key, modality, anatomy, histology, diagnosis_label, label_source, relative_path, SHA-256, access_status, license_id, permission_verified, intended_use, split and qc_status.

The sample is deliberately empty; no patient or image records are fabricated.

~~~json
{
  "schema_version": "1.0",
  "records": []
}
~~~

## Validation

~~~powershell
.\.venv\Scripts\python.exe -m pytest --noconftest --no-cov tests\test_imaging_manifest.py -q
.\.venv\Scripts\python.exe scripts\validate_imaging_manifest.py --manifest C:\secure-data\inescape\imaging_manifest.json --image-root C:\secure-data\inescape\images --verify-hashes
~~~

The validator blocks unknown sources, unverified permissions, direct-identifier field names, malformed hashes, duplicate series, patient leakage, mixing an external-test source with development splits, path traversal and missing files. PASS means only that mechanical intake checks passed; it is not clinical validation or regulatory approval.

## Model-development gate

Do not train a diagnostic model until rights permit the exact intended use, image files are readable, modality-specific QC passes, labels are traceable and clinically reviewed, ESCC/EAC/GEJ cases are separated, patient leakage is excluded, an independent cohort remains untouched, subgroup coverage is adequate, and a protocol with confidence intervals, calibration and failure analysis is locked before evaluation.

## Safety and regulatory alignment

This process reflects lifecycle-oriented GMLP principles: representative data, independent train/test sets, sound software/security practice, clinically relevant testing, transparency and post-deployment monitoring. It does not assert compliance with IEC 62304, ISO 14971, ISO 13485 or any market authorization.
