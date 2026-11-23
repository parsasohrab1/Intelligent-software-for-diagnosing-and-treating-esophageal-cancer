# SRS – Software Requirements Specification (INEsCape)

Reconstructed from the repository code, tests and validation reports; each requirement names its evidence.

| ID | Requirement | Evidence |
|----|-------------|----------|
| FR-01 | Generate synthetic esophageal-cancer cohorts for development and testing | `app/services/data_*`, `scripts/README_DATA_MANAGEMENT.md` |
| FR-02 | Ingest public real-world data (TCGA, GEO, cBioPortal) with de-identification and quality control; keep a catalogue stating how each source was verified | `app/services/data_collectors`, `data_deidentifier.py`, `data_quality.py`, `real_data/catalog.py` |
| FR-03 | Train, version and register machine-learning models; explain predictions with SHAP | `app/services/explainable_ai.py`, model registry |
| FR-04 | Risk prediction | `app/services/cds/risk_predictor.py` |
| FR-05 | Prognostic score by a ridge-penalised Cox model; one- and three-year survival, risk group, validation label; no five-year output | `cds/cox_prognostic_model.py`, `prognostic_cox_v2.json`, endpoint `prognostic-score-v2` |
| FR-06 | Legacy prognostic scorer returns a warning that it failed validation | `cds/prognostic_scorer.py` |
| FR-07 | Guideline-based treatment suggestions; clinical-trial matching; data-completeness report | `cds/treatment_recommender.py`, `clinical_trial_matcher.py`, `data_completeness.py` |
| FR-08 | Release gate: a model is exported only if the pre-registered validation passes | `scripts/export_validated_model.py` |
| FR-09 | Expose the functions through a versioned REST API (`/api/v1`) and a React web interface | `app/api/v1`, `frontend/` |
| FR-10 | Monitor data drift and alerts | `cds/monitoring_alerts.py` |
| NFR-SEC-01 | JWT authentication, role-based access control, audit logging, encryption at rest | `docs/DATA_SECURITY.md`, `docs/ENCRYPTION_AT_REST.md` |
| NFR-REP-01 | Reproducibility: raw-data hashes, fixed seeds, protocol committed before the run, bit-for-bit rerun | `docs/validation/*` |
| NFR-DEP-01 | Docker and Kubernetes deployment, monitoring | `Dockerfile`, `docker-compose*.yml`, `k8s/`, `monitoring/` |

Out of scope: autonomous treatment decisions; claims of clinical effectiveness.
Acceptance: the pre-registered criteria A1–A8 of `docs/validation/VALIDATION_PROTOCOL_v2.md` for the prognostic module (met: see `docs/validation/REAL_DATA_VALIDATION_REPORT_v2.md`); the other modules have no real-data acceptance yet (see `docs/TRL_ASSESSMENT.md`).
