# INEsCape — TRL-5 evidence and execution plan

**Assessment date:** 2026-12-22  
**Repository:** `parsasohrab1/Intelligent-software-for-diagnosing-and-treating-esophageal-cancer`  
**Purpose:** distinguish demonstrated capabilities from missing evidence and drive the integrated product toward TRL 5.

## 1. Current evidence-based position

| Scope | Current status | Evidence / boundary |
|---|---|---|
| Cox prognostic module (`cox_v2`) | **TRL 5 for retrospective software-component validation** | Three independent public cohorts; locked leave-one-cohort-out protocol; API-router replay; reproducible cached inputs. Not a prospective clinical deployment. |
| Legacy prognostic scorer | Retired / failed validation | Kept only to show the failed baseline and prevent accidental clinical use. |
| Risk-of-developing-cancer prediction | Below TRL 5 | Available survival cohorts are cancer cases, not a population-based case-control cohort with a valid incident-cancer endpoint. |
| Treatment recommendation / response | Below TRL 5 | No integrated, sufficiently characterized treatment-to-outcome cohort and no multidisciplinary clinical concordance study. |
| Imaging / endoscopy / pathology AI | Below TRL 5 | No image-pixel assets currently present in the local data folders; metadata files are not images. Cancer-specific labels and external test data are still required. |
| Integrated product | **TRL 4** | Critical modules above are not all validated in a relevant clinical workflow. |

**Do not market the complete product as TRL 5 yet.** The defensible claim is that the retrospective Cox prognostic component has TRL-5-level evidence under the software-specific interpretation documented in `docs/TRL_ASSESSMENT.md`; the integrated product remains TRL 4 until the missing critical modules and full-stack relevant-environment test are completed.

**Deployment check (2026-12-22):** Docker Engine is available and the merged Compose topology parses, but the staging stack was not started: `.env.staging` does not provide `STAGING_POSTGRES_PASSWORD` or `STAGING_MONGODB_PASSWORD`. No default/blank database credentials were used. Complete the local staging secret configuration before running the integrated-stack smoke test.

## 2. Local real-data inventory (reproduced 2026-12-22)

Run `python scripts/audit_esophageal_data_assets.py` to regenerate `docs/validation/REAL_DATA_ASSET_AUDIT.json`.

| Cohort | Source records | Eligible under the locked survival protocol | Events | Available layer | Current use |
|---|---:|---:|---:|---|---|
| TCGA-ESCA | 185 | 184 | 76 | Clinical / TNM / vital status / follow-up | Cox validation |
| GSE53624 | 119 | 119 | 73 | ESCC clinical / TNM / survival; paired tumour-normal samples described in GEO header | Cox validation; expression matrix not integrated |
| ICGC-ESCC via cBioPortal | 88 | 88 | 41 | Clinical / survival and study genomic records | Cox validation; genomic features not yet used |
| **Total (not deduplicated across studies)** | **392** | **391** | **190** | Retrospective public research cohorts | Prognostic validation only |

The current cache includes source snapshots with SHA-256 provenance. The 200 local JSON files under `collected_data` are metadata records, not 200 image files. The audit found **zero local image-pixel assets** in the configured data folders. Do not count those metadata records as imaging training examples.

The current v2 validation was rerun on 2026-12-22:

- pooled C-index: **0.6164** (95% CI **0.5719–0.6590**);
- cohort C-index: TCGA-ESCA **0.6329**, GSE53624 **0.5885**, ICGC-ESCC **0.6332**;
- pooled 3-year AUC: **0.6586**;
- 1-year absolute calibration error: **0.0178**;
- all eight pre-specified acceptance checks passed.

The 391-patient API replay also passed: **0 HTTP failures, 0 model/API mismatches, 0 contract errors**, p50 latency 18.47 ms and p95 26.41 ms in the local TestClient/router test. This is not a full Docker/database/middleware deployment test and not a hospital-site validation.

## 3. Real data sources to integrate next

The three identified imaging collections are now registered in `data/real_world/imaging_sources_registry.json`, with acquisition rules and limitations documented in `docs/REAL_IMAGING_DATA_SOURCES.md`. Registration is metadata-only; no image download or blanket data-use approval is claimed.



### 3.1 Imaging and pathology

1. **NCI Imaging Data Commons — TCGA-ESCA.** IDC currently lists 185 subjects for esophageal carcinoma with CT, segmentation and slide-microscopy modalities plus clinical, genomic and histopathology supporting data. Use its collection query and case identifiers to build a patient-level manifest; download only the selected, permitted studies rather than attempting the entire collection. The IDC collection page reports that the full image export exceeds 1 TB, so selective retrieval is essential.
2. **TCIA TCGA-ESCA radiology subset.** The TCIA collection page describes a 16-participant CT subset with linked TCGA clinical/genomic/pathology information. Use it for DICOM ingestion, image-header QC, patient-ID linkage and pipeline smoke tests only; n=16 is not sufficient for an imaging classifier's clinical validation.
3. **TCIA CMB-GEC.** A newer gastroesophageal-cancer collection lists 27 subjects and CT/MR/PET/whole-slide modalities with clinical/genomic supporting data. Treat this as a candidate feasibility cohort; confirm esophageal-only eligibility, labels, access terms and outcome completeness before pooling.
4. **Endoscopy datasets.** HyperKvasir includes general GI/Barrett-related classes but is not an esophageal-cancer-labelled cohort. It may support endoscopy pipeline engineering or Barrett-related exploratory tasks, not a cancer diagnosis claim. EndoVis Barrett challenge material needs its current access and reuse terms verified before integration.

### 3.2 Diagnosis / risk prediction

- Use a genuine case-control or population cohort with non-cancer controls and a clearly defined incident cancer endpoint. GEO tumour-vs-normal expression cohorts can support molecular classification research, but matched tissue samples are not a population screening cohort and must not be presented as population risk prediction.
- Candidate expression cohorts to assess: GSE43732 and GSE55856. Before training, verify sample-level labels, patient overlap, platform, batch effects, normal-tissue provenance and reuse terms. Split by patient and by cohort; never split paired tumour/normal samples across train and test.
- The GSE53624 cache currently stores the series-matrix header / clinical characteristics only; its full expression matrix is not integrated into a diagnostic model.

### 3.3 Treatment response

- Obtain a cohort with treatment regimen, line/timing, baseline covariates, response/outcome and follow-up. SEER / NCDB access and reuse conditions must be checked, and treatment-effect claims require confounding control (at minimum a prespecified causal/observational analysis plan).
- Until then, keep treatment recommendations as guideline-linked informational support with clinician review; do not generate individualized treatment directives from synthetic data.

## 4. Work packages and TRL-5 acceptance gates

| Work package | Required implementation | Evidence required to close |
|---|---|---|
| WP1 — data governance | Dataset registry, source/version/license, provenance hashes, patient-level de-duplication, split manifest, missingness and label QC | Signed data-use/ethics record where required; machine-readable data card and reproducible audit |
| WP2 — imaging ingestion | IDC/TCIA selective downloader, DICOM/WSI validation, de-identification, patient-level joins, label adjudication | Real image pixels in controlled storage; QC report; expert-reviewed labels; no patient leakage |
| WP3 — diagnostic model | Separate ESCC/EAC tasks; locked protocol; patient- and cohort-held-out tests; calibration and subgroup analysis | Independent external test cohort; sensitivity/specificity/AUROC with confidence intervals; failure analysis |
| WP4 — treatment response | Treatment/outcome data model; missingness/confounding analysis; clinician-panel review | External retrospective validation and documented multidisciplinary concordance; no causal claims without design support |
| WP5 — product integration | Connect validated model artifacts to real API routes and frontend; model/version/provenance display; audit trail and RBAC | Full stack in a relevant test environment with replay, access-control, security, latency and recovery evidence |
| WP6 — clinical workflow | Silent-mode/shadow evaluation with a clinical partner, ethics/IRB approval and local calibration | Site protocol, logs, usability/safety review and signed validation report; no influence on care during silent mode |

## 5. Immediate next actions

1. Preserve the current Cox model and its locked protocol; do not tune thresholds after seeing new cohort results.
2. Add IDC/TCIA manifest ingestion first, beginning with a small, selected set to prove DICOM/WSI linkage and QC. Keep downloaded clinical images outside Git and record checksums and data-use terms.
3. Retrieve and validate the full GSE53624 expression matrix and the candidate GEO diagnostic cohorts; implement patient-level, cohort-held-out splits before training.
4. Secure a clinical partner and governance approvals for local retrospective data and subsequent silent-mode evaluation.
5. Reassess the integrated product only after each critical module has independent evidence and the full stack has been tested in a relevant environment.

## 6. Reproduction commands

```powershell
.\.venv\Scripts\python.exe scripts\audit_esophageal_data_assets.py
.\.venv\Scripts\python.exe scripts\run_real_data_validation_v2.py
.\.venv\Scripts\python.exe scripts\replay_real_patients_through_api.py --report
.\.venv\Scripts\python.exe -m pytest --noconftest --no-cov tests\test_real_data_validation.py tests\test_cox_prognostic_model.py tests\test_real_data_api.py tests\test_esophageal_data_asset_audit.py -q
```

## 7. External source references

- IDC TCGA-ESCA collection: https://portal.imaging.datacommons.cancer.gov/collections/tcga_esca/
- TCIA TCGA-ESCA collection: https://www.cancerimagingarchive.net/collection/tcga-esca/
- TCIA CMB-GEC collection: https://www.cancerimagingarchive.net/collection/cmb-gec/
- NCI GDC TCGA-ESCA project: https://portal.gdc.cancer.gov/projects/TCGA-ESCA
- NCBI GEO GSE53624: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE53624
- NCBI GEO GSE43732: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE43732
- NCBI GEO GSE55856: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE55856
## 8. Imaging intake gate implementation (2026-12-22)

The next engineering increment is implemented in:
- scripts/validate_imaging_manifest.py — deterministic, dependency-light intake validator.
- docs/templates/imaging_manifest.example.json — intentionally empty manifest template (no fabricated patients/assets).
- docs/IMAGING_DATA_INTAKE_AND_VALIDATION.md — controlled intake, storage, labeling, split and model-development procedure.
- tests/test_imaging_manifest.py — positive and negative tests for permissions, direct identifiers, source registry, checksums, patient leakage and cohort-held-out external testing.

The validator blocks unknown source IDs, unverified permissions, malformed SHA-256 values, duplicate series keys, direct-identifier field names, invalid intended-use declarations, patient-level split leakage, mixing a source-level external test cohort with development data, path traversal and missing files (when --image-root is supplied). Optional hash verification checks the acquired asset against the manifest digest.

Verification: 9 manifest tests plus the registry test passed; the broader focused real-data/prognostic/API/audit suite passed 41 tests. Python compilation, git diff --check and the empty example-manifest CLI smoke test passed.

Boundary: this is an engineering/data-governance gate only. The empty example remains an empty template, not an acquired-data manifest. A separate partial acquisition was initiated on 2026-12-23 (see the later imaging-acquisition section); this does not establish full download, expert labels, diagnostic model performance or clinical validation. Product-wide TRL remains 4.

## Imaging acquisition increment (2026-12-23)

IDC inventory release 26.0.0 was queried and recorded. A storage-aware acquisition was started for all TCGA-ESCA CT+SEG and all public CMB-GEC modalities (1,862 series; estimated 45.28 GB). TCGA-ESCA SM (396 series; ~242.34 GB) is inventoried but deferred because the connected computer cannot safely store the full TCGA+ CMB corpus while retaining working space. The live acquisition report and exact modality counts are in docs/IMAGING_DATA_ACQUISITION_PLAN_2026-12-23.md. At the time of this update the download remained in progress; no full-completion claim is made.

A DICOM QC script and tests were added. A partial TCGA-ESCA CT smoke-QC parsed 1,958 files from 7 subjects and 18 series with no missing UIDs, pixel-data elements or dimensions and no duplicate SOP UIDs. PatientName is populated in the headers but PatientIdentityRemoved=YES and de-identification method are present; manual review remains required. No image-diagnosis model has been trained because the image cohorts do not yet have verified clinical labels linked to the image series.

The clinical Cox model was re-run under the unchanged pre-registered LOCO protocol; all eight acceptance criteria passed and the validated model was re-exported. The focused product/data/API/imaging test suite passed 51 tests (3 existing deprecation/configuration warnings). Product-wide TRL remains 4.
