# Technology Readiness Level (TRL) Assessment — INEsCape

> Last updated: 2026-12-22 · Basis: reproducible evidence in the repository (not claims). See the [TRL-5 execution plan](TRL5_EXECUTION_PLAN_2026-12-22.md) and [real-data asset audit](validation/REAL_DATA_ASSET_AUDIT.json).
> TRL is an indicator of **technology readiness**, not regulatory status; none of these assessments implies FDA/CE/Ministry of Health approval.

## 1. Summary result

| Domain | TRL | Status |
|---|---|---|
| **Clinical prognostic module (`cox_v2`)** | **5** (adapted definition for software; retrospective) | Criteria met — with the limitations in section 4 |
| Old prognostic score (`PrognosticScorer`) | ≤ 4 | **Rejected** in real validation; replaced |
| Disease risk (`RiskPredictor`) | 3–4 | Cannot be validated with case-only data |
| Treatment recommendation (`TreatmentRecommender`) | 3–4 | Rule-based; no "treatment → outcome" data |
| Imaging / MRI / surgery / GAN / XAI | 3–4 | Synthetic data only or without real clinical labels |
| **Whole product** | **4** | Product TRL = the lowest TRL among the critical components |

> **Therefore "the product has reached TRL 5" is not a correct claim; "the prognostic module has reached TRL 5" is correct.**
> The path to bringing the whole product to 5 is given in section 5.

## 2. Definition used

TRL 5 = "the technology/component has been validated in a **relevant environment**" (NASA/ISO 16290 scale).
For a medical-software component we have interpreted this as follows (all three conditions are required):

1. **Representative real data** instead of synthetic data; with a pre-registered protocol and **out-of-sample/independent** validation.
2. **The component was tested at the product interface level** (the real API) with real inputs, not just the internal function.
3. **Reproducibility**: the data version, hashes, code, and thresholds are recorded and a re-run is possible.

## 3. Evidence (prognostic module)

| Condition | Evidence | Status |
|---|---|---|
| Real data, multiple independent cohorts | TCGA-ESCA (GDC DR 46.0, n=184), GSE53624 (n=119), ICGC-ESCC (n=88) — 391 patients, 190 deaths | ✅ |
| Pre-registered protocol | [v1](validation/VALIDATION_PROTOCOL.md) and [v2](validation/VALIDATION_PROTOCOL_v2.md) were committed before any run; amendments are dated | ✅ |
| Out-of-sample validation | leave-one-cohort-out: the model never saw the test cohort | ✅ |
| Performance | Pooled C-index **0.616** [0.572–0.659]; every cohort ≥ 0.588; AUC(3y) 0.659; log-rank p < 1e-6; 1-year calibration error 0.018 | ✅ 8/8 criteria |
| Failures honestly recorded | The v1 model failed 5/7 criteria ([v1 report](validation/REAL_DATA_VALIDATION_REPORT.md)) and was demoted in the product | ✅ |
| API-level test | 391 real patients through the real `cds`/`real_data` routers: 0 errors, 0 inconsistencies ([report](validation/API_REPLAY_REPORT.md)) | ✅ (router level) |
| Reproducibility | raw data hash, GDC version, fixed seeds, `scripts/run_real_data_validation_v2.py`; a re-run is bit-for-bit identical | ✅ |
| Release gate in code | `scripts/export_validated_model.py` does not export the model on FAIL | ✅ |
| Automated tests | 23+ network-free tests: analytic gradient, recovery of a known HR, manual KM/log-rank values | ✅ |

## 4. Limitations and **prohibited** claims

* **Superiority over AJCC staging has not been proven.** Post-hoc analysis: ΔC = +0.017 with 95% CI [−0.024, +0.056]. The model is "not worse than it" (A8) but "better than it" has not been proven. The current added value of the model is age/sex/histology and a probabilistic output (1- and 3-year survival), not better discrimination.
* Discrimination is **moderate** (C ≈ 0.62); it is not sufficient for independent clinical decision-making.
* 5-year survival was **not validated** (calibration is heterogeneous across cohorts) and is deliberately not in the API.
* EAC histology has only n=89 and a C-index of 0.565 — EAC-specific performance has not been established.
* The cohorts are retrospective, mainly surgically treated ESCC from China, and TCGA; they are not representative of all populations (including Iran). **Validation on patients at the site of use is required** (especially calibration).
* The features are baseline only (no ECOG, treatment, or biomarkers).
* "Relevant environment" here = real data + API level; **not** an actual clinical site. The test runs on TestClient (without Docker/DB/the full middleware).
* Retrospective validation on public data is **not regulatory approval**; a separate SaMD pathway (IEC 62304, ISO 14971, clinical evaluation) is required.

## 5. Path to bringing the whole product to TRL 5

| Module | What is required | Suggested data source (see the [catalog](../app/services/real_data/catalog.py)) |
|---|---|---|
| Disease risk | A case–control or population cohort with the "disease onset" outcome + a pre-registered protocol | Application to UK Biobank / BEST consortium (requires an agreement); GEO case–control for a gene-expression model |
| Treatment recommendation | "Treatment → survival" data with confounder adjustment; agreement evaluation with a clinical panel | SEER (requires a data-use agreement), NCDB (institutional application) |
| Imaging | Real labeled image data: endoscopy and CT/MRI | HyperKvasir/EndoVis (Barrett), TCIA-ESCA CT (n=16, smoke test only); **RARE25 is non-commercial** |
| System integration | Running the whole stack (Docker + DB + middleware) with real replay; load testing | Requires a full installation of the dependencies (not possible in the current environment) |

## 6. Steps after TRL 5 (toward 6)

1. **Shadow/silent-mode** evaluation at a treatment center with IRB approval (without affecting clinical decisions) and local recalibration.
2. Model change control (version lock, Predetermined Change Control Plan), requirements traceability, IEC 62304 / ISO 14971.
3. Adding new cohorts (SEER, local sites) and re-running the protocol with an amendment — not tuning the thresholds.

## 7. Reproduction

```bash
python scripts/run_real_data_validation.py        # v1 (old model; expected: FAIL)
python scripts/run_real_data_validation_v2.py     # v2 (Cox model; expected: PASS)
python scripts/export_validated_model.py          # only on PASS
python scripts/replay_real_patients_through_api.py --report
pytest --noconftest --no-cov tests/test_real_data_validation.py tests/test_cox_prognostic_model.py tests/test_real_data_api.py
```
## 8. Imaging intake control added (2026-12-22)

A machine-checkable manifest validator and an empty example template have been added. They enforce source-registry membership, permission verification, intended-use declarations, pseudonymous keys, SHA-256 syntax/optional file verification, duplicate-series checks, patient-level split isolation and source-level external-test isolation. This improves data-governance and reproducibility readiness but does not change the imaging module's TRL: no real image pixels have been acquired into the controlled pipeline and no expert-labeled imaging evaluation has been completed.

## 9. Evidence update — 2026-12-30

See [new retrospective development report](validation/TRL5_PROGRESS_2026-12-30.md). Four complete real expression matrices (225 specimens) are locally cached. A fixed RF tissue classifier reproduced the research gate on an independent 28-patient (56 specimens) cohort (AUC 0.967, sensitivity 96.4%, specificity 82.1%); the original LR primary failed its sensitivity gate. The pCR response models lack adequate internal sensitivity and independent validation. Real CT acquisition and decoding of 21 DICOM slices passed file/pixel QC, but de-identification review and cancer-specific labels remain missing. The existing Cox prognosis model was revalidated on 391 eligible cases with all 8 criteria passing. The frontend build and focused tests passed. **Whole product remains TRL 4 and NOT clinically released.** No population-screening, patient-specific treatment, or nanosystem-formulation validation claim is supported.

## 10. Follow-up (2026-12-31)

The previous research snapshot was recovered from its private cache, all four GEO digests verified, and training independently re-executed. Patient-paired bootstrap and exploratory nested CV are documented in [the follow-up](validation/TRL5_PROGRESS_2026-12-31.md). This does not add an independent response cohort or clinical environment validation; whole product TRL is still 4.

## 11. Additional real-data validation (2026-12-31)

See [new cohort and endoscopy results](validation/TRL5_ADDITIONAL_REAL_DATA_2026-12-31.md). EEC-2022 expert mask localization was trained and tested (U-Net test mean Dice 0.635; 138 positive test frames); patient-level screening and external site evaluation still missing. Three additional labeled response cohorts were evaluated separately and the transfer test had zero specificity. New response results are insufficient for clinical or relevant-environment validation. EAC GSE207526 expression acquired but response labels missing. Whole product remains TRL 4.

## 12. Independent source evaluation (2026-12-31)
See [external evidence](validation/TRL5_EXTERNAL_REAL_DATA_2026-12-31.md).
New independent image labels and pathological response cohort acquired, trained
and evaluated. External image alert specificity remains below threshold; high
within-UGIAD image accuracy fails cross-source robustness. Cross-regimen response
RF AUC 0.770 but sensitivity 33.3%; source-only threshold tuning results in
specificity 6.9%. These do not meet the relevant-environment evidence gate.
Whole product remains TRL 4, research only; no clinical deployment.
