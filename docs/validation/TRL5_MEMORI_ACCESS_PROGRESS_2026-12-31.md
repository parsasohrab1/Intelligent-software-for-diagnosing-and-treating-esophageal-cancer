# TRL5 evidence update — 2026-12-31

**Decision: research only, whole product TRL 4.** No clinical release, no
external-center imaging validation, and no independent same-endpoint treatment
response validation. This update adds a new, independent *source* of patient
data, not external validation of a previously trained model.

## Real-data acquisition and placement

All downloaded source data reside in the ignored local
`data/real_world/cache/external/` directory, with no source patient records,
patient-level predictions or serialized clinical models committed to Git.
Access and acquisition attempts are documented as of this date.

| Source | Observed access and placement | Permitted / appropriate evidence |
| --- | --- | --- |
| [IPCL](https://www.synapse.org/Synapse:syn21636566/wiki/601346) | Synapse authentication and authorized access still pending; no verified data/manifest downloaded | Study includes 114 patients; publicly described subset has 102 patients / 61,206 frames. Need authenticated data access, patient IDs, reference labels and center information; abnormal IPCL is not identical to invasive cancer. |
| [RARE25](https://rare25.grand-challenge.org/) | Official dataset page returned 403; membership/authorization required. [HF dataset](https://huggingface.co/datasets/TimJaspersTue/RARE25-train) unavailable without authorization. No images downloaded. | Confirm challenge membership, data-use terms, patient/site-level split and diagnostic target before analysis. Contact rare-challenge@tue.nl if required. |
| [MEMORI](https://doi.org/10.1038/s43018-025-00955-w) | Author repository clinical table, raw RNA count matrix and normalization script downloaded at pinned commit; checksums verified; see aggregate JSON. | EAC baseline RNA; separate PET and Becker response labels. Independent source, internal CV only. |
| [NEOCRTEC308](https://doi.org/10.17632/pgfwbwv8xw.1) | Official Mendeley metadata downloaded; released XLSX download returned 403 and archive download timed out. No clinical workbook. | 328 ESCC participants, multicenter randomized nCRT DP/NP; CC BY 4.0. Candidate for independent response analysis once official workbook and feature/outcome semantics are verified. |
| [Cologne FLOT proteomics](https://doi.org/10.5281/zenodo.17437245), [paper](https://doi.org/10.1002/ijc.70426) | Official metadata and proteomics workbook `eac_flot/ms_data.xlsx` (81,566,701 bytes) downloaded and MD5 matched. Separate `annotation.xlsx` clinical-response labels returned HTTP 429; not acquired. | EAC pretreatment proteomics, 85 reported patients, 22 major/complete responders. CC BY 4.0. Excluded from training without verified label and sample linkage. No outcome inferred from sample names. |

NEOCRTEC308 workbook expected SHA-256:
`3bdc8f2a482daa4bd9bdaf72a3289e4630f713763f35680ce7210a025bf87ea7`.
FLOT matrix SHA-256:
`090e4e615f0093e2e98b3a2a6f7ab7ba5cd26e93b46bd23b22f07f0a5d48ffe0`;
published MD5 `6b8fe2cf9217b5ae984dded35e22bd15`.
FLOT annotation expected MD5 `e8279fb5fa9bfad94de7fb165bbb2b31`.

MEMORI: source revision
[2020afe83937f7a83cb9afa6eeab88e86e466b20](https://github.com/meli3349/MEMORI_multiomics_data_analyses/tree/2020afe83937f7a83cb9afa6eeab88e86e466b20).
Download and train with `python -m scripts.train_memori_response --download`.
For a previously acquired verified cache omit `--download`. Raw source
data and serialized models remain local/private; source publication does
not establish authorization to redistribute source participant records.

## MEMORI research results

See [locked protocol](MEMORI_RESPONSE_PROTOCOL_2026-12-31.md) and
[aggregate results](memori_response_validation_2026-12-31.json).
93 samples, 27 patients; 34 baseline samples, seven excluded for low read
depth, three patient replicates aggregated, 24 eligible patients. Four-fold
outer patient CV and three-fold inner AUC tuning; all learned feature
selection, scaling and modeling confined to training folds. Fixed 0.5
threshold. No external holdout, no post-treatment feature leakage.
18.0 MB of pinned author data and code, 19,818 protein-coding genes.
One final LR and RF pair per endpoint persisted in two private joblib files;
numerical replay verified.

| Endpoint | Model | ROC AUC | Accuracy | Sensitivity | Specificity |
| --- | --- | ---: | ---: | ---: | ---: |
| PET response (16/24 positive) | LR primary | .641 | 62.5% | 75.0% | 37.5% |
| PET response | RF | .617 | 62.5% | 87.5% | 12.5% |
| Becker grade I (13/24 positive) | LR primary | .322 | 33.3% | 53.8% | 9.1% |
| Becker grade I | RF | .238 | 25.0% | 46.2% | 0.0% |

LR bootstrap AUC descriptive intervals: PET .391–.860; Becker .112–.552.
Batch-only LR AUC .598 PET, .668 Becker; batch confounding and small cohort
are important risks. Dummy-prior and batch controls in aggregate JSON.
No flipping predictions or selecting a threshold from these outcomes.
PET response is metabolic response after initial chemotherapy; Becker grade I
includes major regression after PET-adaptive treatment, not surgical pCR.
Results cannot be substituted for prior ESCC CCRT RECIST or pCR evidence.
Both primary endpoints fail the prespecified gates (AUC .75, sensitivity and
specificity .70); the gates are research screening targets, not certification.

## Product integration and next steps

- Read-only guarded endpoint `/api/v1/real-data/memori-response-validation`
  exposes aggregate research evidence. Fails closed on invalid scope/counts.
- Research evidence dashboard distinguishes PET, Becker and baselines and
  warns against clinical use. No patient inference route enabled.
- The dedicated CI contract verifies counts, source protocol, fail-closed
  behavior and real source replay where data are present.
- Obtain authorized IPCL and RARE25 data with patient-level annotations and
  verify intended label definition. Freeze weights and thresholds before
  prospectively declaring a genuinely independent test; report separate
  centers, sensitivity, specificity, AUC, uncertainty and failures.
- Obtain NEOCRTEC308 and FLOT clinical table by official download, confirm
  matching endpoints and pretreatment feature definitions; lock cohort and
  test without tuning using external labels. If only new modalities or
  regimens are available, treat as separate research models, not external
  validation of previous models. No pooling incompatible labels.
- Complete relevant-environment workflow and clinician-supervised evaluation,
  risk management and reproducibility review before asserting whole-product TRL5.
