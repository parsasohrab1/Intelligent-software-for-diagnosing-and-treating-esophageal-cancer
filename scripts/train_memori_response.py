"""Research-only MEMORI baseline molecular response, independent source cohort."""
import argparse
from datetime import datetime, timezone

import joblib
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, VarianceThreshold, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.services.real_data.additional_sources import digest, download_locked, provenance
from app.services.real_data.external_sources import MEMORI, MEMORI_CACHE, MEMORI_COMMIT
from scripts.train_molecular_research import DOCS, metrics, write_json
from scripts.train_external_response import auc_interval

PROTOCOL = DOCS / "MEMORI_RESPONSE_PROTOCOL_2026-12-31.md"


def load_cohort(paths):
    meta = pd.read_csv(paths["clinical.txt"], sep="\t", dtype=str)
    raw = pd.read_csv(paths["counts.txt"], sep="\t")
    if (
        len(meta) != 93
        or meta["sample"].duplicated().any()
        or meta["PatientNumber"].nunique() != 27
        or meta["PatientNumber"].isna().any()
        or set(meta["Timepoint"]) != {"A", "B", "C"}
        or set(meta["responsiveness"]) != {"RE", "NE"}
        or set(meta["Patho_regression_simplified"]) != {"1", "2", "3"}
        or raw.shape != (58243, 102)
        or raw["GeneID"].duplicated().any()
        or not set(meta["sample"]).issubset(raw.columns)
    ):
        raise ValueError("Unexpected author cohort schema")
    for key in ("responsiveness", "Patho_regression_simplified"):
        if meta.groupby("PatientNumber")[key].nunique(dropna=False).max() != 1:
            raise ValueError("Conflicting patient labels")
    pre = meta.loc[meta["Timepoint"].eq("A")].copy()
    vals = raw.loc[:, pre["sample"]].to_numpy(dtype=float)
    if not np.isfinite(vals).all() or (vals < 0).any():
        raise ValueError("Invalid raw counts")
    lib = vals.sum(axis=0)
    eligible = lib >= 1_500_000
    pre = pre.iloc[np.flatnonzero(eligible)].copy()
    coding = raw.Type.eq("protein_coding").to_numpy()
    if int(coding.sum()) != 19818:
        raise ValueError("Unexpected coding gene count")
    matrix = np.log1p(vals[coding][:, eligible] / lib[eligible] * 1_000_000).T
    x = pd.DataFrame(matrix, columns=raw.loc[coding, "GeneID"].tolist(), index=pre.PatientNumber)
    x = x.groupby(level=0, sort=True).mean()
    labels = pre.groupby("PatientNumber", sort=True).first().loc[x.index]
    y = {
        "pet_metabolic_response": labels.responsiveness.eq("RE").astype(int),
        "becker_major_regression": labels.Patho_regression_simplified.eq("1").astype(int),
    }
    # Diagnostic only: multi-hot acquisition batch vector, never fed to expression model.
    batches = pd.crosstab(pre.PatientNumber, pre.Batch).gt(0).astype(int).reindex(x.index)
    if (
        len(x) != 24
        or len(pre) != 27
        or int(y["pet_metabolic_response"].sum()) != 16
        or int(y["becker_major_regression"].sum()) != 13
    ):
        raise ValueError("Unexpected eligible participant counts")
    flow = {
        "source_samples": len(meta),
        "source_patients": meta.PatientNumber.nunique(),
        "pretreatment_samples": int(meta.Timepoint.eq("A").sum()),
        "pretreatment_patients": int(meta.loc[meta.Timepoint.eq("A"), "PatientNumber"].nunique()),
        "eligible_samples": len(pre),
        "eligible_patients": len(x),
        "excluded_low_depth_samples": int((~eligible).sum()),
        "excluded_patients": 27 - len(x),
        "replicate_samples_aggregated": len(pre) - len(x),
    }
    return x, y, batches, {k: int(v) for k, v in flow.items()}


def search(kind, x, y):
    if kind == "lr":
        clf = LogisticRegression(
            class_weight="balanced", solver="liblinear", max_iter=3000, random_state=42
        )
        grid = {"select__k": [5, 10, 25], "model__C": [0.01, 0.1, 1.0]}
    elif kind == "rf":
        clf = RandomForestClassifier(
            n_estimators=256,
            max_depth=3,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=42,
            n_jobs=1,
        )
        grid = {"select__k": [5, 10, 25]}
    else:
        raise ValueError("Unexpected candidate")
    pipe = Pipeline(
        [
            ("variance", VarianceThreshold()),
            ("select", SelectKBest(f_classif)),
            ("scale", StandardScaler()),
            ("model", clf),
        ]
    )
    return GridSearchCV(
        pipe,
        grid,
        scoring="roc_auc",
        cv=StratifiedKFold(3, shuffle=True, random_state=43),
        n_jobs=1,
        error_score="raise",
    ).fit(x, y)


def run(download=False):
    paths = {n: download_locked(n, MEMORI_CACHE, sources=MEMORI, download=download) for n in MEMORI}
    x, labels, batches, flow = load_cohort(paths)
    results, artifacts = {}, {}
    for name, ys in labels.items():
        y = ys.to_numpy()
        preds = {k: np.full(len(y), np.nan) for k in ("lr", "rf", "prevalence", "batch_only")}
        folds = StratifiedKFold(4, shuffle=True, random_state=42)
        coverage = np.zeros(len(y), dtype=int)
        for train, test in folds.split(x, y):
            coverage[test] += 1
            for k in ("lr", "rf"):
                model = search(k, x.iloc[train], y[train])
                preds[k][test] = model.predict_proba(x.iloc[test])[:, 1]
            dummy = DummyClassifier(strategy="prior").fit(x.iloc[train], y[train])
            preds["prevalence"][test] = dummy.predict_proba(x.iloc[test])[:, 1]
            control = LogisticRegression(
                class_weight="balanced", solver="liblinear", random_state=42
            )
            control.fit(batches.iloc[train], y[train])
            preds["batch_only"][test] = control.predict_proba(batches.iloc[test])[:, 1]
        if not np.all(coverage == 1) or any(not np.isfinite(p).all() for p in preds.values()):
            raise ValueError("Incomplete OOF coverage")
        scores = {k: {**metrics(y, p), "auc_ci95": auc_interval(y, p)} for k, p in preds.items()}
        models = {k: search(k, x, y) for k in ("lr", "rf")}
        path = MEMORI_CACHE / f"{name}_research.joblib"
        joblib.dump(
            {
                "clinical_release": False,
                "endpoint": name,
                "columns": list(x.columns),
                "models": {k: m.best_estimator_ for k, m in models.items()},
            },
            path,
            compress=3,
        )
        replay = joblib.load(path)
        for k, m in models.items():
            if not np.allclose(m.predict_proba(x), replay["models"][k].predict_proba(x)):
                raise ValueError("Replayed model mismatch")
        artifacts[name] = {
            "file": path.name,
            "sha256": digest(path),
            "private_local_only": True,
            "replay_verified": True,
        }
        gates = {
            k: scores["lr"][k] >= limit
            for k, limit in (("roc_auc", 0.75), ("sensitivity", 0.70), ("specificity", 0.70))
        }
        results[name] = {
            "n": len(y),
            "positive": int(y.sum()),
            "primary": "lr",
            "threshold": 0.5,
            "metrics": scores,
            "gates": gates,
            "all_gates_passed": all(gates.values()),
            "final_params": {k: m.best_params_ for k, m in models.items()},
        }
        print(
            name,
            {
                k: {
                    j: round(s[j], 4)
                    for j in [
                        "roc_auc",
                        "accuracy",
                        "sensitivity",
                        "specificity",
                        "balanced_accuracy",
                    ]
                }
                for k, s in scores.items()
            },
            flush=True,
        )
    report = {
        "schema_version": 1,
        "clinical_release": False,
        "whole_product_trl": 4,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_commit": MEMORI_COMMIT,
        "publication_doi": "10.1038/s43018-025-00955-w",
        "cohort": "MEMORI",
        "independent_source_cohort": True,
        "external_model_validation": False,
        "site_independent_validation": False,
        "surgical_pcr": False,
        "patient_level_internal_cv": True,
        "protocol": PROTOCOL.name,
        "protocol_sha256": digest(PROTOCOL),
        "participant_flow": flow,
        "protein_coding_genes": x.shape[1],
        "results": results,
        "artifacts": artifacts,
        "sources": [provenance(p, MEMORI) for p in paths.values()],
        "limitations": [
            "Small EAC cohort; nested internal CV, no external-site evaluation.",
            "Metabolic PET response not RECIST or surgical pCR.",
            "Becker grade I includes major regression; PET-adapted different regimens.",
            "Acquisition batch may confound RNA expression; batch-only diagnostic reported.",
            "Research-only; no clinical or commercial release established.",
        ],
    }
    write_json(DOCS / "memori_response_validation_2026-12-31.json", report)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--download", action="store_true")
    run(p.parse_args().download)
