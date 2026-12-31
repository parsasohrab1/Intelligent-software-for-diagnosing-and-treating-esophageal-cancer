# Dedicated UGIAD image classifier: exploratory development

After observing low external specificity of the segmentation model, build a dedicated
image-level normal/neoplasm classifier using only the original author's UGIAD esophagus
train&val CSV. Keep the author's test.csv fixed; exclude any exact resized-pixel duplicate
crossing the split (train/test overlap fails closed). UGIAD images already contributed to
prior aggregate external evaluation of a different frozen model, and patient IDs are absent:
this is exploratory within-cohort image validation, NOT independent patient validation.
Use frozen EEC U-Net encoder and lesion probability summaries, RGB + HSV quantiles and
spatial gradient histograms. Standardized class-balanced logistic regression, choose
regularization C from 0.01, .1, 1, 10 by stratified 5-fold CV in train&val only.
Compare fixed RF and prevalence dummy; no test-dependent hyperparameters. Use threshold
0.5, evaluate AUC/accuracy/sensitivity/specificity and uncertainty. No clinical release.

Pre-metric manifest audit: one author train&val neoplasm filename (EN_E_0223.png) is absent
from the archive; one actual neoplasm image (EN_E_0008.png) is not listed in either split.
Do not repair or guess the mapping. Exclude both, retaining 254 train&val and 65 test images.
