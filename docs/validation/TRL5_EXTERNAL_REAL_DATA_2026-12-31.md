# INEsCape — independently sourced endoscopy and pCR response research
Date: 2026-12-31. Parent: 4e11b91835e7fb04a413bc9a40cf11ac6ba75bfb.
Overall integrated product remains **TRL 4; clinical release disabled**.

## Data acquisition and provenance
- UGIAD, original author archive, 3425 real upper GI images from Macao Kiang Wu Hospital
  and Xiangyang Centre Hospital. DOI 10.1016/j.eswa.2025.127444; source
  https://github.com/allebasycin/FastUGI-Net. Primary external image labels 222 esophageal
  neoplasm and 98 normal esophagus; secondary junction 35 neoplasm and 96 normal.
  No patient or hospital-per-image IDs, histology-confirmed malignancy labels or segmentation masks.
- GastroVision original OSF archive https://osf.io/84e7f/ (Bærum Hospital and Karolinska
  University Hospital): 8000 images; 140 normal esophagus frames used as weak negative
  empty-mask supervision for separate source fine-tuning.
- GSE104958 https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE104958 and GPL21185
  original processed matrix and platform table. Oita University, pre-treatment
  biopsy before docetaxel/cisplatin/5-FU NAC, surgical pathological grade 3 pCR.
  46 source samples; 38 matched analytical tumour samples (9 pCR, 29 non-pCR);
  excluded 5 normal samples, 2 unlisted in author's enumerated 39 cases, and 1
  conflict between author case list and sample title. Published abstract reports 32
  cases, so the exact analytical cohort is conservatively based on GEO intersection.
- All four full files are hash-locked and locally placed in
  `data/real_world/cache/external/` (ignored; not committed). Exact URLs, hashes and
  sizes in external_sources.py and result JSON files.
- IPCL syn21636566 is preferable for histopathology-correlated patient video validation
  (114 patients, 45 normal, 69 abnormal, two referral centers in Taiwan; doi
  10.1007/s11548-020-02127-w). Synapse project/child metadata accessible,
  file endpoints returned HTTP 403 because anonymous accounts have read-only access.
  Authorized access required; no raw pixels retrieved.
- EndoVis Barrett challenge download returned 403, dataset not used. DowPK archive
  acquired but lacks aligned diagnosis labels, excluded. Unverified Kaggle mirror has
  unknown license and missing source description; cancelled download and excluded.

## Imaging
Frozen EEC U-Net and four-epoch fine-tuned U-Net (1081 EEC train positive frames
+ 140 GastroVision normal frames; 134 source validation; epoch 3 selected using
source Dice only) evaluated against entirely held-out UGIAD images.
Image-area alert threshold 5%, pixel threshold 0.35 fixed before evaluation.

| External group | Model | N | AUC | Sens | Spec | Acc |
|---|---|---:|---:|---:|---:|---:|
| Esophagus | Frozen | 320 | .6133 | 100% | 0% | 69.38% |
| Esophagus | Fine-tuned | 320 | .6171 | 98.65% | 6.12% | 70.31% |
| Junction | Frozen | 131 | .6746 | 100% | 0% | 26.72% |
| Junction | Fine-tuned | 131 | .6909 | 94.29% | 7.29% | 30.53% |

Source EEC test mean Dice 0.6350 -> 0.6495, IoU .4962 -> .5142, 138 previously
used positive frames. External image research gates fail (AUC and specificity);
sensitivity high due many false positives. No external mask metric, patient
diagnosis, or malignant histology claim.

### Dedicated UGIAD classifier
Because segmentation-area thresholding is unsuitable as cancer diagnosis, separately
developed class-balanced LR using frozen U-Net encoder and 587 engineered features;
author train&val split 254 (176 neoplasm), test split 65 (45 neoplasm, 20 normal).
One train CSV filename absent, one actual unlisted image; both excluded without guessing.
No resized exact pixel overlap. CV selects C=.01 on train only.
- LR: AUC .9956, accuracy 96.92%, sensitivity 95.56% (43/45), specificity 100%
  (20/20); fixed RF AUC .9889, accuracy 95.38%, sensitivity 95.56%, specificity 95%.
- Exploratory **internal image-level only**; patient grouping unavailable, whole
  UGIAD was previously evaluated by another model. Could reflect site/near-duplicate
  effects; not independent clinical confirmation.
- Separate transfer stress test, no weights or threshold modified: 104/138 EEC
  positive test frames detected (75.36%); only 2/140 GastroVision normal frames
  correctly identified (1.43% specificity). Different centers by class, no pooled
  performance claim. High internal score does NOT generalize. Original encoder trained
  on EEC and EEC test reused at study level. Dedicated classifier remains research only.

## Independent pathological response research
GSE45670 pre-CRT ESCC source (28 patients) -> GSE104958 pre-DCF Oita test
(38 patients) using 19,573 common gene symbols, per-specimen ranks, source-only
nested LR and fixed RF. Endpoint surgical pCR concept matches, treatment regimen
and platforms differ; not independent matched-regimen validation.
| Model | AUC | Sens | Spec | Acc |
|---|---:|---:|---:|---:|
| LR (source-only) | .6360 | 33.33% | 89.66% | 76.32% |
| RF (source-only) | .7701 | 33.33% | 93.10% | 78.95% |
| Prevalence baseline | .5000 | 0% | 100% | 76.32% |

RF AUC 95% stratified bootstrap CI .5632–.9464. Primary LR gate failed. Exploratory
source-only OOF threshold follow-up (same Oita test reused): 0.20 threshold, sensitivity
100%, specificity 6.90% and balanced accuracy 53.45%. Fails specificity criterion.
DCF-specific nested 5-fold internal OOF LR AUC .4866, sensitivity 44.44%, specificity
62.07%; fixed RF AUC .5287, sensitivity 11.11%, specificity 89.66%. Not a clinically
useful model despite reproducible training. No patient scores or treatment advice.

## Engineering integration
- New locked registry, five scripts, research protocols and evidence JSON, source-linked
  catalog, read-only `GET /api/v1/real-data/external-validation` fail-closed guards,
  and dashboard separate tables. No published raw images or learned image weights.
- Previous full CI dependency issue resolved but subsequently failed lint (9 F821
  undefined references). Corrected those actual references; unimplemented model
  explanation endpoints now return 501 instead of undefined model/feature errors.
  No bypassing lint, format, type or test gates.
- 80 focused regression tests passed (2 deprecation warnings), including locked GEO/image source verification and new API guards. Production frontend tsc/Vite build passed. Targeted CI-equivalent flake8 E9,F63,F7,F82 returned 0 findings locally. Full GitHub CI must still be verified on the new commit.
- Four new labelled-source and annotation files total 3,358,401,898 bytes. Private checkpoint includes Oita expression/platform and both newly trained image model weights; full imaging archives omitted from checkpoint because of size and rights. SHA-256 7dfab2e4caa8e9dca821482ceaef0e3185f740e2fd440cab4b57ab0799ff912b.
- Reproducible commands (Python 3.12 research environment, previously trained baseline
  private checkpoint required; run original trainer if absent):
```bash
pip install -r requirements-research.txt
python -m scripts.train_external_response --download
python -m scripts.tune_external_response_threshold --download
pip install -r requirements-research-imaging-cpu.txt
python -m scripts.train_external_endoscopy --download
python -m scripts.train_ugiad_classifier --download
python -m scripts.evaluate_ugiad_transfer
python -m unittest tests.test_external_research_unittest -v
cd frontend && npm ci && npm run build
```

## TRL blockers
Independent clinically relevant patient-level cancer-vs-non-cancer imaging with
histopathology and center IDs, representative normal and competing disease controls, matched
regimen response cohort and adequate calibration/estimates, relevant secure operational
validation and dedicated nanosystem PK/PD/safety/efficacy data remain necessary. Current
data support retrospective research and external feasibility testing only. **Do not claim
product TRL5 or regulatory approval.**
