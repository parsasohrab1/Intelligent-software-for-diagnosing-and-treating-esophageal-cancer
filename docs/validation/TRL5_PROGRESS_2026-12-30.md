# INEsCape: real-data development and TRL-5 progress — 2026-12-30
Target repository: https://github.com/imFNarges/integrated-nanosystem-esophageal-cancer (main snapshot 29fc5b59df1aded6270959ae55d976ba44b0eb23). Existing GitHub connector reports pull=true, push=false. Changes are local commits and transferable as a patch, not a remote push.

## New real-data evidence

| Source | Input acquired | Use |
|---|---:|---|
| GSE20347 (GPL571) | 34 specimens / 17 matched pairs | Tissue classifier development |
| GSE45670 (GPL570) | 38 specimens; 28 ESCC biopsies (11 pCR, 17 non-pCR), 10 non-tumour | Tissue development; internal CRT response evaluation |
| GSE26886 (GPL570) | 69 specimens; 9 ESCC + 19 healthy squamous eligible | Locked first external tissue test (41 Barrett/EAC excluded) |
| GSE161533 (GPL570) | 84 specimens / 28 patients; 56 tumour/normal, 28 paratumour | Second, independent RF test; no refitting on either external cohort |
| TCGA-ESCA / GSE53624 / ICGC-ESCC | 392 clinical records; 391 eligible, 190 events | Existing prognostic model revalidation |
| TCIA TCGA-ESCA CT | one series, 21 real DICOM pixels decoded | Ingestion/QC only, not cancer labels or imaging development |

225 expression specimens were downloaded; 156 (72 development, 28 first external, 56 independent confirmation) used for tissue classification. The treatment-response specimens overlap with the tissue development cohort; these counts cannot be added as unique patients. Clinical prognosis cohorts are separately used and may have unknown overlap with expression cohorts.

NCBI direct processed matrices have SHA-256 recorded in molecular JSON results; cached source files are excluded from Git and Docker build. GEO disclaimer: https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html. NCBI itself places no GEO usage restrictions, but submitter rights may apply; research access is not a blanket commercial license. TCIA citation: Lucchesi & Aredes (2016), TCGA-ESCA v3, https://doi.org/10.7937/K9/TCIA.2016.VPTNRGFY, CC BY 3.0. All 21 DICOM objects declared identity removed but had PatientName field populated; burned-in-annotation absence was not explicit. Raw CT remains quarantined in the ignored local cache; not included in exported package. No identifiable values exposed. Manual privacy and expert label review required.

## Demonstrated model performance
Pre-test protocol: MOLECULAR_RESEARCH_PROTOCOL_2026-12-30.md; amendment locked separately before independent RF confirmation. No synthetic data and no threshold tuning on test cohorts. Preprocessed public microarray values differ by platform and cohort; per-sample rank scaling and exact common-probe IDs (22,277) used for tissue model. Feature selection in training only; fixed 25 probes.

| Task / model | Test | AUC | Accuracy | Sensitivity | Specificity |
|---|---|---:|---:|---:|---:|
| Tissue primary LR | GSE26886, n=28 | .953 | 67.9% | 11.1% | 94.7% |
| Tissue alternative RF | GSE26886, n=28 | .965 | 92.9% | 88.9% | 94.7% |
| Tissue RF locked independent confirmation | GSE161533, n=56 (28 pairs) | .967 | 89.3% | 96.4% | 82.1% |
| CRT pCR LR | 5-fold OOF, n=28 | .679 | 53.6% | 18.2% | 76.5% |
| CRT pCR RF | 5-fold OOF, n=28 | .636 | 53.6% | 18.2% | 76.5% |

RF confirmation: TP=27, FN=1, TN=23, FP=5; sensitivity Wilson interval 82.3–99.4%, specificity 64.4–92.1%. Point thresholds met; specificity interval is wide. These are exploratory retrospective tissue-classification results, not diagnosis of unselected patients. The original primary LR research gate failed and stays recorded. pCR performance underwhelming; dummy accuracy was 60.7%. No independent response cohort. Retrospective data may share unreported patients across studies; no person-level cross-study linkage proves independence. No causal inference or personalized treatment advice. The three resulting JSON parameter artifacts have clinical_release=false. RF alternative selection was explicit after the first holdout; unseen second study confirmed it. The model was not tuned on the second cohort.

Existing Cox prognostic validation rerun with freshly acquired cohorts: pooled C-index 0.616405, 95% CI 0.571866–0.659237; AUC(3y) 0.658576, 8/8 criteria passed; no proven superiority over AJCC. 391 requests through actual FastAPI CDS router: 0 failures, 0 mismatches, 0 contract errors (in-sample replay, separate from out-of-sample validation). Original deployed prognosis artifact unchanged. Revalidation candidate kept separate.

## Software integration
- Read-only GET /api/v1/real-data/molecular-validation exposes aggregate evidence and research-only release status; status "research_evaluated" in catalog is separate from previously validated prognosis.
- Visible frontend route Patient Data > Real Data displays metrics and failed/blocked gates. 22 pre-existing TypeScript errors addressed in frontend (unused declarations, type guarding, status-icon type). Production frontend build passes; no claim of full patient workflow test.
- Focused tests: 65 passed (18 new molecular tests + 47 relevant existing tests); includes source checks, split isolation, model artifact replay, HTTP API validation, DICOM QC.
- Isolated pinned research dependencies; manual workflow supports re-download of locked source snapshots. No CI run on GitHub due read-only access. Full Docker/postgres/Mongo/Redis staging not run and no hospital workflow validation.
- Files: app/services/real_data/molecular.py, scripts/train_molecular_research.py, scripts/confirm_molecular_forest.py, scripts/qc_tcia_esca_smoke.py, scripts/revalidate_prognostic_research.py, tests/test_molecular_research.py; model artifacts and aggregate reports here. No raw image or genomic data loaded into a clinical endpoint.

## Honest TRL assessment
Whole integrated product stays TRL 4. Prognosis retains repository's adapted retrospective TRL-5 claim. Molecular tissue classifier achieves independent research-gate confirmation, not evidence of clinical environment/interface validation of patient predictions. Treatment response remains exploratory; clinical disease onset risk, EAC, actual imaging diagnosis/segmentation, nanosystem formulation and full-stack clinically relevant validation remain blocked.

Next actions:
1. External treatment-response cohort with pretreatment biospecimens and harmonized endpoint/regimen; no overlap. Larger cohort for stable sensitivity and calibrated predictions.
2. Prospective population or Barrett surveillance data with valid endpoint. Candidate ACID Trial: https://doi.org/10.5061/dryad.cfxpnvxp2 (3050 records, 18 hospitals; data page requires authenticated download; API returned 403; not downloaded). This is risk of prevalent surveillance neoplasia, not incidence risk.
3. Expert-annotated endoscopy/CT with cancer labels and patient/source split; appropriately licensed training, plus annotation/inter-reader concordance. TCIA CT smoke cohort is not a labeled classification cohort.
4. Nanosystem: NCI caNanoLab/CRDC General Commons (https://datacommons.cancer.gov/news/cananolab-data-live-general-commons) candidate for characterization assays; formulation-specific ESCC PK/PD, biodistribution, toxicity and therapeutic efficacy still need matched experimental data and relevant environment. No claim that generic nano formulation data validates this nanosystem.
5. Full integrated staging + clinical shadow mode with site approval, independent test and safety review. No clinical or regulatory approval implied.

## Reproduce
In the product root, use a separate Python 3.12 environment:

```bash
python -m venv .venv-research
# Windows: .venv-research\Scripts\activate
# macOS/Linux: source .venv-research/bin/activate
pip install -r requirements-research.txt
python -m scripts.train_molecular_research --download
python -m scripts.confirm_molecular_forest --download
python -m scripts.qc_tcia_esca_smoke --download
python -m scripts.revalidate_prognostic_research
python -m pytest --noconftest -o addopts="" tests/test_molecular_research.py tests/test_real_data_api.py tests/test_real_data_validation.py tests/test_cox_prognostic_model.py tests/test_dicom_qc.py tests/test_imaging_sources_registry.py tests/test_tcia_acquisition.py tests/test_imaging_manifest.py
python scripts/replay_real_patients_through_api.py
cd frontend
npm ci
npm run build
```

Source matrices and clinical caches are contained in the private handoff package under data/real_world/cache. Downloads are skipped if cache is present; molecular source digest mismatches fail closed. For CT re-download use the script, which checks license and pixel decoding; keep outside operational clinical storage and review de-identification.
Repeated molecular training/confirmation returned identical metrics and artifact hashes (timestamps excepted).
