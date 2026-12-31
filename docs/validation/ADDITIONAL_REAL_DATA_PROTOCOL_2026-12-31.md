# Additional real-data research protocol — 2026-12-31

This protocol is written after examining public cohort metadata and the previously
reported GSE45670 results, but before fitting the additional datasets.
It is exploratory and does not establish clinical use, independent validation
of a common endpoint, or a whole-product TRL change.

## Response models
- GSE199630: 28 pretreatment ESCC tumour biopsies, source-reported good/poor
  CCRT response, processed CPM matrix. Join the GEO sample title's tumour ID to
  CPM column names exactly, reject duplicates, missing/nonfinite/negative values;
  median aggregate duplicate unambiguous gene symbols. Transform log1p CPM.
- GSE43519: 42 blood samples from 21 patients, one pre- and post-CRT specimen
  per patient. Confirm outcome and pairing; use ONLY untreated/pre-CRT samples
  (one per patient). Outcome complete vs non-complete pathological response.
  Use processed expression values without any joint refitting.
- Assess these as distinct tasks: different assays, sample types, treatment and
  outcome definitions prohibit pooling or claiming external validation of the
  previous surgical pCR classifier. GSE207526 is EAC; no response labels in its
  series matrix. Acquire its expression matrix separately; do not infer outcomes.
- Fixed outer stratified 5-fold CV (or 4 folds if minority < 5; require at least
  four), inner stratified 3-fold CV on each outer train for LR selection. Pipeline
  uses train-only variance filtering, univariate feature selection (k = 5,10,25),
  scaling, balanced regularized logistic regression (C = 0.01,0.1,1). Fixed
  classifier threshold 0.5. Compare with prior dummy and fixed balanced RF
  (25 features, 200 trees, leaf minimum 2). Report all OOF metrics, confusion,
  Wilson intervals; no test-time feature selection or threshold tuning.
- Optional cross-platform transfer: map GSE45670 GPL570 probes via GEO platform
  annotation to unique gene symbols, median across probes, intersect with
  GSE199630 gene identifiers (common feature universe without labels), within
  sample rank normalization. Fit source pCR LR only, frozen evaluation on new
  response cohort. This is transport/endpoint-shift exploratory, not independent
  pCR validation, regardless of performance.
- Retain results and model coefficients only as research evidence. Never serve
  patient scores or publish raw individual-level data, IDs or predictions.

## Endoscopic imaging
EEC-2022 (Li et al., IEEE TIP 2024): use the original author-supplied train/val/test
splits, check patient-level non-overlap using source naming convention.
Use actual masks for lesion-localization task on positive EEC images only. Do
not create a cancer/normal classifier from non-EEC images without patient mapping
(the authors say non-EEC images can be from the same cancer patients).
Use reduced-resolution colour/texture baseline trained on train only,
select threshold/model on validation only, freeze and evaluate on independent
held-out test. Report per-image Dice/IoU and pixel-level sensitivity/specificity
with counts; explicitly state limitations of downsampling, source-specific
images, no diagnostic sensitivity on unselected patient population, and lack
of external-site validation. Author states MIT for test archive; full archive
shared for research, commercial permission must be clarified before use.
No raw images or learned patient-specific data published.
