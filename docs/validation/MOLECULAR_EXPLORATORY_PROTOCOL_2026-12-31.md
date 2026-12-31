# Follow-up molecular evidence: exploratory protocol (2026-12-31)

Written before executing this follow-up, but after observing the previous
GSE45670 and GSE161533 results. It is not preregistered independent evidence.

* Preserve the original protocols, results and frozen threshold of 0.5.
* GSE161533: replay the frozen forest, assess patient-pair bootstrap uncertainty
  (2,000 paired cluster draws, seed 42), and report the proportion of the 28
  patient pairs with both tumour and normal classified correctly. No fitting.
* GSE45670: evaluate a single exploratory candidate (nested, balanced regularized
  logistic regression). Five original stratified outer folds, four stratified
  inner folds within each outer training set, ROC AUC for inner selection;
  SelectKBest k in [5, 10, 25, 50], C in [0.01, 0.1, 1], fixed threshold .5.
  Scaling and feature selection fitted only within training folds. Report full
  out-of-fold metrics and selections, even when worse than the original model.
* No clinical release, no individual predictions served, no treatment policy,
  no new independent response validation. No recalibration or candidate selection
  based on GSE161533. No additional patients or datasets are claimed for this run.
* Source snapshots must match the registered SHA-256. Do not publish source
  matrices or individual predictions. Public outputs are aggregate evidence.
