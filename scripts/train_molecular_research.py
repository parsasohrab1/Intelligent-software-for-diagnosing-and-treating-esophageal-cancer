"""Run locked molecular protocol against the real, cached GEO matrices."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.metrics import (accuracy_score, average_precision_score, balanced_accuracy_score,
    brier_score_loss, confusion_matrix, roc_auc_score)
from sklearn.model_selection import StratifiedKFold

from app.services.real_data.molecular import (
    ACCESSIONS, CACHE, ROOT, acquire, parse_matrix, diagnosis_labels, response_labels,
    ranks, model_pipeline, export_logistic, replay_logistic, sha256_file)

METHODS = ("dummy", "logistic", "random_forest")
DOCS = ROOT / "docs" / "validation"
PROTOCOL = DOCS / "MOLECULAR_RESEARCH_PROTOCOL_2026-12-30.md"


def wilson(success: int, n: int) -> list[float]:
    z = 1.959963984540054
    p = success / n
    den = 1 + z*z/n
    mid = (p + z*z/(2*n))/den
    half = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/den
    return [float(max(0, mid-half)), float(min(1, mid+half))]


def metrics(y, p):
    pred = np.asarray(p) >= 0.5
    tn, fp, fn, tp = [int(v) for v in confusion_matrix(y, pred, labels=[0, 1]).ravel()]
    return {"n": len(y), "positive": tp+fn, "negative": tn+fp,
            "confusion": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
            "roc_auc": float(roc_auc_score(y, p)),
            "average_precision": float(average_precision_score(y, p)),
            "accuracy": float(accuracy_score(y, pred)),
            "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
            "sensitivity": tp/(tp+fn), "sensitivity_ci95": wilson(tp, tp+fn),
            "specificity": tn/(tn+fp), "specificity_ci95": wilson(tn, tn+fp),
            "brier": float(brier_score_loss(y, p))}


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def run(cache: Path, download: bool):
    cohorts = {a: parse_matrix(a, acquire(a, cache, download=download)) for a in ACCESSIONS}
    labels = {a: diagnosis_labels(c) for a,c in cohorts.items()}
    train = ["GSE20347", "GSE45670"]
    test = "GSE26886"
    probes = sorted(set(cohorts[train[0]].x.columns) & set(cohorts[train[1]].x.columns))
    if len(probes) < 1000:
        raise RuntimeError("Insufficient common probes")
    # The test cohort does not define the feature universe or influence fit/threshold.
    train_raw = pd.concat([cohorts[a].x.loc[labels[a].index, probes] for a in train])
    ytrain = pd.concat([labels[a] for a in train])
    test_raw = cohorts[test].x.loc[labels[test].index]
    ytest = labels[test]
    if set(ytrain.index) & set(ytest.index) or ytrain.index.has_duplicates:
        raise RuntimeError("Sample overlap")
    xtrain, xtest = ranks(train_raw, probes), ranks(test_raw, probes)
    dm, artifacts = {}, {}
    for name in METHODS:
        model = model_pipeline(name).fit(xtrain, ytrain)
        score = model.predict_proba(xtest)[:, 1]
        dm[name] = metrics(ytest, score)
        if name == "logistic":
            artifacts["tissue"] = export_logistic(model, probes, "ESCC tissue vs squamous non-tumour")
            assert np.allclose(replay_logistic(artifacts["tissue"], test_raw), score, atol=1e-12)

    response = cohorts["GSE45670"]
    yr = response_labels(response)
    raw = response.x.loc[yr.index]
    response_probes = sorted(raw.columns)
    xr = ranks(raw, response_probes)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    splits = list(skf.split(xr, yr))
    rm = {}
    for name in METHODS:
        oof = np.full(len(yr), np.nan)
        for tr, te in splits:
            assert not set(tr) & set(te)
            model = model_pipeline(name).fit(xr[tr], yr.iloc[tr])
            oof[te] = model.predict_proba(xr[te])[:, 1]
        if not np.isfinite(oof).all():
            raise RuntimeError("Incomplete OOF prediction")
        rm[name] = metrics(yr, oof)
    response_final = model_pipeline("logistic").fit(xr, yr)
    artifacts["crt_response"] = export_logistic(response_final, response_probes,
                                              "GSE45670 regimen-specific pCR research")
    assert np.allclose(replay_logistic(artifacts["crt_response"], raw),
                       response_final.predict_proba(xr)[:, 1], atol=1e-12)
    model_files = {}
    for name, artifact in artifacts.items():
        path = DOCS / f"molecular_{name}_research_model.json"
        write_json(path, artifact)
        model_files[name] = {"file": path.name, "sha256": sha256_file(path),
                             "clinical_release": False}
    primary = dm["logistic"]
    checks = {k: primary[k] >= .8 for k in ("sensitivity", "specificity", "roc_auc")}
    results = {
        "schema_version": 1, "protocol": PROTOCOL.name, "protocol_sha256": sha256_file(PROTOCOL),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "versions": {"numpy": np.__version__, "pandas": pd.__version__, "scipy": scipy.__version__,
                      "scikit_learn": sklearn.__version__},
        "data": [c.provenance for c in cohorts.values()],
        "models": model_files, "clinical_release": False, "whole_product_trl": 4,
        "diagnosis": {"task": "ESCC tissue vs squamous non-tumour", "training_cohorts": train,
                      "external_cohort": test, "training_samples": len(ytrain),
                      "training_positive": int(ytrain.sum()), "external_samples": len(ytest),
                      "excluded_external_barrett_eac": len(cohorts[test].x)-len(ytest),
                      "common_probes": len(probes), "models": dm,
                      "research_gate": checks, "all_checks_passed": all(checks.values())},
        "crt_response": {"task": "pCR vs non-pCR", "cohort": "GSE45670",
                         "validation": "5-fold stratified OOF; no independent cohort",
                         "excluded_normal": len(response.x)-len(yr), "probes": len(response_probes),
                         "models": rm, "external_validation": False},
        "limitations": [
            "Research only. No population incidence risk, imaging diagnosis or treatment advice.",
            "Processed expression differs by platform and cohort; tissue procurement may confound.",
            "Small external ESCC test; unknown cross-study participant overlap.",
            "pCR results are small single-cohort CV only; no external treatment response validation.",
            "No prospective local clinical workflow validation or regulatory approval."],
    }
    # Reproduction keys contain GEO public sample IDs, no direct patient information.
    split_manifest = {"diagnosis_train": list(ytrain.index), "diagnosis_external": list(ytest.index),
                      "response_folds": [{"train": list(yr.index[tr]), "test": list(yr.index[te])}
                                         for tr,te in splits]}
    write_json(DOCS / "molecular_split_manifest.json", split_manifest)
    results["split_manifest_sha256"] = sha256_file(DOCS / "molecular_split_manifest.json")
    write_json(DOCS / "molecular_validation_results.json", results)
    print(json.dumps(results, indent=2))
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=CACHE)
    p.add_argument("--download", action="store_true")
    args = p.parse_args()
    run(args.cache, args.download)
