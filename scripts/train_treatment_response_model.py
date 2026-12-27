"""Train a research-only treatment-response model using pretreatment variables only."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, confusion_matrix, f1_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

REQUIRED = {"patient_key", "source_id", "split", "treatment_regimen", "response_label"}
VALID_SPLITS = {"train", "validation", "external_test"}
FORBIDDEN = {"patient_id", "patient_name", "mrn", "medical_record_number", "dob", "date_of_birth", "accession_number", "national_id"}

def validate_cohort(frame: pd.DataFrame):
    errors = []
    missing = sorted(REQUIRED - set(frame.columns))
    if missing: return [f"missing columns: {', '.join(missing)}"]
    if frame.empty: return ["cohort is empty"]
    if FORBIDDEN.intersection(str(c).lower() for c in frame.columns):
        errors.append("direct patient identifier columns are forbidden")
    if frame[list(REQUIRED)].isnull().any().any(): errors.append("required cohort fields contain null values")
    if not set(frame.split.astype(str)).issubset(VALID_SPLITS): errors.append(f"split must be one of {sorted(VALID_SPLITS)}")
    if frame.duplicated(["source_id", "patient_key"]).any(): errors.append("multiple rows per patient/source are not allowed")
    if frame.groupby("patient_key").split.nunique().max() > 1: errors.append("patient leakage: a patient appears in multiple splits")
    dev_sources = set(frame[frame.split != "external_test"].source_id)
    ext_sources = set(frame[frame.split == "external_test"].source_id)
    if not ext_sources or not dev_sources: errors.append("development and external_test sources are both required")
    if dev_sources.intersection(ext_sources): errors.append("external_test source must be independent of development sources")
    if not set(frame.response_label.dropna().unique()).issubset({0, 1, False, True}):
        errors.append("response_label must be binary 0/1 with a prespecified clinical definition")
    return errors

def evaluate(model, frame, feature_columns):
    y = frame.response_label.astype(int)
    probabilities = model.predict_proba(frame[feature_columns])[:, 1]
    predictions = (probabilities >= 0.5).astype(int)
    return {"n_patients": int(len(frame)), "positive_outcomes": int(y.sum()),
            "roc_auc": float(roc_auc_score(y, probabilities)) if y.nunique() == 2 else None,
            "brier_score": float(brier_score_loss(y, probabilities)),
            "accuracy_at_0_5": float(accuracy_score(y, predictions)),
            "macro_f1_at_0_5": float(f1_score(y, predictions, average="macro", zero_division=0)),
            "confusion_matrix_at_0_5": confusion_matrix(y, predictions, labels=[0, 1]).tolist()}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    frame = pd.read_csv(args.cohort)
    errors = validate_cohort(frame)
    if errors:
        print(json.dumps({"status": "BLOCKED", "errors": errors}, indent=2))
        return 2
    features = ["treatment_regimen"] + sorted(c for c in frame.columns if c.startswith("baseline_"))
    if not any(c.startswith("baseline_") for c in features):
        print(json.dumps({"status": "BLOCKED", "reason": "at least one pretreatment baseline_* feature is required"}))
        return 2
    train, val, external = (frame[frame.split == s] for s in ("train", "validation", "external_test"))
    if min(len(train), len(val), len(external)) < 10:
        print(json.dumps({"status": "BLOCKED", "reason": "at least 10 patients are required in each partition"}))
        return 2
    if train.response_label.nunique() != 2 or external.response_label.nunique() != 2:
        print(json.dumps({"status": "BLOCKED", "reason": "train and external-test partitions must each contain both outcome classes"}))
        return 2
    numeric = [c for c in features if c.startswith("baseline_")]
    preprocess = ColumnTransformer([
        ("numeric", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric),
        ("categorical", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore"))]), ["treatment_regimen"]),
    ])
    model = Pipeline([("preprocess", preprocess), ("classifier", LogisticRegression(max_iter=2000, class_weight="balanced"))])
    model.fit(train[features], train.response_label.astype(int))
    metrics = {"product": "INEsCape", "model_type": "research_only_treatment_response_logistic_regression",
               "endpoint_definition": "Must be specified and adjudicated in source documentation; response_label alone is not a clinical definition.",
               "feature_columns": features, "validation": evaluate(model, val, features) if val.response_label.nunique() == 2 else {"n_patients": int(len(val)), "roc_auc": None},
               "external_test": evaluate(model, external, features),
               "development_sources": sorted(train.source_id.astype(str).unique().tolist()),
               "external_test_sources": sorted(external.source_id.astype(str).unique().tolist()),
               "clinical_release_eligible": False,
               "warning": "Retrospective research model only. No causal treatment-effect claim, treatment recommendation, or prospective clinical validation."}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, args.output_dir / "treatment_response_research_model.joblib")
    (args.output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps({"status": "RESEARCH_TRAINING_COMPLETE", "metrics": str(args.output_dir / "metrics.json"), "clinical_release_eligible": False}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
