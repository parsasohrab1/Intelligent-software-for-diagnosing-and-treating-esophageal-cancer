"""Exploratory nested source-only CCRT response optimization."""
from datetime import datetime, timezone
import joblib
import numpy as np
from sklearn.feature_selection import SelectKBest, VarianceThreshold, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.services.real_data.additional_sources import digest, download_locked, provenance
from app.services.real_data.external_sources import CCRT_RADIOMICS, CCRT_RADIOMICS_CACHE
from scripts.train_ccrt_radiomics_response import load_cohort
from scripts.train_external_response import auc_interval
from scripts.train_molecular_research import DOCS, metrics, write_json

PROTOCOL = DOCS / "OPTIMIZATION_PROTOCOL_2026-12-31.md"
COMPONENTS = ("clinical", "gtv", "ctv")
CANDIDATES = (*COMPONENTS, "equal_fusion")


def select_threshold(y, p):
    """Maximize training-only OOF balanced accuracy, deterministic ties."""
    y, p = np.asarray(y), np.asarray(p)
    if (
        y.shape != p.shape
        or set(np.unique(y)) != {0, 1}
        or not np.isfinite(p).all()
        or (p < 0).any()
        or (p > 1).any()
    ):
        raise ValueError("Invalid binary threshold inputs")
    candidates = np.unique(np.r_[0.0, 0.5, 1.0, p])

    def rank(t):
        pred = p >= t
        sens, spec = pred[y == 1].mean(), (~pred[y == 0]).mean()
        return ((sens + spec) / 2, min(sens, spec), -abs(t - 0.5), -t)

    return float(max(candidates, key=rank))


def fit_component(x, y, radiomics):
    pipe = Pipeline(
        [
            ("impute", SimpleImputer(strategy="median")),
            ("variance", VarianceThreshold()),
            ("scale", StandardScaler()),
            ("select", SelectKBest(f_classif)),
            (
                "model",
                LogisticRegression(
                    class_weight="balanced", solver="liblinear", max_iter=4000, random_state=42
                ),
            ),
        ]
    )
    grid = {
        "select__k": [3, 5, 10, 20] if radiomics else ["all"],
        "model__C": [0.01, 0.1, 1.0, 10.0],
    }
    return GridSearchCV(
        pipe,
        grid,
        scoring="roc_auc",
        cv=StratifiedKFold(4, shuffle=True, random_state=43),
        n_jobs=1,
        error_score="raise",
    ).fit(x, y)


def combine(predictions):
    return {**predictions, "equal_fusion": np.mean([predictions[n] for n in COMPONENTS], axis=0)}


def evaluate(y, p, threshold):
    # Keep the probability-based AUC/Brier; recompute threshold-dependent metrics.
    out = metrics(y, p)
    y = np.asarray(y)
    pred = p >= threshold
    tp, tn = int(pred[y == 1].sum()), int((~pred[y == 0]).sum())
    pos, neg = int((y == 1).sum()), int((y == 0).sum())
    sens, spec = tp / pos, tn / neg
    from scripts.train_molecular_research import wilson

    out.update(
        accuracy=(tp + tn) / len(y),
        sensitivity=sens,
        specificity=spec,
        balanced_accuracy=(sens + spec) / 2,
        sensitivity_ci95=wilson(tp, pos),
        specificity_ci95=wilson(tn, neg),
        confusion={"tp": tp, "tn": tn, "fp": neg - tn, "fn": pos - tp},
        auc_ci95=auc_interval(y, p),
    )
    return out


def run(download=False):
    paths = {
        n: download_locked(n, CCRT_RADIOMICS_CACHE, download=download, sources=CCRT_RADIOMICS)
        for n in CCRT_RADIOMICS
    }
    frames, labels, groups = load_cohort(paths)
    tr = groups.eq("train")
    y = labels.loc[tr].to_numpy()
    x = {n: frames[n].loc[tr] for n in COMPONENTS}
    oof = {n: np.full(len(y), np.nan) for n in COMPONENTS}
    for i, (train, val) in enumerate(StratifiedKFold(5, shuffle=True, random_state=42).split(y, y)):
        for n in COMPONENTS:
            model = fit_component(x[n].iloc[train], y[train], n != "clinical")
            oof[n][val] = model.predict_proba(x[n].iloc[val])[:, 1]
        print("outer fold", i + 1, "done", flush=True)
    if any(not np.isfinite(p).all() for p in oof.values()):
        raise ValueError("OOF coverage incomplete")
    oof = combine(oof)
    auc = {n: float(roc_auc_score(y, oof[n])) for n in CANDIDATES}
    primary = max(CANDIDATES, key=lambda n: auc[n])
    threshold = select_threshold(y, oof[primary])
    models = {n: fit_component(x[n], y, n != "clinical") for n in COMPONENTS}
    artifact = CCRT_RADIOMICS_CACHE / "ccrt_optimized_research_model.joblib"
    joblib.dump(
        {
            "clinical_release": False,
            "candidate": primary,
            "threshold": threshold,
            "models": {n: m.best_estimator_ for n, m in models.items()},
            "columns": {n: list(x[n].columns) for n in COMPONENTS},
        },
        artifact,
        compress=3,
    )
    recovered = joblib.load(artifact)
    results = {}
    for split in ("test", "validation"):
        mask = groups.eq(split)
        p = combine({n: m.predict_proba(frames[n].loc[mask])[:, 1] for n, m in models.items()})[
            primary
        ]
        replay = combine(
            {
                n: m.predict_proba(frames[n].loc[mask, recovered["columns"][n]])[:, 1]
                for n, m in recovered["models"].items()
            }
        )[primary]
        if not np.allclose(p, replay):
            raise ValueError("Private artifact replay mismatch")
        results[split] = evaluate(labels.loc[mask], p, threshold)
    gates = {
        s: {
            n: results[s][n] >= lim
            for n, lim in (("roc_auc", 0.75), ("sensitivity", 0.70), ("specificity", 0.70))
        }
        for s in results
    }
    report = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "clinical_release": False,
        "whole_product_trl": 4,
        "site_independent_validation": False,
        "surgical_pcr": False,
        "holdouts_reused": True,
        "target_used_for_selection": False,
        "endpoint": "RECIST CR/PR versus SD/PD after radical CCRT",
        "protocol": PROTOCOL.name,
        "protocol_sha256": digest(PROTOCOL),
        "training_patients": len(y),
        "training_responders": int(y.sum()),
        "selection": "nested source OOF AUC; balanced accuracy OOF threshold",
        "oof_candidate_auc": auc,
        "primary": primary,
        "threshold": threshold,
        "source_oof_selected": evaluate(y, oof[primary], threshold),
        "final_hyperparameters": {n: m.best_params_ for n, m in models.items()},
        "holdouts": results,
        "gates": gates,
        "all_gates_passed": all(all(g.values()) for g in gates.values()),
        "artifact": {
            "file": artifact.name,
            "sha256": digest(artifact),
            "private_local_only": True,
            "replay_verified": True,
        },
        "sources": [provenance(p, CCRT_RADIOMICS) for p in paths.values()],
    }
    write_json(DOCS / "ccrt_optimization_2026-12-31.json", report)
    print("selected", primary, threshold, auc, flush=True)
    for s, r in results.items():
        print(
            s,
            {
                k: r[k]
                for k in (
                    "roc_auc",
                    "accuracy",
                    "sensitivity",
                    "specificity",
                    "balanced_accuracy",
                    "brier",
                )
            },
            flush=True,
        )
    print("gates", gates, flush=True)
    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    run(parser.parse_args().download)
