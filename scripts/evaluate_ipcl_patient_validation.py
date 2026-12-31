"""Frozen external IPCL patient-level evaluation after authorized acquisition."""
import argparse
import csv
from collections import defaultdict, Counter
from datetime import datetime, timezone
import io
import json
from pathlib import Path, PurePosixPath
import tarfile

import numpy as np

from app.services.real_data.additional_sources import digest
from app.services.real_data.external_sources import EXTERNAL_CACHE
from scripts.train_molecular_research import DOCS, metrics, write_json

IPCL_CACHE = EXTERNAL_CACHE / "ipcl"
PROTOCOL = DOCS / "IPCL_PATIENT_VALIDATION_PROTOCOL_2026-12-31.md"
ARCHIVES = ("train.tar.gz", "val.tar.gz")
EXPECTED = {0: 25524, 1: 35682}


def load_manifest(path, expected_frames=EXPECTED, expected_patients=102):
    groups = defaultdict(list)
    labels, folds, seen = {}, {}, set()
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["archive", "member", "patient_id", "label"]:
            raise ValueError("Invalid IPCL manifest schema")
        for row in reader:
            archive, name, patient, label = (row[k] for k in reader.fieldnames)
            member = PurePosixPath(name)
            if (archive not in ARCHIVES or not patient or label not in {"0", "1"}
                    or member.is_absolute() or ".." in member.parts or "\\" in name
                    or member.suffix.lower() not in {".jpg", ".jpeg", ".png"}
                    or not member.stem.endswith("_" + label)):
                raise ValueError("Unsupported or inconsistent author manifest record")
            key = archive, name
            y = int(label)
            if key in seen or patient in labels and labels[patient] != y:
                raise ValueError("Duplicate frame or inconsistent patient label")
            if patient in folds and folds[patient] != archive:
                raise ValueError("Patient overlaps author folds")
            seen.add(key)
            labels[patient], folds[patient] = y, archive
            groups[patient].append(key)
    counts = Counter(labels[p] for p, members in groups.items() for _ in members)
    if len(labels) != expected_patients or dict(counts) != expected_frames or set(folds.values()) != set(ARCHIVES):
        raise ValueError("Verified public cohort counts do not match official wiki")
    return dict(groups), labels


def sample_patient_members(groups, cap=64):
    if cap < 1:
        raise ValueError("Invalid frame cap")
    desired = {}
    for patient, members in groups.items():
        sorted_members = sorted(members)
        indices = np.linspace(0, len(sorted_members)-1, min(len(sorted_members), cap), dtype=int)
        for i in indices:
            desired[sorted_members[i]] = patient
    return desired


def run(cache, model_dir):
    # Torch required only for authorized data evaluation, not metadata/contract testing.
    import torch
    from PIL import Image
    from scripts.train_external_endoscopy import restore
    from scripts.train_ugiad_classifier import features
    from scripts.train_external_response import auc_interval

    torch.set_num_threads(4)
    manifest_path = cache / "manifest.csv"
    if not manifest_path.is_file() or not all((cache/a).is_file() for a in ARCHIVES):
        raise FileNotFoundError("Authorized original IPCL archives and verified author patient manifest required")
    groups, labels = load_manifest(manifest_path)
    desired = sample_patient_members(groups)
    source_report = json.loads((DOCS / "ugiad_classifier_validation_2026-12-31.json").read_text())
    artifact = model_dir / source_report["artifact"]["file"]
    if digest(artifact) != source_report["artifact"]["sha256"]:
        raise ValueError("Frozen UGIAD model checksum mismatch")
    model_json = json.loads(artifact.read_text())
    if model_json["clinical_release"] is not False or model_json["feature_schema"] != "frozen_minunet_color_hog_v1":
        raise ValueError("Frozen model schema mismatch")
    model = restore(model_dir / "eec_cnn_research_model.json")
    scores = defaultdict(list)
    seen = set()
    frames, patients = [], []
    full = {k for members in groups.values() for k in members}
    actual = set()
    def flush():
        if not frames:
            return
        x = features(np.stack(frames), model)
        q = (x-np.asarray(model_json["mean"]))/np.asarray(model_json["scale"])
        z = np.clip(q@np.asarray(model_json["weights"])+model_json["intercept"], -700, 700)
        for patient, prob in zip(patients, 1/(1+np.exp(-z))):
            scores[patient].append(float(prob))
        frames.clear()
        patients.clear()
    for archive in ARCHIVES:
        with tarfile.open(cache/archive, "r|gz") as tar:
            for member in tar:
                key = (archive, member.name)
                if member.isfile() and PurePosixPath(member.name).suffix.lower() in {".jpg", ".jpeg", ".png"}:
                    if key not in full or key in actual:
                        raise ValueError("Archive includes unlisted or duplicate image")
                    actual.add(key)
                if key not in desired:
                    continue
                if not member.isfile() or member.size > 30_000_000 or key in seen:
                    raise ValueError("Invalid IPCL archive member")
                file = tar.extractfile(member)
                if file is None:
                    raise ValueError("Cannot decode listed frame")
                with Image.open(io.BytesIO(file.read())) as im:
                    rgb = np.asarray(im.convert("RGB").resize((64,64), Image.Resampling.BILINEAR), dtype=np.float32)
                frames.append(np.moveaxis(rgb/255., -1, 0))
                patients.append(desired[key])
                seen.add(key)
                if len(frames) >= 32:
                    flush()
    flush()
    if actual != full or seen != set(desired) or set(scores) != set(labels):
        raise ValueError("Manifest/archives incomplete")
    patient_keys = sorted(labels)
    y = np.array([labels[i] for i in patient_keys])
    p = np.array([np.mean(scores[i]) for i in patient_keys])
    report = {"schema_version": 1, "clinical_release": False, "whole_product_trl": 4,
              "generated_at": datetime.now(timezone.utc).isoformat(), "source": "syn21636566",
              "protocol": PROTOCOL.name, "protocol_sha256": digest(PROTOCOL), "patients": len(y),
              "manifest_frames": len(full), "sampled_frames": len(seen), "patient_level_validation": True,
              "histology_correlated_normal_abnormal": True, "malignancy_specific": False,
              "per_center_validation": False, "author_private_test_included": False,
              "frozen_model_sha256": digest(artifact), "source_files": {a: digest(cache/a) for a in ARCHIVES},
              "manifest_sha256": digest(manifest_path), "metrics": {**metrics(y,p), "auc_ci95": auc_interval(y,p)}}
    write_json(DOCS / "ipcl_patient_validation_2026-12-31.json", report)
    print(report, flush=True)
    return report


if __name__ == "__main__":
    from scripts.train_endoscopy_research import EEC_CACHE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=IPCL_CACHE)
    parser.add_argument("--model-dir", type=Path, default=EEC_CACHE / "research_models")
    args = parser.parse_args()
    run(args.cache, args.model_dir)
