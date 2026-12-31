# Research optimization progress — 2026-12-31

**Decision: whole product remains TRL 4. Research only; no clinical release.**
No new patients, no new independent hospital cohort, and no newly blinded holdout
were acquired in this iteration. Previous datasets remain locally available and
checksum-locked. These experiments are exploratory re-use. Model/threshold
selection in each algorithm used only the indicated development set; knowledge
of earlier reports informed the decision to investigate imbalance/domain shift.

## CCRT: 105 ESCC patients (RECIST, not surgical pCR)
Five author-published CT feature/clinical tables, original 70 train / 24 test /
11 temporal validation. Nested outer five-fold / inner four-fold balanced LR
compared clinical, GTV, CTV and equal late fusion. Outer training OOF AUCs:
0.6004, 0.6096, 0.3654, 0.4561; GTV was selected and refit on 70 source patients.
Source OOF threshold 0.5298722091; OOF AUC is a selection estimate, not an unbiased
generalization estimate.

| Author holdout | Previous primary clinical LR AUC | Optimized GTV AUC (95% stratified bootstrap CI) | Previous accuracy | Optimized accuracy | Previous sensitivity/specificity | Optimized sensitivity/specificity |
|---|---:|---:|---:|---:|---:|---:|
| Test (24, 16 responders) | .6875 | .7266 (.4764–.9375) | 62.5% | 83.3% | 93.75% / 0% | 93.75% / 62.5% |
| Temporal (11, 4 responders) | .8929 | .7857 (.4643–1.0) | 72.7% | 63.6% | 100% / 57.1% | 100% / 42.9% |

Test balanced accuracy .78125; temporal .71429. Previous temporal model is better
on AUC, accuracy and specificity; do not claim uniform improvement. Neither
optimized holdout meets all provisional research gates. Small negative/positive
denominators and wide CIs make clinical conclusions inappropriate. CCRT same
study is not validation of the molecular surgical pCR model.

## Image model: multi-domain robustness
Training 1,382 images (1,081 EEC positive, 98 GastroVision normal, 141 UGIAD neoplasm,
62 UGIAD normal); development validation 206. Three candidate pipelines evaluated;
RGB frozen-encoder/texture LR selected using maximum minimum development stratum
rate, threshold .6334218513. Training source/class strata received equal total
weight. Exact resized fingerprints checked across partitions. Patient linkage is
not established. No pooling of source-specific single-class outcomes.

| Test | Same subset prior classifier | New classifier |
|---|---:|---:|
| EEC positive-frame sensitivity (138) | 104/138 (75.36%) | 135/138 (97.83%) |
| GastroVision normal-frame specificity (21) | 0/21 (0%) | 21/21 (100%; Wilson 95% CI 84.5–100%) |
| UGIAD author test (65; 45 positive/20 normal) accuracy | 63/65 (96.92%) | 64/65 (98.46%) |
| UGIAD author test AUC | .9956 | 1.0 |
| UGIAD author test sensitivity | 95.56% | 100% |
| UGIAD author test specificity | 100% | 95% |

These are image-level reused holdouts. In the GastroVision subset, previous
development used the entire dataset, including this subset; the new classifier
fits on only its new training subset. EEC/GastroVision class is confounded
with source; the high rates can reflect acquisition characteristics rather than
pathology. UGIAD labels are neoplasm vs normal, not proven invasive cancer vs
healthy patients. Bootstrap intervals over images cannot account for unknown
patient correlation. No deployment of these model weights to clinical inference.

## Data acquisition status and next required steps
- IPCL: official Synapse project syn21636566, 114 study patients; 102 available
  patients, 61,206 frames. Login session expired and the public project remains
  signed-out. Raw authorized archives not acquired. No patient-level result.
- RARE25: official challenge public development images from two centers (3,095
  images, 158 neoplasia; non-commercial license). Author-linked HF dataset
  TimJaspersTue/RARE25-train metadata request returned HTTP 401; no access or data
  obtained. Research-use only if later legitimately accessible, no commercial
  deployment without appropriate permission. Not cancer vs healthy patients:
  non-dysplastic Barrett is the negative class.
- Independent pCR endpoint: Zhang et al., DOI 10.1038/s41392-020-00221-8,
  multicenter 252 patients including the already-used GSE45670. Other
  individual data available from corresponding authors on reasonable request,
  not a downloadable verified independent patient dataset. No outreach sent.
- Need a new, authorized patient/site-level image dataset with histologic labels
  and independent matched-regimen pre-treatment response cohort; freeze models
  before evaluation. Require prespecified operating criteria, uncertainty,
  data provenance and representative clinical workflow assessment. Integrated
  nanosystem-specific PK/PD, efficacy and safety evidence still required.

## Reproducibility and product integration
- Protocol: OPTIMIZATION_PROTOCOL_2026-12-31.md.
- Reproduce: python -m scripts.optimize_ccrt_response (or --download)
  and PYTHONPATH=<research torch environment> python -m scripts.optimize_endoscopy.
  The latter requires cached EEC/GastroVision/UGIAD and prior EEC and UGIAD
  artifacts; CPU PyTorch is not in the lightweight research CI.
- Two private joblib artifacts; hash and replay checks recorded in aggregate
  reports. No patient rows/images/weights committed to GitHub.
- GET /api/v1/real-data/optimization-validation and MolecularEvidencePanel
  surface the evidence with explicit no-release flags and fail-closed checks.
- Research checks and frontend smoke workflow on the previous head succeeded;
  main CI failed black formatting for existing app files. Local pre-change
  black 23.11.0 check reported 175 files needing formatting (11 unchanged).
  Only touched app modules formatted here; no repository-wide unrelated
  reformat or weakening of CI. Main CI may still fail for untouched modules.
