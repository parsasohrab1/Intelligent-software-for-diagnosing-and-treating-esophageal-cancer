# Exploratory transfer stress test after dedicated UGIAD development

Evaluate the frozen UGIAD-trained logistic classifier and original frozen EEC encoder
without changing weights or thresholds. Test the 138 original EEC positive held-out frames
and the 140 GastroVision normal-esophagus frames separately. The encoder was trained on
EEC source train only; EEC test has been used in previous study-level evaluation, hence
not an independent confirmation. GastroVision normal images were used in fine-tuning
the separate U-Net model, NOT the original frozen encoder or UGIAD classifier.
Source of positive and negative classes differs, so report positive-frame sensitivity
and normal-frame specificity separately; no pooled ROC AUC, accuracy or clinical claims.
Patient-level independence and histologic confirmation not available.
