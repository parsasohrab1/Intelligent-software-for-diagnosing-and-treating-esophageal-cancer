# Clinical imaging and treatment-response development plan

**Product:** INEsCape  
**Status:** research-development workstream; not a diagnostic device release  
**Updated:** 2026-12-27

## Executive decision

The repository currently has no local endoscopy image pixels and no treatment-to-outcome cohort. Therefore no new cancer-detection or treatment-response model can honestly be reported as trained or clinically validated in this change. This work adds reproducible, permission-gated training pipelines and blocks the existing unsupported rule-based treatment-response probability.

## 1. Endoscopy image model

### Dataset suitability

| Dataset | Modality / labels | Terms | Permitted role in this project |
|---|---|---|---|
| HyperKvasir | GI endoscopy; labelled classes include upper-GI findings but not an esophageal-cancer ground truth | CC BY 4.0; attribution required | Research pretraining / technical pipeline only. Never relabel as cancer. Original dataset has no patient identifiers, so it cannot support patient-level independent clinical validation. |
| TCIA TCGA-ESCA | CT DICOM; 16 participants | CC BY 3.0 with required attribution | DICOM ingestion/QC smoke test only; too small for a clinical imaging model. |
| Kvasir-SEG | Colon polyp segmentation | Research/education only; commercial use requires written permission | Excluded from commercial product training unless written permission is obtained. |
| Site-collected endoscopy | Requires expert labels and source-site governance | Written data-use permission, ethics/IRB as applicable | Required for esophageal-lesion / cancer model training and independent patient-level evaluation. |

References:
- HyperKvasir paper and CC BY 4.0 statement: https://www.nature.com/articles/s41597-020-00622-y
- TCIA TCGA-ESCA collection: https://www.cancerimagingarchive.net/collection/tcga-esca/
- Kvasir-SEG terms: https://datasets.simula.no/kvasir-seg/

### Training contract

The endoscopy trainer accepts a CSV manifest with these columns:

- `source_id`, `subject_key` (pseudonymous patient key), `relative_path`
- `diagnosis_label`, `label_source`, `anatomy`, `modality`
- `split` (`train`, `validation`, `test`, or `external_test`)
- `permission_verified` (must be true), `qc_status` (must be `pass`)
- `sha256` (SHA-256 of each image)

The pipeline blocks missing permissions, direct patient identifiers, invalid hashes, patient leakage across splits, source overlap between development and external test, and datasets without at least two labelled classes. It reports ordinary image-classification metrics, not clinical sensitivity claims. The target label taxonomy is supplied by the expert-labelled manifest; the software does not infer a cancer diagnosis from unrelated GI labels.

### Required clinical evidence before any cancer-detection claim

1. A cohort of esophageal endoscopy images with expert-confirmed labels (histopathology reference standard where appropriate).
2. Patient-level split; no frame/image from one patient may appear in multiple splits.
3. Independent external test cohort from a different site/source.
4. Prespecified primary endpoint, sensitivity/specificity, PPV/NPV at intended prevalence, calibration, subgroup analysis, confidence intervals, and adjudication of disagreements.
5. Prospective silent-mode evaluation at the intended clinical site, followed by the applicable SaMD clinical evaluation and regulatory process.

## 2. Treatment-response model

The existing `TreatmentResponsePredictor` used an unvalidated hand-written rule set to produce a probability. That fallback is disabled: if a trained model is not loaded, the service now raises an explicit error instead of returning a fabricated probability.

The new training script requires:
- one row per patient and a stable pseudonymous `patient_key`;
- `response_label` defined by a prespecified clinical endpoint (e.g. pathological complete response / a specified tumour-regression grade);
- `treatment_regimen` and only pre-treatment `baseline_*` covariates;
- explicit train, validation, and external-test partitions;
- a separate external source for the external-test partition.

Post-treatment variables, patient identifiers, free-text outcome proxies, and target-derived fields are excluded. The script produces a research artifact and metrics; it deliberately marks the model **not eligible for clinical release**. Clinical release requires external validation, calibration, clinical review, and regulatory assessment.

### Candidate data route

SEER provides population-based cancer registry data and treatment-related variables under data-use agreements and documented limitations. It is not automatically suitable as a pathological response dataset. A site-level neoadjuvant cohort with treatment regimen, baseline variables, and pathology response is preferred. SEER access and limitations: https://seer.cancer.gov/data/agreements.html and https://seer.cancer.gov/data/access.html

## 3. Data acquisition governance

- Never commit raw patient images, DICOM, pathology slides, or row-level patient data to Git.
- Store data outside the repository in an access-controlled data volume.
- Commit only schemas, source references, non-identifying manifests, code, aggregate metrics, and checksums.
- Record dataset version, terms, attribution, acquisition date, permission evidence reference, and hash.
- Do not use a dataset for commercial development unless its terms explicitly permit it or written permission is obtained.
- Do not use synthetic images as clinical evidence or mix synthetic samples into the independent external test.

## 4. Current status after this change

| Workstream | Delivered in this branch | Still required |
|---|---|---|
| Endoscopy model | Patient/source/permission-gated CNN training pipeline | Expert-labelled esophageal image cohort; data acquisition; actual training and external validation |
| Treatment response | Leakage-aware baseline-only model training pipeline; unsafe heuristic fallback disabled | Real treatment/outcome cohort; independent external validation; clinical calibration |
| Regulatory evidence | Requirements and dataset terms documented | Intended-use statement, risk classification, IEC 62304 / ISO 14971 evidence, clinical evaluation |

**No new model has been trained in this branch.** There were no eligible local image pixels or treatment-response rows in the repository at the time of development. Whole-product TRL therefore remains unchanged.
