# BRS – Business Requirements Specification (INEsCape)

Derived from the README, `docs/TRL_ASSESSMENT.md` and the abstract submitted for AIMed Global Forum 2027.

## 1. Business problem
Clinical AI for esophageal cancer is limited by scarce patient data, by tools that address a single task, and by the lack of an auditable record of what has really been validated. Clinicians need risk, prognosis and guideline-based treatment suggestions with explanations, and hospitals need security, audit and honesty about maturity.

## 2. Business objectives
| ID | Objective |
|----|-----------|
| BO-1 | Provide one open, modular platform for data preparation, machine learning and clinical decision support for esophageal cancer |
| BO-2 | Offer a prognostic score that has been validated on independent real-world cohorts and report its limits |
| BO-3 | Allow development and demonstration without patient data (synthetic cohorts) while keeping real-data evidence separate and labelled |
| BO-4 | Explain model outputs to clinicians (SHAP) and keep versions, drift and audit records |
| BO-5 | Protect data and access (authentication, roles, audit, de-identification) |
| BO-6 | State the maturity of every module (TRL) from reproducible evidence and block release of models that fail validation |

## 3. Stakeholders
Oncologists and surgeons (decision support), clinical researchers (data and models), hospital IT and security, ethics committees and regulators, patients (indirectly).

## 4. Scope
In scope: synthetic data, public-data ingestion, risk, prognosis and treatment-suggestion modules, imaging and surgical-planning components, explainability, monitoring, web interface, API. Out of scope: autonomous clinical decisions, regulatory approval as a medical device, real-time bedside monitoring.

## 5. Constraints and assumptions
- Real patient data of a hospital are not part of the repository; validation uses public cohorts only (TCGA-ESCA, GSE53624, ICGC-ESCC).
- Any clinical use needs local validation and recalibration, ethics approval and a regulatory pathway (IEC 62304, ISO 14971).
- A patent attorney must review before method details are published.

## 6. Success measures
Pooled C-index and per-cohort C-index of the prognostic score on held-out cohorts, one-year calibration error, share of modules with real-data validation, test coverage, number of security requirements met, and (later) agreement with clinicians in a silent-mode study.
