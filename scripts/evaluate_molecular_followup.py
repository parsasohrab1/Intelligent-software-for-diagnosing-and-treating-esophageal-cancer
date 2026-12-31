"""Exploratory treatment-response nested CV and frozen tissue paired bootstrap."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import sklearn
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.metrics import roc_auc_score

from app.services.real_data.molecular import (
    CACHE, acquire, parse_matrix, diagnosis_labels, response_labels, ranks,
    model_pipeline, replay_forest, sha256_file,
)
from scripts.train_molecular_research import DOCS, metrics, write_json

PROTOCOL = DOCS / "MOLECULAR_EXPLORATORY_PROTOCOL_2026-12-31.md"


def paired_bootstrap(labels, scores, groups, n_boot=2000, seed=42):
    labels, scores, groups = map(np.asarray, (labels, scores, groups))
    if len(labels) != len(scores) or len(labels) != len(groups):
        raise ValueError("Mismatched observations")
    pairs = [np.flatnonzero(groups == g) for g in np.unique(groups)]
    if not pairs or any(len(ix) != 2 or set(labels[ix]) != {0, 1} for ix in pairs):
        raise ValueError("Each patient must have one tumour and one normal")
    rng = np.random.default_rng(seed)
    preds = scores >= .5
    samples = []
    for _ in range(n_boot):
        ix = np.concatenate([pairs[k] for k in rng.integers(len(pairs), size=len(pairs))])
        y, p, d = labels[ix], scores[ix], preds[ix]
        samples.append([roc_auc_score(y, p), np.mean(y == d),
                        np.mean(d[y == 1]), np.mean(~d[y == 0])])
    ci = np.quantile(samples, [.025, .975], axis=0).T
    return {
        "n_patient_pairs": len(pairs), "n_bootstrap": n_boot, "seed": seed,
        "both_specimens_correct": int(sum(bool(np.all(preds[ix] == labels[ix])) for ix in pairs)),
        "ci95": dict(zip(["roc_auc", "accuracy", "sensitivity", "specificity"], ci.tolist())),
    }


def nested_cv(x, y):
    outer = StratifiedKFold(5, shuffle=True, random_state=42)
    scores = np.full(len(y), np.nan)
    chosen = []
    for fold, (train, test) in enumerate(outer.split(x, y), 1):
        inner = StratifiedKFold(4, shuffle=True, random_state=42)
        fit = GridSearchCV(model_pipeline("logistic"),
                           {"select__k": [5, 10, 25, 50], "classifier__C": [.01, .1, 1.]},
                           cv=inner, scoring="roc_auc", n_jobs=1, error_score="raise")
        fit.fit(x[train], y.iloc[train])
        scores[test] = fit.predict_proba(x[test])[:, 1]
        chosen.append({"fold": fold, "n_train": len(train), "n_test": len(test),
                       "params": fit.best_params_, "inner_auc": float(fit.best_score_)})
    if not np.isfinite(scores).all():
        raise ValueError("Incomplete nested CV")
    return metrics(y, scores), chosen


def run(cache, download=False):
    biopsy = parse_matrix("GSE45670", acquire("GSE45670", cache, download=download))
    y = response_labels(biopsy)
    x = ranks(biopsy.x.loc[y.index], sorted(biopsy.x.columns))
    nested, choices = nested_cv(x, y)
    tissue = parse_matrix("GSE161533", acquire("GSE161533", cache, download=download))
    y_t = diagnosis_labels(tissue)
    grouping = tissue.meta.loc[y_t.index, "title"].str.extract(r"patient (\d+)$", expand=False)
    if grouping.isna().any():
        raise ValueError("Incomplete patient grouping")
    evidence = json.loads((DOCS / "molecular_forest_confirmation.json").read_text())
    artifact_path = DOCS / evidence["model"]["file"]
    if sha256_file(artifact_path) != evidence["model"]["sha256"]:
        raise ValueError("Forest changed")
    artifact = json.loads(artifact_path.read_text())
    score = replay_forest(artifact, tissue.x.loc[y_t.index])
    replay = metrics(y_t, score)
    if replay["confusion"] != evidence["metrics"]["confusion"]:
        raise ValueError("Frozen result failed replay")
    report = {
        "schema_version": 1, "clinical_release": False, "whole_product_trl": 4,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "protocol": PROTOCOL.name, "protocol_sha256": sha256_file(PROTOCOL),
        "sklearn_version": sklearn.__version__, "data": [biopsy.provenance, tissue.provenance],
        "tissue_paired_uncertainty": paired_bootstrap(y_t, score, grouping),
        "response_nested_cv": {"cohort": "GSE45670", "external_validation": False,
                               "metrics": nested, "folds": choices},
        "limitations": ["Post-hoc exploratory study, same data as prior work.",
                        "No independent clinical response validation; no candidate release."],
    }
    write_json(DOCS / "molecular_followup_2026-12-31.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=CACHE)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    run(args.cache, args.download)
