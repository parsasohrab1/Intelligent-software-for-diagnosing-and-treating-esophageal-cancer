# MEMORI independent-source EAC response research
Study DOI 10.1038/s43018-025-00955-w. Author analysis repository commit
2020afe83937f7a83cb9afa6eeab88e86e466b20. A separate independent cohort
from all prior product cohorts, not an external validation of existing ESCC
CRT, pCR, CCRT RECIST or PERFECT atezolizumab classifiers.

Primary: pretreatment tumor biopsy (A) predicts PET-defined early metabolic
response (RE/NE; >=35% SUVmax reduction after initial platinum-containing
chemotherapy). Secondary: Becker major histologic regression grade I vs II/III
after PET-adapted therapy (not pCR; treatment varies by PET response).
No timepoint B/C, post-treatment data, clinical labels, batch, sample IDs
or patient IDs as model inputs. Raw count quality threshold 1.5 million
total reads as in author code; require exact sample linkage and consistent
patient labels. Use author PatientNumber (not sample or time-varying patient
alias). Convert per sample to log1p CPM, using all counted genes for library size;
retain protein-coding genes and average baseline replicate/region vectors
within patient. No data-dependent cohort-wide filtering, scaling or feature
selection. 4-fold stratified outer CV, all 24 distinct eligible patients tested
once; inner 3-fold stratified AUC tuning of top-k (5/10/25), L2 balanced LR
(C .01/.1/1) and balanced fixed random forest (k only). Dummy prior control.
Use fixed 0.5 cutoff throughout, report pooled OOF AUC and descriptive
bootstrap CI (not independent CV uncertainty), balanced accuracy, Brier,
sensitivity/specificity with denominators. Final model for each endpoint
trained on all source patients, private research checkpoint only; confirm
replay. Primary LR prespecified; RF comparator not selected using OOF test.
Diagnostic batch-only LR under same outer folds to quantify acquisition
confounding, not a clinical candidate. No new external site holdout; no
clinical release or treatment recommendations. Provisional gates .75 AUC,
.70 sensitivity and specificity, not sufficient to certify TRL5.
