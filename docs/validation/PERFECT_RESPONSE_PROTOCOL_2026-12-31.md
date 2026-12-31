# EAC PERFECT trial exploratory response evaluation
Recorded before fitting, after reading source metadata. Use uniquely linked
baseline-only specimens from GSE165252 (phase II neoadjuvant
chemoradiotherapy + atezolizumab). Reject duplicate baseline patient IDs,
count matrices with missing aliases, negative or nonfinite counts; exclude
unlabeled outcomes and all on-treatment/resection specimens. Join using GEO
sample description and normalized count columns; extra unlinked columns not used.
Use log1p normalized counts. Same nested logistic, fixed RF and dummy evaluation
as the additional response protocol; no model selection using held-out outcomes.
Distinct EAC histology and combined regimen; this is internal CV only, not a
recommendation of therapy or external ESCC pCR validation.
