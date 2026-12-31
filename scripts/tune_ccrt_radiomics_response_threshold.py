"""Post-hoc source-only threshold exploration; reused same-study holdouts."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from app.services.real_data.additional_sources import digest, download_locked
from app.services.real_data.external_sources import CCRT_RADIOMICS, CCRT_RADIOMICS_CACHE
from scripts.train_ccrt_radiomics_response import load_cohort
from scripts.train_external_response import auc_interval
from scripts.train_molecular_research import DOCS, metrics, write_json

PROTOCOL = DOCS / "CCRT_RADIOMICS_THRESHOLD_FOLLOWUP_2026-12-31.md"


def choose_threshold(y, p):
    y, p = np.asarray(y), np.asarray(p)
    if len(y) != len(p) or set(y) != {0, 1} or not np.isfinite(p).all():
        raise ValueError("Invalid training OOF predictions")
    candidates = np.unique(np.r_[p, .5])
    def key(t):
        pred = p >= t
        sens, spec = pred[y == 1].mean(), (~pred[y == 0]).mean()
        return min(sens, spec), (sens+spec)/2, t
    return float(max(candidates, key=key))


def at_threshold(y, p, threshold):
    # Keep discrimination and calibration metrics from the actual probabilities.
    result = metrics(y, p)
    binary = metrics(y, (p >= threshold).astype(float))
    for key in ("confusion", "accuracy", "balanced_accuracy", "sensitivity", "specificity",
                "sensitivity_ci95", "specificity_ci95"):
        result[key] = binary[key]
    result["auc_ci95"] = auc_interval(y, p)
    return result


def run(cache):
    original = json.loads((DOCS / "ccrt_radiomics_validation_2026-12-31.json").read_text())
    artifact = cache / original["artifact"]["file"]
    if not artifact.is_file() or digest(artifact) != original["artifact"]["sha256"]:
        raise ValueError("Frozen local artifact absent or mismatched; run original experiment first")
    saved = joblib.load(artifact)  # Only the locally generated hash-verified artifact.
    if saved["clinical_release"] is not False or saved["primary"] != original["primary"]:
        raise ValueError("Artifact scope mismatch")
    paths = {n: download_locked(n, cache, sources=CCRT_RADIOMICS) for n in CCRT_RADIOMICS}
    frames, labels, groups = load_cohort(paths)
    x = frames[saved["input"]].loc[:, saved["feature_columns"]]
    train = groups.eq("train")
    model = saved["pipeline"]
    p = cross_val_predict(clone(model), x.loc[train], labels.loc[train], method="predict_proba",
                          cv=StratifiedKFold(5, shuffle=True, random_state=42), n_jobs=1)[:, 1]
    t = choose_threshold(labels.loc[train], p)
    result = {"schema_version": 1, "clinical_release": False, "whole_product_trl": 4,
              "generated_at": datetime.now(timezone.utc).isoformat(), "protocol": PROTOCOL.name,
              "protocol_sha256": digest(PROTOCOL), "primary": saved["primary"], "threshold": t,
              "training_oof": at_threshold(labels.loc[train], p, t), "holdouts": {},
              "holdouts_reused": True, "target_used_to_select_threshold": False,
              "site_independent_validation": False, "surgical_pcr": False,
              "source_report_sha256": digest(DOCS / "ccrt_radiomics_validation_2026-12-31.json")}
    for split in ("test", "validation"):
        mask = groups.eq(split)
        q = model.predict_proba(x.loc[mask])[:, 1]
        result["holdouts"][split] = at_threshold(labels.loc[mask], q, t)
    write_json(DOCS / "ccrt_radiomics_threshold_followup_2026-12-31.json", result)
    print("Exploratory source-only threshold:", t, flush=True)
    for split, m in result["holdouts"].items():
        print(split, {k: round(m[k], 4) for k in ("roc_auc", "accuracy", "sensitivity", "specificity")}, flush=True)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=CCRT_RADIOMICS_CACHE)
    run(p.parse_args().cache)
