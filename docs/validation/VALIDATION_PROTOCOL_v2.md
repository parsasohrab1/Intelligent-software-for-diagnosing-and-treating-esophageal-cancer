# Validation Protocol v2 — Data-driven Cox Model (Pre-registered)

> **This document was written and committed before any model was trained or evaluated.**
> Context: v1 (rule-based `PrognosticScorer`) failed 5 of 7 criteria
> ([v1 report](REAL_DATA_VALIDATION_REPORT.md)). This protocol evaluates a **new model** with the **same thresholds** (no relaxation)
> and only one additional criterion (A8). After seeing the result, no part of this document changes;
> the run is performed **only once** and the result — PASS or FAIL — is recorded.

## 1. Model

**Ridge-penalised Cox proportional-hazards** (Breslow partial likelihood, L-BFGS optimization) with fixed, **pre-specified** baseline features
(there is no data-driven feature selection):

| Feature | Coding |
|---|---|
| `age` | years, standardized with the training mean/standard deviation |
| `male` | 1 if male |
| `t_ord` | T1–T4 → 1–4 (missing: training median) |
| `n_ord` | N0–N3 → 0–3 (missing: training median) |
| `m1` | 1 if M1 (missing: 0) |
| `eac` | 1 if adenocarcinoma (vs. SCC) |
| `tnm_missing` | 1 if any of T/N/M is missing |

* The ridge penalty λ is chosen from the grid `{0.1, 1, 10, 100}` with **repeated 5-fold CV (3 repetitions, seed=20260507) on the training data only** (maximum mean C-index).
* Predicted survival: `S(t|x) = exp(-H0(t)·exp(η))` with H0 the Breslow estimate on the training data, for t = 1, 3 and 5 years.
* **Risk groups:** tertile cut points of the *linear predictor* on the training data (Low/Intermediate/High); the same cut points are applied to the test data.

## 2. Validation design: Internal–External Leave-One-Cohort-Out (LOCO)

Three real cohorts (TCGA-ESCA, GSE53624, ICGC-ESCC; the same sources and inclusion criteria as v1). For each cohort h:
the model is trained on the other two cohorts (and λ with the internal CV of those two) and predicts on **h, which it has never seen**.
All the criteria are computed on these out-of-sample predictions. The final publishable model is fit on all three cohorts;
its performance estimate is the same LOCO results.

## 3. Acceptance criteria (thresholds = v1, plus A8)

The C-index/AUC are computed on the LOCO predictions and stratified per Amendment 2 of the v1 protocol.

| # | Criterion | Threshold |
|---|---|---|
| A1 | Pooled C-index (stratified) | ≥ 0.60 |
| A2 | Lower bound of the 95% CI (bootstrap 2000, seed=20260507) | > 0.50 |
| A3 | C-index in **each** held-out cohort | ≥ 0.55 |
| A4 | Pooled AUC(3 years) | ≥ 0.60 |
| A5 | Log-rank between the three risk groups (tertile) | p < 0.05 |
| A6 | Pooled |mean predicted S(1y) − observed KM| | ≤ 0.15 |
| A7 | Model C-index ≥ "age only" baseline | — |
| **A8** | Model C-index ≥ "AJCC stage only" baseline − 0.01 (the model must not be worse than the simplest clinical reference) | — |

3-year and 5-year calibration are reported as supplementary information (no threshold).

## 4. Secondary analyses (no threshold)

C-index by histology (EAC/ESCC), the complete-TNM subset, and the final model coefficients (hazard ratio with a bootstrap confidence interval).

## 5. Decision rule

* All of A1–A8 hold → the model counts as "retrospectively validated on real data" and is permitted for integration into the product (as the new `cox_v2` option).
* If any criterion is violated → FAIL is reported, the model is **not** activated in the product, and no validation claim is made.

## 6. Limitations

Retrospective and public; clinical features limited to the available baseline (no ECOG, treatment, or biomarkers); TCGA follow-up length is short; not a substitute for a prospective study or regulatory approval.

## Amendments

### Amendment 1 — 2026-10-07 (**after** the initial v2 run; reporting only)

After the single v2 run (all 8 criteria PASS), two changes were made **to reporting only**, with no change to the main analysis, thresholds, or model:

1. Display of 3-year calibration (which was already computed but not rendered).
2. Addition of an **exploratory post-hoc** analysis (labeled, not pre-registered): a paired bootstrap of the difference in C-index between the model and the "stage only" and "age only" references.

A re-run confirmed that all the main-analysis numbers (C-index, AUC, calibration, log-rank, verdict) are reproduced **bit-for-bit identically** (fixed seeds).
Post-hoc finding: ΔC vs. stage-only = +0.017 with a 95% CI that includes zero → superiority over AJCC staging has not been proven; criterion A8 measured only "not being worse".
