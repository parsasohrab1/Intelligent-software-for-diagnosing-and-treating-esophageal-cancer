# Exploratory compact U-Net follow-up
Written after the RF baseline test result, before CNN fitting. The same original EEC
split (train/val/test), RGB 64x64 conversion, binary expert masks and exact-pixel
duplicate exclusion are retained. The test cohort is no longer untouched at the
study level; this is an exploratory comparison, not independent confirmation.
Train a compact two-level U-Net (8/16/32 channels), AdamW, learning rate .001,
batch 32, 12 epochs, fixed seed 42, random horizontal flip in training only,
BCE + soft Dice loss. Choose one checkpoint and threshold (0.35,0.5,0.65) based
solely on validation mean Dice. No test-driven tuning. Test once using selected
checkpoint, report all test metrics and model replay verification. No diagnosis
of cancer absence, patient-level sensitivity, clinical release, or claimed TRL5.
