# Real-data development checkpoint — CCRT radiomics and IPCL access

Date: 2026-12-31. Integrated product remains **TRL 4**. Research only; no patient-specific deployment or treatment recommendations.

## New real source and model development

Cheng et al. (2023), doi:10.1186/s12880-023-01089-0, supplied source feature tables at https://github.com/zyx-wu/Predict-CCRT-Response-in-ESCC. All five CSVs (4,598,613 bytes) downloaded and verified against pinned source commit `5ea6785fdacbc82032b9890d3702ce4581cc9376`, SHA-256 registry in `app/services/real_data/external_sources.py`. Data and locally generated joblib stay under the ignored `data/real_world/cache/external/ccrt-radiomics/`; commercial/redistribution terms unconfirmed. CT feature tables are not raw CT images. Data source covers 105 distinct ESCC patients (67 response, 38 non-response); two experienced radiation oncologists assessed post-treatment response according to RECIST. 1762 GTV and 1762 CTV features, 16 clinical columns; no patient identifiers or group label used as predictors. Original split: train 70 (47 response, 23 non-response), test 24 (16/8), temporal validation 11 (4/7).

Five candidate pipelines trained, with all fitting and feature selection inside source-training fivefold CV; holdouts never used for primary selection or original threshold. The 0.5-threshold primary model is clinical-only LR (train CV AUC .6978); results below show all prespecified comparison models. Holdouts belong to the same study, with a small later temporal cohort, not a second hospital.

| Model | Train CV AUC | Test AUC | Test accuracy | Test sensitivity | Test specificity | Temporal AUC | Temporal accuracy | Temporal sensitivity | Temporal specificity |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Clinical LR (primary) | .6978 | .6875 | 62.50% | 93.75% | 0% | .8929 | 72.73% | 100% | 57.14% |
| GTV LR | .6639 | .7031 | 66.67% | 93.75% | 12.50% | .7500 | 54.55% | 100% | 28.57% |
| CTV LR | .5172 | .6953 | 79.17% | 87.50% | 62.50% | .6071 | 63.64% | 75% | 57.14% |
| GTV + clinical LR | .6506 | .7031 | 66.67% | 93.75% | 12.50% | .7500 | 54.55% | 100% | 28.57% |
| GTV + clinical RF | .5694 | .7422 | 62.50% | 93.75% | 0% | .7500 | 72.73% | 100% | 57.14% |
| Prevalence baseline | — | .5000 | 66.67% | 100% | 0% | .5000 | 36.36% | 100% | 0% |

Primary AUC 95% stratified bootstrap CI: test .4531–.8906, temporal .5714–1.0000. Primary model gate fails in both holdouts; no claim that the best observed test comparator is a validated selected model. The same-cohort primary model is independent of previously studied molecular cohorts but has a different modality and endpoint. RECIST CR/PR vs SD/PD after radical CCRT is not pathological complete response after surgery; this does not close the matched-regimen pCR validation gate.

Exploratory source-only OOF threshold .512783 (post-hoc, same holdouts reused): test accuracy 70.83%, sensitivity 87.50%, specificity 37.50%; temporal accuracy 63.64%, sensitivity 75%, specificity 57.14%; AUC unchanged. No readiness gate claimed and no new independent confirmation. Model artifact private local replay verified. API exposes aggregate evidence at `GET /api/v1/real-data/ccrt-radiomics-validation`, dashboard labels RECIST and same-study holdouts explicitly, no patient inference.

## IPCL independent patient-level evaluation

Official Synapse project checked interactively. Public subset is 102 of 114 enrolled patients; 61,206 frames (25,524 normal, 35,682 abnormal). Twelve original test patients are withheld. Public files `train.tar.gz` syn21637122 and `val.tar.gz` syn21636896 have disabled download controls when signed out; official API denied anonymous file access. Authorized sign-in attempted but not completed. No frames acquired and no IPCL results claimed. `scripts/evaluate_ipcl_patient_validation.py` and the manifest-contract tests prepare frozen EEC/UGIAD model replay after authorized download and verified author patient grouping, not a real-data test yet. Abnormal IPCL is not automatically histology-confirmed invasive malignancy. See `IPCL_PATIENT_VALIDATION_PROTOCOL_2026-12-31.md`.

Other screened sources: GSE56106 acquired 75 post-resection DNA copy-number profiles (not pretreatment predictors; no matching surgical pCR labels in GEO metadata, excluded); GSE207526 prior acquisition lacks individual linked outcome labels. Controlled datasets HRA011110 (postoperative molecular samples, doi:10.1038/s41467-026-68371-x) and HRA003591/HRA007035 (neoadjuvant immunochemotherapy, doi:10.1038/s41467-024-52977-0) require specific approval and have different regimens. The CROSS Zenodo record 22858420 resolves to a description-only PDF; no verified usable individual data from that record, publication refers to Zenodo community, no download/model claim. No suitable public independent same-regimen pCR dataset has been established in this search.

## Reproduction

```
python -m scripts.train_ccrt_radiomics_response --download
python -m scripts.tune_ccrt_radiomics_response_threshold
python -m unittest tests.test_ccrt_radiomics_unittest tests.test_ipcl_manifest_unittest -v
# Requires authorized IPCL archives, verified manifest and private earlier model files:
python -m scripts.evaluate_ipcl_patient_validation
```

TRL5 still requires authorized patient-level imaging evaluation, independent hospital validation of same-modality RECIST or same-regimen pCR model with a clinically defensible prespecified operating point, nanosystem PK/PD and safety evidence, and integrated clinical workflow validation. Neither inflated image-level scores nor a high small temporal-cohort AUC warrants clinical release.

## Software validation

87 focused local regression tests passed (2 dependency deprecation warnings); frontend production build passed; lint check for syntax/undefined names returned zero. These are engineering checks, not clinical acceptance.
