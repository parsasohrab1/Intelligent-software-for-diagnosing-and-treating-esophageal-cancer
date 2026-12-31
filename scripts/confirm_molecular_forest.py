"""Amendment 1: independently confirm frozen RF candidate on GSE161533."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd

from app.services.real_data.molecular import (
    CACHE, acquire, parse_matrix, diagnosis_labels, ranks, model_pipeline,
    export_forest, replay_forest, sha256_file)
from scripts.train_molecular_research import DOCS, metrics, write_json

AMENDMENT = DOCS / "MOLECULAR_RESEARCH_AMENDMENT_2026-12-30.md"


def run(cache: Path, download: bool):
    train = ["GSE20347", "GSE45670"]
    test = "GSE161533"
    cohorts = {a: parse_matrix(a, acquire(a, cache, download=download)) for a in [*train, test]}
    labels = {a: diagnosis_labels(c) for a,c in cohorts.items()}
    probes = sorted(set(cohorts[train[0]].x.columns) & set(cohorts[train[1]].x.columns))
    xtrain = pd.concat([cohorts[a].x.loc[labels[a].index, probes] for a in train])
    ytrain = pd.concat([labels[a] for a in train])
    xtest = cohorts[test].x.loc[labels[test].index]
    ytest = labels[test]
    assert not set(ytrain.index) & set(ytest.index)
    model = model_pipeline("random_forest").fit(ranks(xtrain, probes), ytrain)
    score = model.predict_proba(ranks(xtest, probes))[:, 1]
    result = metrics(ytest, score)
    artifact = export_forest(model, probes)
    assert np.allclose(replay_forest(artifact, xtest), score, atol=1e-12)
    model_path = DOCS / "molecular_tissue_forest_research_model.json"
    write_json(model_path, artifact)
    checks = {k: result[k] >= .8 for k in ("roc_auc", "sensitivity", "specificity")}
    evidence = {"schema_version": 1, "amendment": AMENDMENT.name,
                "amendment_sha256": sha256_file(AMENDMENT), "generated_at": datetime.now(timezone.utc).isoformat(),
                "training_cohorts": train, "training_samples": len(ytrain), "external_cohort": test,
                "external_paired_patients": 28, "excluded_paratumour": 28,
                "external_samples": len(ytest), "metrics": result, "gate": checks,
                "all_checks_passed": all(checks.values()), "clinical_release": False,
                "data": [c.provenance for c in cohorts.values()],
                "model": {"file": model_path.name, "sha256": sha256_file(model_path), "clinical_release": False}}
    write_json(DOCS/"molecular_forest_confirmation.json", evidence)
    print(evidence)
    return evidence


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=CACHE)
    p.add_argument("--download", action="store_true")
    args = p.parse_args()
    run(args.cache, args.download)
