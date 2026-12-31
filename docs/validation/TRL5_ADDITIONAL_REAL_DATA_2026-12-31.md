# INEsCape — additional real-data development, 2026-12-31

Research branch: research/trl5-real-data-2026-12-31.
Parent commit: 738108b3f8e7a202811e3af597bfb4ad0a9b3083.

## Acquired and placed (actual downloads)
Eight GEO processed-source/metadata/platform files (36,274,555 bytes) plus the
author's 499,371,119-byte EEC-2022 ZIP, total **535,645,674 bytes** before
extraction. SHA-256 checks pass. Source files remain in ignored private cache
under data/real_world/cache/followup and data/real_world/imaging/eec2022.
- GSE199630: 28 tumour biopsies, 16 good / 12 poor CCRT response, 27,704 gene
  features after symbol aggregation; CPM and metadata files.
- GSE43519: 42 blood samples from 21 paired patients; one baseline per patient,
  10 complete / 11 non-complete; 21 post-CRT samples excluded; 17,047 features.
- GSE207526: 120 expression columns, 18,845 rows, 120 metadata specimens.
  Response labels absent in available GEO metadata; no response model trained.
- GSE165252 PERFECT: 77 source EAC specimens, 35 baseline, 42 non-baseline,
  3 unlabeled baseline excluded, 32 labeled baseline patients (12 responders,
  20 non-responders). Combined CRT + atezolizumab, 62,300 features.
- GPL570 platform annotation for locked cross-platform transfer.
- EEC-2022: 1092 train + 135 validation + 138 test positive images with expert
  binary masks, 1117 non-EEC frames excluded because patient overlap cannot
  be resolved. Author reports 225/52/50 patients in original partitions.
  Exact pixel duplicate exclusion: 11 train, 1 val, 0 test; 1081/134/138 used.
  Differing filename schemes prevent independent subject linkage; preserve
  source split, do not infer patient independence.

Official records: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE199630,
https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE43519,
https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE207526,
https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE165252,
https://github.com/lhaippp/YOHO (Li et al., IEEE TIP 2024, arXiv:2306.05912).
Public availability does not grant blanket commercial use. Test-set MIT is
stated by YOHO authors; commercial permission for full archive not verified.
Keep image weights and full archive in private research cache. No patient
identifiers, raw medical images, expression matrices or individual predictions
are committed to public GitHub. A private checkpoint contains 8 new GEO files
and 2 trained imaging model JSON artifacts (no raw EEC images).

## Actual response model outcomes
All response CV is internal exploratory validation, not an external common
endpoint. Logistic model selection nested in training folds, fixed outer test
folds; fixed RF and dummy comparators. Final LR research weights generated, no
clinical prediction endpoint.

| Cohort | N | Model | ROC AUC | Accuracy | Sensitivity | Specificity |
|---|---:|---|---:|---:|---:|---:|
| GSE199630 | 28 | nested LR | .651 | 50.0% | 56.3% | 41.7% |
| GSE199630 | 28 | fixed RF | .599 | 60.7% | 75.0% | 41.7% |
| GSE43519 | 21 | nested LR | .418 | 42.9% | 20.0% | 63.6% |
| GSE165252 | 32 | nested LR | .471 | 53.1% | 33.3% | 65.0% |
| GSE165252 | 32 | fixed RF | .450 | 56.3% | 16.7% | 80.0% |
| GSE45670 → GSE199630 | 28 | exploratory cross-assay LR | .536 | 57.1% | 100.0% | 0.0% |

The last model uses 17,115 overlapping gene symbols, fits source pCR only and
scores a different target CCRT endpoint; specificity is zero. It fails as a
usable classifier and **is not independent surgical pCR validation**. The
PERFECT majority baseline accuracy is 62.5%; both models underperform it.
None of these results supports patient-specific treatment selection. No
threshold retuning using held-out results. No new diagnosis of EAC from unlabeled
response data.

## Actual imaging outcomes
Two research models trained on positive EEC frames at 64x64. Fixed pixel
baseline selected using validation set; compact U-Net trained for 12 epochs
(PyTorch 2.8.0 CPU); checkpoint and threshold selected by validation Dice only.
Both selected models tested on the same 138 original held-out test frames.
Since study-level RF result was already observed, U-Net is an exploratory
follow-up, not an independent confirmation.

| Model | Mean Dice | Mean IoU | Pixel sensitivity | Pixel specificity |
|---|---:|---:|---:|---:|
| RF baseline | .5322 | .4046 | 90.74% | 36.00% |
| Compact U-Net | .6350 | .4962 | 79.24% | 71.93% |

Mean Dice improves +.1029 and pixel specificity +35.93 percentage points,
at a sensitivity decrease of 11.50 percentage points. U-Net selected epoch 12;
validation mean Dice .6877. Both research JSON artifacts replay verified
to 1e-6 against model probabilities. These are lesion-localization metrics,
not patient-level diagnostic sensitivity/specificity. No negative-patient
screening claim, no hospital or other external-site validation. No clinical
activation. Image weights retained in private ignored cache rather than public
repository while full-source commercial redistribution rights are uncertain.

## Integration and verification
- New locked source registry, response and endoscopy research scripts.
- Read-only GET /api/v1/real-data/additional-validation; fail closed when
  evidence missing, invalid, or clinical release guard is violated.
- Dashboard Patient Data > Real Data panel displays separate outcomes and
  both imaging models with correct denominators and research warnings.
- 15 local unit tests passed, including source hash, real data loading,
  baseline-only pairing, actual image/mask decoding, model artifact and API
  contracts. Production frontend build (tsc + vite) passed.
- Focused backend regression suite: 73 passed, 2 deprecation warnings.
  This is not a full clinical or end-to-end staging validation.
- Prior full CI failed at dependency resolution: conflicting Black 23.11.0
  and 23.12.1 pins. Removed duplicate dev pin, retained runtime tooling and
  all lint and test gates. New branch CI status must be checked after push.
- Full product remained **TRL 4**. Retrospective prognosis adapted TRL5
  previously documented. Imaging research evidence improved, but response
  results weak and no medically relevant operational validation.
- To reach TRL5 for whole product: independently labeled patient-level
  cancer/normal and external-site imaging with experts; independent matched
  regimen and endpoint response cohort with sufficient outcomes/calibration;
  population/surveillance risk; formulation-specific experimental therapeutic
  PK/PD, biodistribution, safety and efficacy; full integrated secure staging
  and clinically relevant workflow (including site/ethical approvals).
  Not regulatory approval or clinical deployment.

## Reproduction
Use isolated Python 3.12 research environment:
```bash
pip install -r requirements-research.txt
python -m scripts.train_additional_response --download
python -m scripts.evaluate_response_transport --download
python -m scripts.train_perfect_response --download
# Author research archive; verify data usage rights first.
python -m scripts.train_endoscopy_research --download
pip install -r requirements-research-imaging-cpu.txt
python -m scripts.train_endoscopy_cnn --download
python -m unittest tests.test_additional_research_unittest tests.test_molecular_followup_unittest -v
cd frontend && npm ci && npm run build
```
Locked acquisitions fail on digest mismatch. EEC source archive and both image
weights are stored under ignored cache, not included in Docker build or public
Git. Models produce aggregate research evidence only; no patient-level clinical
inference in API.
