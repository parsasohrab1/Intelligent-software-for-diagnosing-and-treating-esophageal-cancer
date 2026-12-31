"""Exploratory multi-domain image classification and robustness checks."""
from datetime import datetime, timezone
import json
import zipfile

import joblib
import numpy as np
import torch
from scipy.ndimage import gaussian_filter
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from app.services.real_data.additional_sources import digest, download_locked, provenance
from app.services.real_data.external_sources import EXTERNAL_CACHE, EXTERNAL_IMAGING
from scripts.optimize_ccrt_response import evaluate, PROTOCOL
from scripts.endoscopy_optimization_utils import weights, choose_operation
from scripts.train_endoscopy_cnn import load
from scripts.train_endoscopy_research import EEC, EEC_CACHE
from scripts.train_external_endoscopy import fingerprint_tensor, normal_frames, restore
from scripts.train_molecular_research import DOCS, wilson, write_json
from scripts.train_ugiad_classifier import features, manifest


def gray_texture(xs):
    """Contrast-normalized grayscale gradients, local texture and quantiles."""
    result = []
    for a in xs:
        gray = np.asarray(a).transpose(1, 2, 0) @ np.array([0.299, 0.587, 0.114])
        lo, hi = np.quantile(gray[8:-8, 8:-8], [0.05, 0.95])
        im = np.clip((gray - lo) / max(hi - lo, 0.01), 0, 1)
        gy, gx = np.gradient(im)
        angle = (np.arctan2(gy, gx) + np.pi) % (2 * np.pi)
        mag = np.hypot(gx, gy)
        high = np.abs(im - gaussian_filter(im, 1.5))
        vals = []
        for row in range(8, 56, 12):
            for col in range(8, 56, 12):
                sl = np.s_[row : row + 12, col : col + 12]
                hist = np.histogram(angle[sl], bins=8, range=(0, 2 * np.pi), weights=mag[sl])[0]
                vals.extend(hist / max(hist.sum(), 1e-8))
                for channel in (im, mag, high):
                    vals.extend(np.quantile(channel[sl], [0.1, 0.5, 0.9]))
        result.append(vals)
    return np.asarray(result)


def single_class(p, label, t):
    correct = int(((p >= t) == label).sum())
    return {
        "n": len(p),
        "correct": correct,
        "rate": correct / len(p),
        "ci95": wilson(correct, len(p)),
        "reference_label": label,
    }


def run():
    torch.set_num_threads(4)
    eec = download_locked("EEC.zip", EEC_CACHE, sources=EEC)
    gastro = download_locked("Gastrovision.zip", EXTERNAL_CACHE, sources=EXTERNAL_IMAGING)
    ugiad = download_locked("UGIAD.zip", EXTERNAL_CACHE, sources=EXTERNAL_IMAGING)
    frozen = restore(EEC_CACHE / "research_models" / "eec_cnn_research_model.json")
    seen = set()
    with zipfile.ZipFile(eec) as z:
        e = {split: load(z, split, seen)[0] for split in ("train", "val", "test")}
    fingerprints = set().union(*(fingerprint_tensor(v) for v in e.values()))
    if len(fingerprints) != sum(len(v) for v in e.values()):
        raise ValueError("Duplicate EEC resized image")
    with zipfile.ZipFile(gastro) as z:
        gn, excluded = normal_frames(z, fingerprints)
    if excluded != 0:
        raise ValueError("Unexpected GastroVision duplicate")
    with zipfile.ZipFile(ugiad) as z:
        u = manifest(z)
    # Verify cross-source exact resized duplicates including holdouts.
    for xs, _ in u.values():
        fs = fingerprint_tensor(torch.from_numpy(xs))
        if len(fs) != len(xs) or fs & fingerprints:
            raise ValueError("Cross-source resized duplicate")
        fingerprints |= fs
    # Development/test assignments fixed independently of recorded outcomes.
    rng = np.random.default_rng(42)
    ix = rng.permutation(len(gn))
    n_train, n_val = int(0.70 * len(ix)), int(0.15 * len(ix))
    g = dict(
        zip(
            ("train", "val", "test"),
            [gn[ix[:n_train]], gn[ix[n_train : n_train + n_val]], gn[ix[n_train + n_val :]]],
        )
    )
    ux, uy = u["train&val"]
    ui, uv = train_test_split(np.arange(len(uy)), test_size=0.2, stratify=uy, random_state=42)
    cohorts = {"train": (ux[ui], uy[ui]), "val": (ux[uv], uy[uv]), "test": u["test"]}
    data = {}
    for s in ("train", "val", "test"):
        x, y = cohorts[s]
        inputs = np.concatenate([e[s].numpy(), g[s].numpy(), x])
        labels = np.r_[np.ones(len(e[s]), dtype=int), np.zeros(len(g[s]), dtype=int), y]
        strata = np.r_[
            np.repeat("eec_positive", len(e[s])),
            np.repeat("gastro_normal", len(g[s])),
            np.where(y == 1, "ugiad_positive", "ugiad_normal"),
        ]
        data[s] = (inputs, labels, strata)
    print(
        "Verified counts",
        {s: {k: int(sum(v[2] == k)) for k in np.unique(v[2])} for s, v in data.items()},
        flush=True,
    )
    # Extract deterministic features (no learned preprocessing on holdouts).
    f = {}
    for s in ("train", "val"):
        x, y, strata = data[s]
        f[s] = {"rgb": features(x, frozen), "gray": gray_texture(x)}
        print("features", s, {k: v.shape for k, v in f[s].items()}, flush=True)
    y, st = data["train"][1:]
    w = weights(st)
    candidates = {}
    for key in ("rgb", "gray"):
        model = make_pipeline(
            StandardScaler(), LogisticRegression(C=0.1, max_iter=3000, random_state=42)
        )
        model.fit(
            f["train"][key], y, standardscaler__sample_weight=w, logisticregression__sample_weight=w
        )
        candidates[key + "_lr"] = (key, model)
    rf = RandomForestClassifier(
        n_estimators=300, max_depth=9, min_samples_leaf=3, random_state=42, n_jobs=4
    ).fit(f["train"]["gray"], y, sample_weight=w)
    candidates["gray_rf"] = ("gray", rf)
    validation = {}
    for name, (kind, model) in candidates.items():
        p = model.predict_proba(f["val"][kind])[:, 1]
        th, rates = choose_operation(data["val"][1], p, data["val"][2])
        validation[name] = {"threshold": th, "stratum_rates": rates}
    selected = max(
        candidates,
        key=lambda n: (
            min(validation[n]["stratum_rates"].values()),
            np.mean(list(validation[n]["stratum_rates"].values())),
        ),
    )
    th = validation[selected]["threshold"]
    kind, model = candidates[selected]
    print("selected", selected, th, validation, flush=True)
    # Only now compute test features.
    test, ty, ts = data["test"]
    ft = {"rgb": features(test, frozen), "gray": gray_texture(test)}
    p = model.predict_proba(ft[kind])[:, 1]
    path = EEC_CACHE / "research_models" / "multidomain_image_optimization.joblib"
    joblib.dump(
        {
            "clinical_release": False,
            "model": model,
            "feature_kind": kind,
            "threshold": th,
            "frozen_encoder_required": kind == "rgb",
        },
        path,
        compress=3,
    )
    restored = joblib.load(path)
    if not np.allclose(p, restored["model"].predict_proba(ft[kind])[:, 1]):
        raise ValueError("Research artifact replay mismatch")
    # Compare the previous frozen UGIAD model on these exact same denominators.
    oldpath = EEC_CACHE / "research_models" / "ugiad_classifier_research_model.json"
    expected = json.loads((DOCS / "ugiad_classifier_validation_2026-12-31.json").read_text())[
        "artifact"
    ]["sha256"]
    if digest(oldpath) != expected:
        raise ValueError("Prior image classifier hash mismatch")
    old = json.loads(oldpath.read_text())
    q = (ft["rgb"] - np.array(old["mean"])) / np.array(old["scale"])
    prior = 1 / (1 + np.exp(-np.clip(q @ np.array(old["weights"]) + old["intercept"], -700, 700)))

    def summary(pred, threshold):
        umask = np.char.startswith(ts, "ugiad")
        return {
            "eec_positive": single_class(pred[ts == "eec_positive"], 1, threshold),
            "gastrovision_normal": single_class(pred[ts == "gastro_normal"], 0, threshold),
            "ugiad_author_test": evaluate(ty[umask], pred[umask], threshold),
        }

    results = {"prior": summary(prior, 0.5), "optimized": summary(p, th)}
    report = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "clinical_release": False,
        "whole_product_trl": 4,
        "holdouts_reused": True,
        "patient_level_validation": False,
        "site_independent_validation": False,
        "target_used_for_selection": False,
        "pooled_metrics": False,
        "protocol": PROTOCOL.name,
        "protocol_sha256": digest(PROTOCOL),
        "counts": {s: {k: int(sum(v[2] == k)) for k in np.unique(v[2])} for s, v in data.items()},
        "selection": "maximize minimum of four development stratum rates",
        "validation": validation,
        "selected": selected,
        "threshold": th,
        "results": results,
        "artifact": {
            "file": path.name,
            "sha256": digest(path),
            "private_local_only": True,
            "replay_verified": True,
        },
        "sources": [
            provenance(eec, EEC),
            provenance(gastro, EXTERNAL_IMAGING),
            provenance(ugiad, EXTERNAL_IMAGING),
        ],
        "limitations": [
            "Prior experimental holdouts reused; not independent patient validation.",
            "EEC and GastroVision classes confounded by center and modality.",
            "UGIAD normal/neoplasm image labels are not patient-level confirmed malignancy.",
        ],
    }
    write_json(DOCS / "endoscopy_optimization_2026-12-31.json", report)
    print(results, flush=True)
    return report


if __name__ == "__main__":
    run()
