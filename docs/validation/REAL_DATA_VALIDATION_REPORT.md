# Real-data validation report — `PrognosticScorer`

> Auto-generated: `2026-10-07T19:25:33+00:00` — protocol: [`VALIDATION_PROTOCOL.md`](VALIDATION_PROTOCOL.md) (commit `2107e90`). The numbers below come directly from running `scripts/run_real_data_validation.py`.

## Overall result: ❌ FAIL — at least one pre-specified criterion is not met

| Criterion | Description | Value | Result |
|---|---|---|---|
| A1 | pooled C-index >= 0.6 | 0.550 | ❌ |
| A2 | CI95 lower bound > 0.5 | 0.508 | ✅ |
| A3 | C-index >= 0.55 in EVERY cohort | TCGA-ESCA=0.556, GSE53624=0.552, ICGC-ESCC=0.529 | ❌ |
| A4 | pooled AUC(3y) >= 0.6 | 0.589 | ❌ |
| A5 | log-rank p < 0.05 | 0.4938 | ❌ |
| A6 | |pred - KM| 1-year survival <= 0.15 | 0.366 | ❌ |
| A7 | model C-index >= age-only baseline C-index | model=0.550, age_only=0.548 | ✅ |

## Data and Provenance

| Cohort | Source | Version/Release | SHA-256 (raw) |
|---|---|---|---|
| TCGA-ESCA | NCI GDC (TCGA-ESCA) | Data Release 46.0 - August 10, 2026 | `f24eeaa1b965f559…` |
| GSE53624 | NCBI GEO GSE53624 | n/a | `76d7c22f6109e092…` |
| ICGC-ESCC | cBioPortal escc_icgc (ICGC, Nature 2014) | n/a | `1f9fc02014ab7e27…` |

### Participant flow (CONSORT-style)

| Cohort | In source | Excluded: invalid time | Excluded: vital status missing | Eligible | Deaths |
|---|---|---|---|---|---|
| TCGA-ESCA | 185 | 1 | 0 | 184 | 76 |
| GSE53624 | 119 | 0 | 0 | 119 | 73 |
| ICGC-ESCC | 88 | 0 | 0 | 88 | 41 |

## Main analysis: pooled cohort (stratified)

n = **391**, deaths = **190**, median follow-up (reverse KM) = **40.6 months**

| Metric | Product model | AJCC stage only | Age only |
|---|---|---|---|
| C-index | **0.550** [0.508, 0.593] | 0.599 | 0.548 |

AUC(1y) = 0.545 (cases=77, controls=284) · AUC(3y) = 0.589 (cases=171, controls=104) · log-rank p = 0.4938 · number of distinct score values = 11
 · permutation p (C-index) = 0.0100


Calibration: 1-year KM survival = 0.793 vs. mean model prediction = 0.427 (|error| = 0.366) · 5-year (informational only): KM = 0.364, model = 0.285

| Model risk group | n | Deaths | KM 1-year survival | KM 3-year survival |
|---|---|---|---|---|
| Favorable | 118 | 50 | 0.793 | 0.527 |
| Moderate | 273 | 140 | 0.793 | 0.446 |

## Cohort: TCGA-ESCA

n = **184**, deaths = **76**, median follow-up (reverse KM) = **18.2 months**

| Metric | Product model | AJCC stage only | Age only |
|---|---|---|---|
| C-index | **0.556** [0.482, 0.629] | 0.603 | 0.543 |

AUC(1y) = 0.509 (cases=38, controls=117) · AUC(3y) = 0.739 (cases=68, controls=18) · log-rank p = 0.8643 · number of distinct score values = 11
 · permutation p (C-index) = 0.0659


Calibration: 1-year KM survival = 0.772 vs. mean model prediction = 0.478 (|error| = 0.294) · 5-year (informational only): KM = 0.197, model = 0.319

| Model risk group | n | Deaths | KM 1-year survival | KM 3-year survival |
|---|---|---|---|---|
| Favorable | 78 | 33 | 0.743 | 0.464 |
| Moderate | 106 | 43 | 0.793 | 0.389 |

## Cohort: GSE53624

n = **119**, deaths = **73**, median follow-up (reverse KM) = **62.9 months**

| Metric | Product model | AJCC stage only | Age only |
|---|---|---|---|
| C-index | **0.552** [0.486, 0.617] | 0.587 | 0.570 |

AUC(1y) = 0.613 (cases=26, controls=93) · AUC(3y) = 0.552 (cases=64, controls=55) · log-rank p = 0.5463 · number of distinct score values = 7
 · permutation p (C-index) = 0.0410


Calibration: 1-year KM survival = 0.782 vs. mean model prediction = 0.377 (|error| = 0.405) · 5-year (informational only): KM = 0.395, model = 0.252

| Model risk group | n | Deaths | KM 1-year survival | KM 3-year survival |
|---|---|---|---|---|
| Favorable | 21 | 12 | 0.857 | 0.524 |
| Moderate | 98 | 61 | 0.765 | 0.449 |

## Cohort: ICGC-ESCC

n = **88**, deaths = **41**, median follow-up (reverse KM) = **39.1 months**

| Metric | Product model | AJCC stage only | Age only |
|---|---|---|---|
| C-index | **0.529** [0.449, 0.609] | 0.615 | 0.509 |

AUC(1y) = 0.546 (cases=13, controls=74) · AUC(3y) = 0.545 (cases=39, controls=31) · log-rank p = 0.0815 · number of distinct score values = 6
 · permutation p (C-index) = 0.2388


Calibration: 1-year KM survival = 0.851 vs. mean model prediction = 0.387 (|error| = 0.464) · 5-year (informational only): KM = —, model = 0.259

| Model risk group | n | Deaths | KM 1-year survival | KM 3-year survival |
|---|---|---|---|---|
| Favorable | 19 | 5 | 0.895 | 0.713 |
| Moderate | 69 | 36 | 0.839 | 0.489 |

## Sensitivity analyses

* 'naive' C-index (unstratified comparison across cohorts): **0.551**
* Complete-TNM subset (n=351): C-index = **0.575** [0.532, 0.617]
* EAC histology (n=89): C-index = **0.542**, stage-only = 0.602, age-only = 0.478
* ESCC histology (n=302): C-index = **0.551**, stage-only = 0.598, age-only = 0.558

## Limitations

* Retrospective and on public data; not a substitute for a prospective study or regulatory approval.
* TCGA staging is a mix of different AJCC editions; GSE53624 and ICGC-ESCC are ESCC only; for GSE53624 M0 was assumed (only stages I–III reported).
* Time-dependent AUC is computed without IPCW weighting. The model score is discrete (it has few distinct values) and ties push the C-index toward 0.5.
* `RiskPredictor` (disease risk) cannot be validated with case-only data, and this report makes no claim about it.
