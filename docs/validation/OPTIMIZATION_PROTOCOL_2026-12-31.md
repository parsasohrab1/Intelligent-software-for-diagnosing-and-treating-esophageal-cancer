# Exploratory optimization of CCRT response and image robustness

Locked before these follow-up experiments. Prior reports have already exposed the
author test/temporal and image stress outcomes. Re-evaluation is exploratory, not a
fresh confirmatory holdout. No externally independent hospital/patient validation
or clinical release is claimed.

## CCRT RECIST response
Use the five pinned author tables and verified 70/24/11 split. Fit only on the 70
author training patients. For each outer stratified 5-fold split, fit independently
tuned, class-balanced logistic pipelines for clinical, GTV and CTV (inner four-fold
AUC, imputation, variance filter, standardization and supervised feature selection
within each fit). Evaluate the three components and equal-weight late fusion from
out-of-fold probabilities; pick highest source OOF AUC, ties by simpler model.
Determine operating threshold using source OOF balanced accuracy with ties by
higher minimum sensitivity/specificity then proximity to 0.5. Report OOF scores as
selection estimates, not unbiased estimates of the selected configuration.
Refit components only on all 70 training patients using the same inner search;
apply the frozen selection/threshold once to each previously used author holdout.
Report AUC/bootstrap CI, confusion, sensitivity, specificity, balanced accuracy,
Brier score and exploratory gates (AUC >= .75, sensitivity and specificity >= .70).
Never combine pCR and RECIST labels. Serialize private research artifact and verify
replay; never publish patient rows or weights.

## Multi-domain image robustness
Use EEC original train/val/test positives, GastroVision real normal esophagus,
and UGIAD official train&val/test normal versus esophageal neoplasm. EEC positives
and GastroVision normals cannot establish cancer-vs-healthy discrimination as
class is confounded with source. UGIAD patient linkage/histology is unavailable.
Use EEC original train and val for development; GastroVision deterministic
70/15/15 image split and UGIAD stratified 80/20 partition of author train&val.
Select and set threshold using only development validation: maximize minimum
of EEC positive sensitivity, GastroVision normal specificity, and UGIAD validation
sensitivity/specificity. Compare a balanced frozen RGB/texture classifier, a
contrast-normalized grayscale/gradient texture classifier, and a fixed random
forest on grayscale features. Equalize total sample weight across each of
UGIAD-normal, UGIAD-neoplasm, EEC-positive and GastroVision-normal strata. Use
only training data to fit scalers/estimators; do not refit after choosing threshold.
Check resized image hashes against all groups; fail on overlaps. Evaluate EEC
test positives and GastroVision holdout normals separately (no pooled ROC AUC);
UGIAD author test reports image-level metrics. Existing EEC frozen encoder was
trained on EEC images. Prior experiments used all GastroVision source images and
UGIAD test, so this is a reused exploratory evaluation, not blinded proof. A new
independent patient-level cohort such as authorized IPCL is still required.
