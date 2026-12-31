# INEsCape — revalidation and development, 2026-12-31

Target: parsasohrab1/Intelligent-software-for-diagnosing-and-treating-esophageal-cancer.
Base snapshot: 29fc5b59df1aded6270959ae55d976ba44b0eb23. The related imFNarges
repository has the same observed head and read-only connector access.

## Status and exact data re-use
The private 2026-12-30 handoff archive (48,216,234 bytes, SHA-256
7809bb777ab2740dc7b9fef78db51b47ebc382b39cc652cd0924c335478b37b2)
was recovered, extracted and compared against the target Git tree. All 703
tracked files were present; the archive includes the previous unpublished research
changes. The 4 GEO matrices and 3 clinical source snapshots are kept in the ignored
data/real_world/cache directory. All four locked molecular SHA-256 values were checked.
No newly downloaded source cohort is claimed; network access in this execution
environment is limited. The 21-slice prior TCIA smoke test is historical,
not re-run; its quarantined raw DICOM is not in the archive or public Git.

| Task | Cohort(s) | Real data used |
|---|---|---|
| ESCC tissue diagnosis development | GSE20347, GSE45670 | 72 specimens |
| External test 1 | GSE26886 | 28 eligible out of 69 |
| External test 2 | GSE161533 | 56 specimens, 28 matched patients, out of 84 |
| pCR response | GSE45670 | 28 biopsies, 11 pCR and 17 non-pCR |
| Prognosis | TCGA-ESCA, GSE53624, ICGC-ESCC | 391 eligible from 392, 190 events |

Molecular source matrices total 225 specimens before exclusions. The response
biopsies overlap with tissue training; counts are not unique people.

## This execution
Same Python 3.12 and numerical-library versions as the locked protocol.
- Re-executed logistic regression, random forest and dummy baseline; both initial
  tissue and CRT evaluations match prior metrics. All three JSON artifacts retained
  as research-only, and the frozen forest replay matches the confirmation.
- Re-executed independent RF confirmation: AUC 0.96684, accuracy 0.89286, sensitivity
  0.96429, specificity 0.82143; 27 TP, 1 FN, 23 TN, 5 FP. All three point-estimate
  research gates pass; not a screening test or clinical validation.
- Re-executed paired-cluster bootstrap (2,000 draws): AUC 95% interval
  [0.9082, 1.0000]; accuracy [0.8214, 0.9643]; sensitivity [0.8929, 1.0000];
  specificity [0.6786, 0.9643]. Both matched specimens correct for 22/28 pairs.
- Exploratory nested 5x4 CV: LR AUC 0.68984, accuracy 0.57143, sensitivity 0.36364,
  specificity 0.70588 (4 TP, 7 FN, 12 TN, 5 FP). Prior LR AUC 0.67914,
  accuracy 0.53571, sensitivity 0.18182, specificity 0.76471. Majority baseline
  accuracy 0.60714. Sensitivity improves, specificity drops, accuracy remains below
  majority baseline. No independent response cohort. Do not release.
- Re-executed cohort-held-out Cox validation: 391 cases, C-index 0.61640493;
  all 8 locked criteria pass. No claim of superiority over AJCC or 5-year survival.
  New candidate not substituted into deployed prognosis.
- Seven new unittest tests passed, including HTTP TestClient read-only endpoint,
  failure-closed policy, patient-pair resampling, source hashes and catalog status.
  Existing 65 focused tests and frontend build were passed in the previous
  handoff but not rerun as a whole in this session (pytest and npm dependencies
  not installed). Full stack and clinical workflow not tested.
- GitHub CI run 52101327270 failed at setup Python; other steps skipped. Align
  CI and Docker base with the documented Python 3.11 runtime, retain full CI checks.
  New branch CI must be verified separately.

## New source candidates (not acquired or validated)
- GSE199630 (28 pretreatment ESCC RNA-seq biopsies, 16 good/12 poor CCRT response):
  https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE199630.
  Endpoint and platform differ from surgical pCR: harmonize and review before use.
- GSE43519 (21 ESCC patients, 42 pre/post whole-blood samples):
  https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE43519. Blood is not tissue;
  restrict prediction to pretreatment and use patient-level splitting.
- GSE207526 (107 EAC patients described, 120 GEO samples):
  https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE207526. Separate histology
  and regimen; verify distinct patients and response labels.
GEO public research access is not a blanket commercial license. Review original
submitter permissions and prohibit reidentification. No raw patient data committed.

## Product changes and final gap
Add read-only aggregate follow-up endpoint and patient-data evidence panel;
add candidate source catalog entries, deterministic paired bootstrap and nested
CV script, unit tests, and CI entry. No patient-specific research model deployment.
**Overall TRL remains 4.** Adapted retrospective prognosis TRL 5 retained;
tissue model is promising but not an externally validated clinical interface.
Remaining gates: independently validated disease-onset/surveillance risk,
regimen- and endpoint-matched treatment response, licensed labeled imaging and
expert validation, formulation-specific nanotherapeutic PK/PD/toxicity/effectiveness
data, and full-stack clinical-relevant environment with safety/security review.
No regulatory approval or clinical efficacy is implied.

## Reproduce
From the product's isolated research environment with locked source caches:
```bash
python -m scripts.train_molecular_research
python -m scripts.confirm_molecular_forest
python -m scripts.evaluate_molecular_followup
python -m scripts.revalidate_prognostic_research
python -m unittest tests.test_molecular_followup_unittest -v
```
Use --download on the first three commands only when approved external access and
source rights are confirmed; locked SHA mismatch stops execution. The clinical
source loader defaults to cache, and --refresh re-acquires clinical data.
