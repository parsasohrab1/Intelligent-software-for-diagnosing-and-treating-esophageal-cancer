"""Train research-only CCRT RECIST response models on author-fixed patient splits."""
import argparse
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, VarianceThreshold, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.services.real_data.additional_sources import digest, download_locked, provenance
from app.services.real_data.external_sources import CCRT_RADIOMICS, CCRT_RADIOMICS_CACHE, CCRT_RADIOMICS_COMMIT
from scripts.train_external_response import auc_interval
from scripts.train_molecular_research import DOCS, metrics, write_json

PROTOCOL = DOCS / "CCRT_RADIOMICS_PROTOCOL_2026-12-31.md"
CLINICAL = ["Sex", "Age", "BMI", "BSA", "HGB", "CA72-4", "CYFRA21-1", "SCC", "CEA", "CA19-9", "LL", "MDL", "Stage", "T", "N", "M"]
SPLITS = {"train": (70, 47), "test": (24, 16), "validation": (11, 4)}


def load_cohort(paths):
    def read(name):
        data = pd.read_csv(paths[name], dtype={"AD": str})
        if "AD" not in data or data.AD.isna().any() or data.AD.duplicated().any():
            raise ValueError(f"Invalid or duplicate patient keys in {name}")
        return data.set_index("AD")

    clinical = read("clinical.csv")
    if list(clinical.columns) != CLINICAL + ["group"] or set(clinical.group) != set(SPLITS):
        raise ValueError("Unexpected clinical schema or split")
    groups = clinical.pop("group")
    rois, labels = {}, None
    for roi in ("gtv", "ctv"):
        positive, negative = read(roi + "_response.csv"), read(roi + "_nonResponse.csv")
        if list(positive.columns) != list(negative.columns) or len(positive.columns) != 1762:
            raise ValueError("Unexpected radiomics schema")
        if set(positive.index) & set(negative.index):
            raise ValueError("Conflicting response labels")
        merged = pd.concat([positive, negative])
        if set(merged.index) != set(clinical.index):
            raise ValueError("Unmatched patient keys")
        y = pd.Series(0, index=clinical.index, dtype=int)
        y.loc[positive.index] = 1
        if labels is not None and not y.equals(labels):
            raise ValueError("ROI labels disagree")
        labels = y
        rois[roi] = merged.loc[clinical.index].add_prefix(roi + "__")
    for name, (n, pos) in SPLITS.items():
        mask = groups.eq(name)
        if (int(mask.sum()), int(labels[mask].sum())) != (n, pos):
            raise ValueError("Original split counts do not match paper")
    # Author categories encode ranges; rank the categories without inventing exact TNM stages.
    for key, mapping in {"T": {"T1-2": 1, "T3": 2, "T4": 3},
                         "N": {"N0": 0, "N1": 1, "N2-3": 2}, "M": {"M0": 0}}.items():
        if set(clinical[key]) - set(mapping):
            raise ValueError(f"Unknown clinical category: {key}")
        clinical[key] = clinical[key].map(mapping)
    clinical = clinical.astype(float)
    frames = {"clinical": clinical, **rois,
              "gtv_clinical": pd.concat([rois["gtv"], clinical], axis=1)}
    for name, frame in frames.items():
        if frame.columns.duplicated().any() or not np.isfinite(frame.to_numpy(dtype=float)).all():
            raise ValueError(f"Non-finite or duplicate features: {name}")
    return frames, labels, groups


def fit_search(x, y, radiomics, forest=False):
    estimator = (RandomForestClassifier(n_estimators=300, max_depth=5, min_samples_leaf=4,
                                        class_weight="balanced", random_state=42, n_jobs=1)
                 if forest else LogisticRegression(max_iter=3000, solver="liblinear", random_state=42))
    pipe = Pipeline([("impute", SimpleImputer(strategy="median")), ("variance", VarianceThreshold()),
                     ("scale", StandardScaler()), ("select", SelectKBest(f_classif)), ("model", estimator)])
    grid = {"select__k": [3, 5, 10, 20] if radiomics else ["all"]}
    if not forest:
        grid["model__C"] = [0.01, 0.1, 1, 10]
    return GridSearchCV(pipe, grid, scoring="roc_auc", cv=StratifiedKFold(5, shuffle=True, random_state=42),
                        n_jobs=1, refit=True, error_score="raise").fit(x, y)


def features(model, columns):
    pipe = model.best_estimator_
    after_variance = np.asarray(columns)[pipe.named_steps["variance"].get_support()]
    return after_variance[pipe.named_steps["select"].get_support()].tolist()


def run(cache, download=False):
    paths = {name: download_locked(name, cache, download=download, sources=CCRT_RADIOMICS)
             for name in CCRT_RADIOMICS}
    frames, labels, groups = load_cohort(paths)
    train = groups.eq("train")
    models = {}
    for name, frame_key, forest in (("clinical_lr", "clinical", False), ("gtv_lr", "gtv", False),
                                     ("ctv_lr", "ctv", False), ("gtv_clinical_lr", "gtv_clinical", False),
                                     ("gtv_clinical_rf", "gtv_clinical", True)):
        model = fit_search(frames[frame_key].loc[train], labels.loc[train], frame_key != "clinical", forest)
        models[name] = (frame_key, model)
    primary = max(models, key=lambda n: models[n][1].best_score_)
    summaries = {name: {"train_cv_auc": float(model.best_score_), "train_params": model.best_params_,
                         "input": frame_key, "selected_features": features(model, frames[frame_key].columns)}
                 for name, (frame_key, model) in models.items()}
    dummy = DummyClassifier(strategy="prior").fit(frames["clinical"].loc[train], labels.loc[train])
    results = {}
    for split in ("test", "validation"):
        mask = groups.eq(split)
        y = labels.loc[mask]
        results[split] = {}
        for name, (frame_key, model) in {**models, "prevalence": ("clinical", dummy)}.items():
            p = model.predict_proba(frames[frame_key].loc[mask])[:, 1]
            results[split][name] = {**metrics(y, p), "auc_ci95": auc_interval(y, p)}
    gates = {split: {key: results[split][primary][key] >= limit for key, limit in
                     (("roc_auc", .75), ("sensitivity", .70), ("specificity", .70))} for split in results}
    artifact = cache / "ccrt_radiomics_research_model.joblib"
    joblib.dump({"clinical_release": False, "primary": primary, "input": models[primary][0],
                 "feature_columns": list(frames[models[primary][0]].columns),
                 "pipeline": models[primary][1].best_estimator_, "threshold": .5}, artifact, compress=3)
    # Verify the private artifact replays the fitted model from exactly the same columns.
    saved = joblib.load(artifact)
    x = frames[saved["input"]].loc[groups.eq("test"), saved["feature_columns"]]
    if not np.allclose(saved["pipeline"].predict_proba(x), models[primary][1].predict_proba(x)):
        raise ValueError("Artifact replay failed")
    report = {"schema_version": 1, "clinical_release": False, "whole_product_trl": 4,
              "generated_at": datetime.now(timezone.utc).isoformat(), "protocol": PROTOCOL.name,
              "protocol_sha256": digest(PROTOCOL), "source_commit": CCRT_RADIOMICS_COMMIT,
              "publication_doi": "10.1186/s12880-023-01089-0", "patients": len(labels),
              "responders": int(labels.sum()), "source_independent_of_previous_molecular_cohorts": True,
              "site_independent_validation": False, "surgical_pcr": False, "raw_ct_available": False,
              "endpoint": "RECIST response CR/PR vs SD/PD after radical concurrent chemoradiotherapy",
              "splits": {s: {"n": n, "positive": pos, "negative": n-pos} for s, (n, pos) in SPLITS.items()},
              "candidate_selection": "train-only stratified five-fold AUC", "primary": primary, "threshold": .5,
              "training": summaries, "holdouts": results, "gates": gates,
              "all_gates_passed": all(all(g.values()) for g in gates.values()),
              "artifact": {"file": artifact.name, "sha256": digest(artifact), "private_local_only": True,
                           "replay_verified": True},
              "sources": [provenance(p, CCRT_RADIOMICS) for p in paths.values()],
              "limitations": ["Same-study author holdouts; independent hospital not demonstrated.",
                              "Temporal holdout is 11 patients, wide uncertainty.",
                              "CT feature tables only; no raw CT or segmentation reproduction.",
                              "Different endpoint and feature modality from surgical pCR model; not a pCR validation.",
                              "Research access; commercial permission not established. No clinical use."]}
    write_json(DOCS / "ccrt_radiomics_validation_2026-12-31.json", report)
    print("Primary:", primary, "CV AUC:", summaries[primary]["train_cv_auc"], flush=True)
    for split, vals in results.items():
        for name, val in vals.items():
            print(split, name, {k: round(val[k], 4) for k in ("roc_auc", "accuracy", "sensitivity", "specificity", "brier")}, flush=True)
    print("Gates:", gates, flush=True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=CCRT_RADIOMICS_CACHE)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    run(args.cache, args.download)
