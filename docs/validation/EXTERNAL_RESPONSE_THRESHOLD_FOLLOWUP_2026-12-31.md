# Exploratory source-only sensitivity threshold follow-up

After observing the initial independently acquired GSE104958 transport result, use a source-only
five-fold stratified out-of-fold Random Forest (GSE45670) to select a threshold from 0.05–0.95
in steps of 0.05, maximizing source balanced accuracy subject to source sensitivity >= 0.70.
Ties prefer specificity, then higher threshold. Refit RF on all source cases; evaluate on the
same Oita cohort. Target labels are never used for fit or selection, but the Oita cohort has
already been evaluated in this study, so this is exploratory reuse, not independent confirmation.
Keep AUC, threshold sensitivity, specificity, accuracy, confusion, confidence intervals and
comparison with the locked 0.5 result. No clinical release even if exploratory gates pass.
