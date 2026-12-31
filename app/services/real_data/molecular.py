"""Reproducible, research-only ESCC tissue / CRT response models.
No risk-of-onset, treatment selection or clinical-release claim.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import io
import os
import tempfile
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.stats import rankdata
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ACCESSIONS = ("GSE20347", "GSE45670", "GSE26886")
REGISTERED = (*ACCESSIONS, "GSE161533")
PLATFORMS = {"GSE20347": "GPL571", "GSE45670": "GPL570", "GSE26886": "GPL570", "GSE161533": "GPL570"}
EXPECTED_COUNTS = {"GSE20347": 34, "GSE45670": 38, "GSE26886": 69, "GSE161533": 84}
LOCKED_SHA256 = {'GSE20347': 'a867a91156001ba2e1c210d50902dd0d995696204bfcbde421233f6ae2bd8c42', 'GSE45670': '2c18d12865956901ec52aa77adcd4efe456b8df0798db2ba3df37cc723acbbab', 'GSE26886': 'ee12ec9632ab4567d6cced8c17b9de39866c3a56319bea800d2ff2e18a530b32', 'GSE161533': 'cab6ea8ac4c7d12bcc29614e667782f3358ab16a93454420faff2251f0938314'}
TERMS = "https://www.ncbi.nlm.nih.gov/geo/info/disclaimer.html"
ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "real_world" / "cache"


def source_url(accession: str) -> str:
    if accession not in REGISTERED:
        raise ValueError("Unregistered accession")
    return (f"https://ftp.ncbi.nlm.nih.gov/geo/series/{accession[:-3]}nnn/"
            f"{accession}/matrix/{accession}_series_matrix.txt.gz")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def acquire(accession: str, cache: Path = CACHE, *, download: bool = False) -> Path:
    url = source_url(accession)
    path = cache / f"{accession}_series_matrix.txt.gz"
    if path.exists():
        if sha256_file(path) != LOCKED_SHA256[accession]:
            raise ValueError(f"{accession}: cached source differs from locked snapshot")
        return path
    if not download:
        raise FileNotFoundError(f"{path}; run with --download")
    cache.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=cache, suffix=".part")
    try:
        with os.fdopen(fd, "wb") as target, urllib.request.urlopen(url, timeout=120) as resp:
            while chunk := resp.read(1024 * 1024):
                target.write(chunk)
        with gzip.open(tmp, "rb") as check:
            while check.read(1024 * 1024):
                pass
        if sha256_file(Path(tmp)) != LOCKED_SHA256[accession]:
            raise ValueError(f"{accession}: downloaded source differs from locked snapshot")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return path


@dataclass
class GeoMatrix:
    accession: str
    x: pd.DataFrame  # rows are samples, columns are probes
    meta: pd.DataFrame
    provenance: dict


def parse_matrix(accession: str, path: Path) -> GeoMatrix:
    """Strictly parse GEO sample metadata and the complete processed matrix."""
    if accession not in REGISTERED:
        raise ValueError("Unregistered accession")
    fields, chars, table = {}, {}, []
    started = ended = False
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("!series_matrix_table_begin"):
                started = True
                continue
            if line.startswith("!series_matrix_table_end"):
                ended = True
                break
            if started:
                table.append(line)
            elif line.startswith("!Sample_"):
                row = next(csv.reader([line], delimiter="\t"))
                key, vals = row[0], row[1:]
                if key == "!Sample_characteristics_ch1":
                    pairs = [value.split(": ", 1) for value in vals]
                    if any(len(p) != 2 for p in pairs) or len({p[0] for p in pairs}) != 1:
                        raise ValueError("Unexpected characteristics format")
                    if pairs[0][0] in chars:
                        raise ValueError("Duplicate characteristic")
                    chars[pairs[0][0]] = [p[1] for p in pairs]
                elif key in ("!Sample_geo_accession", "!Sample_title", "!Sample_source_name_ch1",
                             "!Sample_platform_id", "!Sample_data_processing"):
                    if key in fields:
                        raise ValueError(f"Duplicate metadata field {key}")
                    fields[key] = vals
    if not (started and ended and table):
        raise ValueError("Incomplete expression matrix")
    ids = fields["!Sample_geo_accession"]
    if len(ids) != EXPECTED_COUNTS[accession] or len(ids) != len(set(ids)):
        raise ValueError("Unexpected sample count or duplicate sample identifiers")
    if set(fields["!Sample_platform_id"]) != {PLATFORMS[accession]}:
        raise ValueError("Unexpected platform")
    frame = pd.read_csv(io.StringIO("".join(table)), sep="\t", index_col=0)
    if list(frame.columns) != ids or frame.index.has_duplicates:
        raise ValueError("Matrix/sample alignment or duplicate probe error")
    x = frame.T.astype(float)
    if not np.isfinite(x.to_numpy()).all():
        raise ValueError("Non-finite expression values")
    meta = pd.DataFrame({**chars, "title": fields["!Sample_title"],
                         "source": fields["!Sample_source_name_ch1"]}, index=ids)
    provenance = {
        "accession": accession, "url": source_url(accession), "terms": TERMS,
        "sha256": sha256_file(path), "raw_bytes": path.stat().st_size,
        "platform": PLATFORMS[accession], "samples": len(x), "probes": x.shape[1],
        "processing": sorted(set(fields["!Sample_data_processing"])),
        "cache_file": path.name,
    }
    return GeoMatrix(accession, x, meta, provenance)


def diagnosis_labels(data: GeoMatrix) -> pd.Series:
    if data.accession == "GSE20347":
        mapping = {"normal adjacent esophageal tissue": 0, "esophageal squamous cell carcinoma": 1}
        values = data.meta["tissue"]
        if not (data.meta.groupby("source")["tissue"].agg(set) == set(mapping)).all():
            raise ValueError("Matched pairs inconsistent")
    elif data.accession == "GSE45670":
        values = data.meta["tissue"]
        mapping = {"normal esophageal epithelium": 0, "esophageal squamous cell carcinoma (ESCC)": 1}
    elif data.accession == "GSE26886":
        values = data.meta["tissue type"]
        mapping = {"esophageal squamous epithelium": 0, "esophageal squamous cell carcinoma": 1,
                   "Barrett's esophagus": None, "esophageal adenocarcinoma": None}
    elif data.accession == "GSE161533":
        values = data.meta["tissue"]
        mapping = {"normal tissue": 0, "tumor tissue": 1, "paratumor tissue": None}
        patient = data.meta["title"].str.extract(r"patient (\d+)$", expand=False)
        if patient.isna().any() or patient.nunique() != 28:
            raise ValueError("Unexpected patient grouping")
        if not (data.meta.groupby(patient)["tissue"].agg(set) == set(mapping)).all():
            raise ValueError("Matched triplets inconsistent")
    else:
        raise ValueError("Wrong accession")
    if not set(values).issubset(mapping):
        raise ValueError("Unknown tissue label")
    return values.map(mapping).dropna().astype(int)


def response_labels(data: GeoMatrix) -> pd.Series:
    if data.accession != "GSE45670":
        raise ValueError("Response cohort not registered")
    values = data.meta["pathological response to crp"]
    mapping = {"pathological complete response": 1, "not pathological complete response": 0, "NA": None}
    if not set(values).issubset(mapping):
        raise ValueError("Unknown response label")
    labels = values.map(mapping).dropna().astype(int)
    if set(labels.index) != set(diagnosis_labels(data).loc[lambda y: y == 1].index):
        raise ValueError("Response labels must cover only ESCC biopsies")
    return labels


def ranks(x: pd.DataFrame, probes: list[str]) -> np.ndarray:
    if len(probes) != len(set(probes)) or not set(probes).issubset(x.columns):
        raise ValueError("Missing or repeated required probes")
    values = x.loc[:, probes].to_numpy(dtype=float)
    if not np.isfinite(values).all() or np.any(np.ptp(values, axis=1) == 0):
        raise ValueError("Nonfinite or constant sample")
    return rankdata(values, axis=1, method="average") / len(probes)


def model_pipeline(name: str) -> Pipeline:
    if name == "dummy":
        return Pipeline([("classifier", DummyClassifier(strategy="prior"))])
    selector = SelectKBest(f_classif, k=25)
    if name == "logistic":
        return Pipeline([("select", selector), ("scale", StandardScaler()),
                         ("classifier", LogisticRegression(C=1, class_weight="balanced",
                                                           max_iter=1000, random_state=42))])
    if name == "random_forest":
        return Pipeline([("select", selector), ("classifier", RandomForestClassifier(
            n_estimators=300, min_samples_leaf=2, class_weight="balanced", random_state=42, n_jobs=1))])
    raise ValueError("Unknown model")


def export_logistic(model: Pipeline, probes: list[str], task: str) -> dict:
    select, scale, clf = (model.named_steps[name] for name in ("select", "scale", "classifier"))
    return {"schema_version": 1, "task": task, "intended_use": "research_only",
            "clinical_release": False, "probe_universe": probes,
            "selected_probes": [probes[i] for i in select.get_support(indices=True)],
            "mean": scale.mean_.tolist(), "scale": scale.scale_.tolist(),
            "weights": clf.coef_[0].tolist(), "intercept": float(clf.intercept_[0]),
            "threshold": 0.5}


def replay_logistic(artifact: dict, x: pd.DataFrame) -> np.ndarray:
    """Offline-only research scores; not exposed to clinical decision support."""
    if artifact["clinical_release"] is not False or artifact["intended_use"] != "research_only":
        raise ValueError("Unexpected model policy")
    probes = artifact["probe_universe"]
    z = ranks(x, probes)
    index = {probe: i for i, probe in enumerate(probes)}
    selected = z[:, [index[p] for p in artifact["selected_probes"]]]
    return expit((selected - artifact["mean"]) / artifact["scale"] @ artifact["weights"]
                 + artifact["intercept"])


def export_forest(model: Pipeline, probes: list[str]) -> dict:
    """JSON export of tree arrays, avoiding execution of serialized Python objects."""
    selector = model.named_steps["select"]
    clf = model.named_steps["classifier"]
    trees = []
    for estimator in clf.estimators_:
        tree = estimator.tree_
        counts = tree.value[:, 0, :]
        probs = counts[:, 1] / counts.sum(axis=1)
        trees.append({"children_left": tree.children_left.tolist(),
                      "children_right": tree.children_right.tolist(),
                      "feature": tree.feature.tolist(), "threshold": tree.threshold.tolist(),
                      "positive_probability": probs.tolist()})
    return {"schema_version": 1, "task": "ESCC tissue vs squamous non-tumour",
            "intended_use": "research_only", "clinical_release": False,
            "probe_universe": probes, "selected_probes": [probes[i] for i in
                   selector.get_support(indices=True)], "trees": trees, "threshold": 0.5}


def replay_forest(artifact: dict, x: pd.DataFrame) -> np.ndarray:
    if artifact["clinical_release"] is not False or artifact["intended_use"] != "research_only":
        raise ValueError("Unexpected model policy")
    probes = artifact["probe_universe"]
    z = ranks(x, probes)
    index = {probe: i for i, probe in enumerate(probes)}
    selected = z[:, [index[p] for p in artifact["selected_probes"]]].astype(np.float32)
    scores = np.zeros(len(selected))
    for tree in artifact["trees"]:
        for i, row in enumerate(selected):
            node = 0
            while tree["children_left"][node] != -1:
                node = (tree["children_left"][node] if row[tree["feature"][node]] <= tree["threshold"][node]
                        else tree["children_right"][node])
            scores[i] += tree["positive_probability"][node]
    return scores / len(artifact["trees"])
