"""Evaluate source-only pCR transport and independent DCF model development."""
import argparse
import csv
import io
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import roc_auc_score

from app.services.real_data.additional_sources import CACHE, digest, download_locked, provenance
from app.services.real_data.external_sources import EXTERNAL_CACHE, EXTERNAL_GEO
from app.services.real_data.molecular import CACHE as ORIGINAL_CACHE, acquire, parse_matrix, response_labels
from scripts.evaluate_response_transport import align_genes, annotation, rank_frame
from scripts.train_additional_response import ensure_xy, evaluate, rf, search, series
from scripts.train_molecular_research import DOCS, metrics, write_json

PROTOCOL = DOCS / "EXTERNAL_RESPONSE_PROTOCOL_2026-12-31.md"
# Author's explicitly enumerated analytical cases in series description.
PCR = {1, 4, 7, 10, 12, 17, 24, 29, 35, 43}
NONPCR = {3, 5, 6, 8, 9, 11, 14, 15, 16, 18, 19, 20, 21, 22, 25, 26,
          27, 28, 30, 31, 32, 33, 34, 36, 37, 38, 39, 41, 42}


def load_dcf(path):
    meta, x = series(path)
    if len(meta) != 46 or set(meta.platform) != {"GPL21185"}:
        raise ValueError("Unexpected cohort or platform")
    kept, labels, reasons, patient_ids = [], [], {}, set()
    for sample, row in meta.iterrows():
        match = re.fullmatch(r"RNA(\d+)(N?) (pCR|non-pCR)( not tumor tissue)?", row.title)
        if not match:
            raise ValueError("Ambiguous sample title")
        number, normal, status, suffix = match.groups()
        patient = int(number)
        if normal or suffix or row.tissue != "cancer tissue":
            if not (normal and suffix and row.tissue == "normal tissue"):
                raise ValueError("Inconsistent normal tissue annotation")
            reasons["normal_tissue"] = reasons.get("normal_tissue", 0) + 1
            continue
        expected = "pCR" if patient in PCR else "non-pCR" if patient in NONPCR else None
        if expected is None:
            reasons["not_author_analytical_set"] = reasons.get("not_author_analytical_set", 0) + 1
            continue
        if expected != status:
            reasons["conflicting_outcome"] = reasons.get("conflicting_outcome", 0) + 1
            continue
        if patient in patient_ids:
            raise ValueError("Duplicate patient")
        patient_ids.add(patient)
        kept.append(sample)
        labels.append(int(status == "pCR"))
    y = pd.Series(labels, index=kept, dtype=int)
    x, y = ensure_xy(x.loc[kept], y, 38, 9)
    if reasons != {"normal_tissue": 5, "not_author_analytical_set": 2, "conflicting_outcome": 1}:
        raise ValueError("Unexpected exclusion counts")
    return x, y, reasons


def agilent_mapping(path):
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.startswith("!platform_table_begin"):
                columns = next(f).strip().split("\t")
                rows = []
                for record in f:
                    if record.startswith("!platform_table_end"):
                        break
                    rows.append(record)
                frame = pd.read_csv(io.StringIO("".join(rows)), sep="\t", names=columns,
                                    dtype=str, keep_default_na=False, quoting=csv.QUOTE_NONE)
                break
        else:
            raise ValueError("Missing GEO platform table")
    if frame.ID.duplicated().any():
        raise ValueError("Duplicate platform probe")
    symbols = frame.GENE_SYMBOL.str.strip().str.upper()
    keep = symbols.str.fullmatch(r"[A-Z0-9][A-Z0-9_.-]*") & frame.CONTROL_TYPE.eq("FALSE")
    return dict(zip(frame.loc[keep, "ID"], symbols[keep]))


def auc_interval(y, p):
    rng = np.random.default_rng(42)
    y, p = np.asarray(y), np.asarray(p)
    neg, pos = np.flatnonzero(y == 0), np.flatnonzero(y == 1)
    estimates = []
    for _ in range(2000):
        inds = np.r_[rng.choice(neg, len(neg), replace=True), rng.choice(pos, len(pos), replace=True)]
        estimates.append(roc_auc_score(y[inds], p[inds]))
    return np.quantile(estimates, [.025, .975]).tolist()


def run(cache, source_cache, followup_cache, download=False):
    paths = {n: download_locked(n, cache, download=download, sources=EXTERNAL_GEO) for n in EXTERNAL_GEO}
    target, yt, excluded = load_dcf(paths["GSE104958_series_matrix.txt.gz"])
    platform = download_locked("GPL570.annot.gz", followup_cache, download=download)
    source_path = acquire("GSE45670", source_cache, download=download)
    original = parse_matrix("GSE45670", source_path)
    ys = response_labels(original)
    source = align_genes(original.x.loc[ys.index], annotation(platform))
    target = align_genes(target, agilent_mapping(paths["GPL21185_platform.soft"]))
    common = sorted(set(source.columns) & set(target.columns))
    if len(common) < 1000 or set(ys.index) & set(yt.index):
        raise ValueError("Insufficient shared genes or overlap")
    xs, xt = rank_frame(source, common), rank_frame(target, common)
    models = {"source_nested_lr": search(xs, ys, 42),
              "source_fixed_rf": rf().fit(xs, ys),
              "source_prevalence": DummyClassifier(strategy="prior").fit(xs, ys)}
    external = {}
    for name, model in models.items():
        pred = model.predict_proba(xt)[:, 1]
        external[name] = {**metrics(yt, pred), "auc_ci95": auc_interval(yt, pred)}
    primary = external["source_nested_lr"]
    gates = {k: primary[k] >= lim for k, lim in
             (("roc_auc", .75), ("sensitivity", .70), ("specificity", .70))}
    # Separate, exploratory DCF-specific development after frozen transport result.
    developed, artifact = evaluate(xt, yt)
    artifact.update({"input_transform": "per_specimen_midrank_shared_gene_universe",
                     "gene_universe": common, "intended_use": "DCF-specific research only"})
    model_path = DOCS / "dcf_response_research_model.json"
    write_json(model_path, artifact)
    report = {"schema_version": 1, "clinical_release": False, "whole_product_trl": 4,
              "generated_at": datetime.now(timezone.utc).isoformat(),
              "protocol": PROTOCOL.name, "protocol_sha256": digest(PROTOCOL),
              "source_cohort": "GSE45670", "source_n": len(ys), "source_positive": int(ys.sum()),
              "target_cohort": "GSE104958", "target_center": "Oita University, Japan",
              "target_n": len(yt), "target_positive": int(yt.sum()), "target_exclusions": excluded,
              "target_platform": "GPL21185", "source_platform": "GPL570", "common_genes": len(common),
              "source_endpoint": "surgical pCR following neoadjuvant CRT",
              "target_endpoint": "surgical pCR (grade 3) following neoadjuvant DCF chemotherapy",
              "independent_cohort": True, "matched_regimen": False, "threshold": .5,
              "source_selected_params": models["source_nested_lr"].best_params_,
              "transport_metrics": external, "transport_checks": gates,
              "transport_all_checks_passed": all(gates.values()),
              "dcf_internal_cv": developed,
              "artifact": {"file": model_path.name, "sha256": digest(model_path)},
              "source_original_sha256": digest(source_path), "source_platform_provenance": provenance(platform),
              "sources": [provenance(p, EXTERNAL_GEO) for p in paths.values()],
              "limitations": ["Different treatment regimens; not a matched-regimen confirmation.",
                              "Small target cohort; exclusions due to inconsistent author/sample labels.",
                              "DCF model internal OOF only; no independent DCF validation.",
                              "No clinical release or therapeutic advice."]}
    write_json(DOCS / "external_response_validation_2026-12-31.json", report)
    print({k: v for k, v in report.items() if k in ("target_n", "target_positive", "common_genes", "transport_metrics", "transport_checks", "dcf_internal_cv")}, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=EXTERNAL_CACHE)
    p.add_argument("--source-cache", type=Path, default=ORIGINAL_CACHE)
    p.add_argument("--followup-cache", type=Path, default=CACHE)
    p.add_argument("--download", action="store_true")
    a = p.parse_args()
    run(a.cache, a.source_cache, a.followup_cache, a.download)
