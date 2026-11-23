# v2 validation report — data-driven Cox model (Leave-One-Cohort-Out)

> Auto-generated: `2026-10-07T19:35:02+00:00` — protocol: [`VALIDATION_PROTOCOL_v2.md`](VALIDATION_PROTOCOL_v2.md) (commit `7ec9a6b`). The numbers below come directly from running the validation script (`scripts/run_real_data_validation*.py`).

## Overall result: ✅ PASS — all pre-specified criteria are met

| Criterion | Description | Value | Result |
|---|---|---|---|
| A1 | pooled C-index >= 0.6 | 0.616 | ✅ |
| A2 | CI95 lower bound > 0.5 | 0.572 | ✅ |
| A3 | C-index >= 0.55 in EVERY cohort | TCGA-ESCA=0.633, GSE53624=0.588, ICGC-ESCC=0.633 | ✅ |
| A4 | pooled AUC(3y) >= 0.6 | 0.659 | ✅ |
| A5 | log-rank p < 0.05 | 0.0000 | ✅ |
| A6 | |pred - KM| 1-year survival <= 0.15 | 0.018 | ✅ |
| A7 | model C-index >= age-only baseline C-index | model=0.616, age_only=0.548 | ✅ |
| A8 | model C-index >= AJCC-stage-only baseline - 0.01 | model=0.616, stage_only=0.599 | ✅ |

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
| C-index | **0.616** [0.572, 0.659] | 0.599 | 0.548 |

AUC(1y) = 0.644 (cases=77, controls=284) · AUC(3y) = 0.659 (cases=171, controls=104) · log-rank p = 0.0000 · number of distinct score values = 325
 · permutation p (C-index) = 0.0010


Calibration: 1-year KM survival = 0.793 vs. mean model prediction = 0.811 (|error| = 0.018) · 3-year (informational): KM = 0.467, model = 0.483 · 5-year (informational only): KM = 0.364, model = 0.345

| Model risk group | n | Deaths | KM 1-year survival | KM 3-year survival |
|---|---|---|---|---|
| Low | 136 | 45 | 0.877 | 0.648 |
| Intermediate | 146 | 77 | 0.783 | 0.445 |
| High | 109 | 68 | 0.699 | 0.262 |

## Cohort: TCGA-ESCA

n = **184**, deaths = **76**, median follow-up (reverse KM) = **18.2 months**

| Metric | Product model | AJCC stage only | Age only |
|---|---|---|---|
| C-index | **0.633** [0.564, 0.699] | 0.603 | 0.543 |

AUC(1y) = 0.675 (cases=38, controls=117) · AUC(3y) = 0.685 (cases=68, controls=18) · log-rank p = 0.0015 · number of distinct score values = 147
 · permutation p (C-index) = 0.0010


Calibration: 1-year KM survival = 0.772 vs. mean model prediction = 0.812 (|error| = 0.040) · 3-year (informational): KM = 0.424, model = 0.489 · 5-year (informational only): KM = 0.197, model = 0.412

| Model risk group | n | Deaths | KM 1-year survival | KM 3-year survival |
|---|---|---|---|---|
| Low | 54 | 12 | 0.898 | 0.681 |
| Intermediate | 71 | 35 | 0.749 | 0.374 |
| High | 59 | 29 | 0.686 | 0.261 |

## Cohort: GSE53624

n = **119**, deaths = **73**, median follow-up (reverse KM) = **62.9 months**

| Metric | Product model | AJCC stage only | Age only |
|---|---|---|---|
| C-index | **0.588** [0.513, 0.656] | 0.587 | 0.570 |

AUC(1y) = 0.584 (cases=26, controls=93) · AUC(3y) = 0.635 (cases=64, controls=55) · log-rank p = 0.0644 · number of distinct score values = 105
 · permutation p (C-index) = 0.0050


Calibration: 1-year KM survival = 0.782 vs. mean model prediction = 0.804 (|error| = 0.023) · 3-year (informational): KM = 0.462, model = 0.462 · 5-year (informational only): KM = 0.395, model = 0.199

| Model risk group | n | Deaths | KM 1-year survival | KM 3-year survival |
|---|---|---|---|---|
| Low | 37 | 19 | 0.811 | 0.595 |
| Intermediate | 45 | 26 | 0.800 | 0.467 |
| High | 37 | 28 | 0.730 | 0.324 |

## Cohort: ICGC-ESCC

n = **88**, deaths = **41**, median follow-up (reverse KM) = **39.1 months**

| Metric | Product model | AJCC stage only | Age only |
|---|---|---|---|
| C-index | **0.633** [0.547, 0.725] | 0.615 | 0.509 |

AUC(1y) = 0.651 (cases=13, controls=74) · AUC(3y) = 0.699 (cases=39, controls=31) · log-rank p = 0.0006 · number of distinct score values = 73
 · permutation p (C-index) = 0.0040


Calibration: 1-year KM survival = 0.851 vs. mean model prediction = 0.817 (|error| = 0.034) · 3-year (informational): KM = 0.536, model = 0.501 · 5-year (informational only): KM = —, model = 0.400

| Model risk group | n | Deaths | KM 1-year survival | KM 3-year survival |
|---|---|---|---|---|
| Low | 45 | 14 | 0.910 | 0.676 |
| Intermediate | 30 | 16 | 0.833 | 0.509 |
| High | 13 | 11 | 0.692 | — |

## Sensitivity analyses

* 'naive' C-index (unstratified comparison across cohorts): **0.559**
* Complete-TNM subset (n=351): C-index = **0.616** [0.566, 0.664]
* EAC histology (n=89): C-index = **0.565**, stage-only = 0.602, age-only = 0.478
* ESCC histology (n=302): C-index = **0.617**, stage-only = 0.598, age-only = 0.558

## Limitations

* Retrospective and on public data; not a substitute for a prospective study or regulatory approval.
* TCGA staging is a mix of different AJCC editions; GSE53624 and ICGC-ESCC are ESCC only; for GSE53624 M0 was assumed (only stages I–III reported).
* Time-dependent AUC is computed without IPCW weighting. The model score is discrete (it has few distinct values) and ties push the C-index toward 0.5.
* `RiskPredictor` (disease risk) cannot be validated with case-only data, and this report makes no claim about it.

## LOCO details

| Held-out cohort | Trained on | n train | Selected λ |
|---|---|---|---|
| TCGA-ESCA | GSE53624 + ICGC-ESCC | 207 | 100.0 |
| GSE53624 | ICGC-ESCC + TCGA-ESCA | 272 | 1.0 |
| ICGC-ESCC | GSE53624 + TCGA-ESCA | 303 | 0.1 |

## Final model (fit on all three cohorts) — Hazard Ratio with bootstrap 95%

| Feature | HR | 95% CI |
|---|---|---|
| `age` (per 1 year) | 1.008 | [0.991, 1.021] |
| `male` | 1.091 | [0.727, 1.594] |
| `t_ord` | 1.155 | [0.971, 1.446] |
| `n_ord` | 1.480 | [1.244, 1.740] |
| `m1` | 3.653 | [1.859, 8.382] |
| `eac` | 1.137 | [0.779, 1.707] |
| `tnm_missing` | 1.661 | [0.989, 3.142] |
