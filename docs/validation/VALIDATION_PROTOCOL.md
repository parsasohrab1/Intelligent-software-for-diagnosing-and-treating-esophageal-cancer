# Real-Data Validation Protocol (Pre-specified Validation Protocol)

> **This document was written and committed before any validation on real data was run.**
> The acceptance criteria have not been changed after seeing the results. Any future change must be recorded as a
> dated amendment at the end of this document, not by editing the main body.

## 1. Objective

To measure whether **`PrognosticScorer`** (the product's clinical prognostic score, `app/services/cds/prognostic_scorer.py`)
correctly ranks and calibrates overall survival (OS) in real esophageal cancer patients.

The model is **rule-based** (the weights are manual and it was not trained on any of the cohorts below); therefore
all the cohorts below count as "external validation" for it and there is no training data leakage.

## 2. Real cohorts

| ID | Source | n | Role | Access |
|---|---|---|---|---|
| `TCGA-ESCA` | NCI GDC API (`/cases`) | ~185 | Main cohort (EAC + ESCC, US/Europe/Asia) | Open (open-access clinical) |
| `GSE53624` | NCBI GEO series matrix | 119 | External 1 — ESCC, China | Open |
| `ICGC-ESCC` | cBioPortal `escc_icgc` | 88 | External 2 — ESCC, China (Nature 2014) | Open |

Clinical extraction is done exactly from the sources above with a snapshot/hash record (the GDC version is recorded in the report).

## 3. Endpoint

* **Primary:** overall survival (OS) from diagnosis to death; censored at the last follow-up.
* The model's input features are **baseline, pre-treatment** only (age, pathological TNM).
  Post-treatment variables (such as `disease_response`) are deliberately **not** given to the model (to prevent leakage).

## 4. Inclusion/exclusion criteria

* Inclusion: a patient with a primary diagnosis of esophageal/gastroesophageal-junction cancer and follow-up time > 0.
* Exclusion (with counts recorded in the report, CONSORT-style): invalid/zero/negative follow-up time; missing vital status.
* **No patient is excluded because of the model's result.** Patients with incomplete TNM are not excluded; the model is evaluated as it
  behaves in the product (default stage) and the "complete TNM" subgroup analysis is reported separately.

## 5. Evaluation metrics

1. **Discrimination:** Harrell's C-index with a 95% confidence interval from the bootstrap (2000 repetitions, fixed seed = 20260507).
2. **Time-dependent AUC** at 1 and 3 years (cumulative/dynamic, excluding those censored before t).
3. **Risk group separation:** Kaplan–Meier for the model's own "Favorable/Moderate/Poor" categories + the log-rank test.
4. **Calibration:** comparing the model's predicted 1-year and 3-year survival with the observed Kaplan–Meier
   (calibration-in-the-large) and a decile/tertile plot.
5. **Baselines for comparison:** (a) ordinal AJCC stage only, (b) age only, (c) random (permutation).

## 6. Pre-specified acceptance criteria

The model is accepted for the claim of **"validated on real data" (retrospective analytical validation)** only if
**all** the following conditions hold on the **pooled cohort**:

| # | Criterion | Threshold |
|---|---|---|
| A1 | C-index (pooled) | ≥ 0.60 |
| A2 | Lower bound of the 95% CI for the C-index | > 0.50 |
| A3 | C-index in **each** cohort separately | ≥ 0.55 (generalizability; no dependence on a single cohort) |
| A4 | Pooled AUC(3 years) | ≥ 0.60 |
| A5 | Log-rank test between the three risk groups | p < 0.05 |
| A6 | Absolute error of 1-year survival calibration (|prediction − KM|) — see Amendment 1 | ≤ 0.15 |
| A7 | Not worse than the "age only" baseline | Model C-index ≥ age C-index |

If any criterion is violated, the report must **explicitly record "FAIL"** and the product must not
claim validation on that basis; the result is used to improve the model and re-run the protocol (with new cohorts).

## 7. Inherent limitations of this protocol (declared from the outset)

* It is retrospective and on public data; it is not a substitute for a prospective clinical study or regulatory approval.
* TCGA staging is a mix of AJCC 6/7; GSE53624 and ICGC-ESCC are ESCC only.
* `RiskPredictor` (disease risk) cannot be validated with **patient-only** (case-only) data; it requires a
  case–control or population cohort, and this protocol makes no claim about it.
* Validation "in a relevant environment" (staging with real input through the full API) is assessed separately in `docs/TRL_ASSESSMENT.md`.

## Amendments

### Amendment 1 — 2026-10-07 (before any validation on the data was run)

While writing the code it became clear that `PrognosticScorer` outputs only **1-year and 5-year** survival (and the median), not 3-year.
Therefore criterion **A6** is changed from "3-year calibration" to **"1-year calibration based on the product's own output"**:

* A6 (amended): |mean predicted `1_year_survival_rate` of the model − observed Kaplan–Meier 1-year survival| ≤ 0.15 on the pooled cohort.
* 5-year calibration is reported for **information only** (short follow-up in some cohorts).
* None of the other thresholds changed. This amendment was recorded before any result was seen.

### Amendment 2 — 2026-10-07 (before any validation on the data was run)

The definition of the "pooled cohort" for the C-index and AUC is clarified: because the baseline hazard of the three cohorts is different,
comparing patients **between** cohorts is meaningless. Therefore the pooled value is computed with a **stratified C-index**:
only same-cohort pairs are compared, and the bootstrap also samples within each cohort.
The naive value (unstratified comparison across cohorts) is reported only as a sensitivity analysis. Thresholds are unchanged.
