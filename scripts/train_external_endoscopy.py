"""Fine-tune on source masks + real normal images; test independent UGIAD labels."""
import argparse
import copy
import hashlib
import io
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

import numpy as np
import torch
from PIL import Image
from sklearn.metrics import confusion_matrix, roc_auc_score
import torch.nn.functional as F

from app.services.real_data.additional_sources import digest, download_locked, provenance
from app.services.real_data.external_sources import EXTERNAL_CACHE, EXTERNAL_IMAGING
from scripts.train_endoscopy_cnn import MiniUNet, loss_fn, probs, load
from scripts.train_endoscopy_research import EEC, EEC_CACHE, SIZE, scores
from scripts.train_molecular_research import DOCS, wilson, write_json

PROTOCOL = DOCS / "EXTERNAL_ENDOSCOPY_PROTOCOL_2026-12-31.md"
PIXEL_THRESHOLD = .35
AREA_THRESHOLD = .05
BASELINE_SHA = "d1e4c287280c54acee56989886931854ee5e203c1b1b6d77941ce3ffe7359633"


def read_rgb(z, member):
    if member.file_size > 30_000_000:
        raise ValueError("Unexpected large image")
    with Image.open(io.BytesIO(z.read(member))) as im:
        rgb = np.asarray(im.convert("RGB").resize((SIZE, SIZE), Image.Resampling.BILINEAR), dtype=np.uint8)
    return np.moveaxis(rgb.astype(np.float32) / 255, -1, 0), hashlib.sha256(rgb.tobytes()).hexdigest()


def normal_frames(z, known):
    candidates = [i for i in z.infolist() if not i.is_dir()
                  and PurePosixPath(i.filename).parent.name == "Normal esophagus"
                  and PurePosixPath(i.filename).suffix.lower() in {".jpg", ".jpeg", ".png"}]
    if len(candidates) != 140:
        raise ValueError("Unexpected GastroVision normal-esophagus count")
    out = []
    for member in sorted(candidates, key=lambda i: i.filename):
        image, fingerprint = read_rgb(z, member)
        if fingerprint in known:
            continue
        known.add(fingerprint)
        out.append(image)
    return torch.from_numpy(np.stack(out)), len(candidates) - len(out)


def ugiad_frames(z, known):
    # Author's official test_fastugi.py uses disease/anatomy filenames.
    expected = {"esophagus": {0: 98, 1: 222}, "squamocolumnar_junction": {0: 96, 1: 35}}
    classes = {"normal": 0, "esophageal_neoplasm": 1}
    by_group = {k: [] for k in expected}
    for member in z.infolist():
        p = PurePosixPath(member.filename)
        if member.is_dir() or p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".bmp"}:
            continue
        if p.parent.name in expected and p.parent.parent.name in classes:
            by_group[p.parent.name].append((member, classes[p.parent.parent.name]))
    outputs = {}
    for group, items in by_group.items():
        counts = {n: sum(y == n for _, y in items) for n in (0, 1)}
        if counts != expected[group]:
            raise ValueError(f"Unexpected UGIAD {group} count {counts}")
        x, y, seen = [], [], {}
        duplicate = 0
        for member, lab in sorted(items, key=lambda q: q[0].filename):
            image, fingerprint = read_rgb(z, member)
            if fingerprint in seen:
                if seen[fingerprint] != lab:
                    raise ValueError("Conflicting duplicate UGIAD labels")
                duplicate += 1
                continue
            seen[fingerprint] = lab
            if fingerprint in known:
                duplicate += 1
                continue
            known.add(fingerprint)
            x.append(image)
            y.append(lab)
        outputs[group] = (torch.from_numpy(np.stack(x)), np.asarray(y), duplicate, counts)
    return outputs


def area_scores(model, x):
    return (probs(model, x) >= PIXEL_THRESHOLD).mean((1, 2, 3))


def image_metrics(y, area):
    pred = area >= AREA_THRESHOLD
    tn, fp, fn, tp = [int(v) for v in confusion_matrix(y, pred, labels=[0, 1]).ravel()]
    if (tp + fn) == 0 or (tn + fp) == 0:
        raise ValueError("Missing reference class")
    return {"n": len(y), "positive": tp+fn, "negative": tn+fp,
            "roc_auc": float(roc_auc_score(y, area)),
            "accuracy": (tp+tn)/len(y), "sensitivity": tp/(tp+fn),
            "specificity": tn/(tn+fp), "sensitivity_ci95": wilson(tp,tp+fn),
            "specificity_ci95": wilson(tn,tn+fp),
            "confusion": {"tn":tn,"fp":fp,"fn":fn,"tp":tp}}


def fingerprint_tensor(t):
    return {hashlib.sha256(np.rint(a.numpy().transpose(1, 2, 0)*255).astype(np.uint8).tobytes()).hexdigest()
            for a in t}


def restore(p):
    if digest(p) != BASELINE_SHA:
        raise ValueError("Baseline checkpoint checksum mismatch")
    a = json.loads(p.read_text())
    if a["format"] != "MiniUNet-v1" or a["clinical_release"] is not False or a["threshold"] != PIXEL_THRESHOLD:
        raise ValueError("Invalid baseline checkpoint")
    model = MiniUNet()
    expected = model.state_dict()
    model.load_state_dict({k: torch.tensor(v, dtype=expected[k].dtype) for k,v in a["state_dict"].items()})
    return model


def run(cache, eec_cache, download=False):
    torch.manual_seed(42)
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    eec_path = download_locked("EEC.zip", eec_cache, download=download, sources=EEC)
    gastro = download_locked("Gastrovision.zip", cache, download=download, sources=EXTERNAL_IMAGING)
    ugiad = download_locked("UGIAD.zip", cache, download=download, sources=EXTERNAL_IMAGING)
    baseline = restore(eec_cache/"research_models"/"eec_cnn_research_model.json")
    model = copy.deepcopy(baseline)
    with zipfile.ZipFile(eec_path) as z:
        seen = set()
        x, y, train_duplicates = load(z, "train", seen)
        xv, yv, val_duplicates = load(z, "val", seen)
        xt, yt, test_duplicates = load(z, "test", seen)
    known = fingerprint_tensor(x) | fingerprint_tensor(xv) | fingerprint_tensor(xt)
    with zipfile.ZipFile(gastro) as z:
        xn, normal_duplicates = normal_frames(z, known)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.0003, weight_decay=.0001)
    rng = torch.Generator().manual_seed(42)
    history, best, chosen, state = [], -1., None, None
    for ep in range(1, 5):
        model.train()
        losses = []
        for ix in torch.randperm(len(x), generator=rng).split(24):
            negative = torch.randint(len(xn), (8,), generator=rng)
            a, b, n = x[ix], y[ix], xn[negative]
            flip = torch.rand(len(ix), generator=rng) < .5
            a[flip], b[flip] = a[flip].flip(-1), b[flip].flip(-1)
            optimizer.zero_grad()
            output = model(torch.cat([a,n]))
            pos, neg = output[:len(a)], output[len(a):]
            loss = loss_fn(pos,b) + F.binary_cross_entropy_with_logits(neg, torch.zeros_like(neg))
            loss.backward()
            optimizer.step()
            losses.append(float(loss.detach()))
        val = scores(yv.numpy().ravel(), probs(model,xv).ravel(), len(xv), PIXEL_THRESHOLD)
        history.append({"epoch": ep,"mean_loss":float(np.mean(losses)), "val_mean_dice":val["mean_dice"]})
        print(history[-1], flush=True)
        if val["mean_dice"] > best:
            best, chosen, state = val["mean_dice"], ep, copy.deepcopy(model.state_dict())
    model.load_state_dict(state)
    # UGIAD loaded only after checkpoint fixed.
    external = {}
    with zipfile.ZipFile(ugiad) as z:
        cohorts = ugiad_frames(z, known)
    for name,(u, labels, excluded, counts) in cohorts.items():
        base = image_metrics(labels, area_scores(baseline,u))
        new = image_metrics(labels, area_scores(model,u))
        gates = {k: new[k] >= v for k,v in (("roc_auc", .75),("sensitivity", .70),("specificity", .70))}
        external[name] = {"original_counts":counts,"duplicate_exclusions":excluded,
                          "baseline":base,"fine_tuned":new,"research_gates":gates,
                          "all_gates_passed":all(gates.values())}
    old_test = scores(yt.numpy().ravel(), probs(baseline,xt).ravel(),len(xt),PIXEL_THRESHOLD)
    new_test = scores(yt.numpy().ravel(), probs(model,xt).ravel(),len(xt),PIXEL_THRESHOLD)
    artifact = {"format":"MiniUNet-v1","input_size":SIZE,"clinical_release":False,
                "intended_use":"research image lesion localization","threshold":PIXEL_THRESHOLD,
                "state_dict":{k:v.cpu().tolist() for k,v in state.items()}}
    mp = eec_cache/"research_models"/"eec_external_finetune_research_model.json"
    write_json(mp,artifact)
    reread = MiniUNet()
    reread.load_state_dict({k:torch.tensor(v,dtype=state[k].dtype) for k,v in json.loads(mp.read_text())["state_dict"].items()})
    if not np.allclose(probs(reread,xt),probs(model,xt),atol=1e-6):
        raise ValueError("Artifact replay mismatch")
    report = {"schema_version":1,"clinical_release":False,"whole_product_trl":4,
              "generated_at":datetime.now(timezone.utc).isoformat(),"protocol":PROTOCOL.name,
              "protocol_sha256":digest(PROTOCOL),"independent_image_cohort":True,
              "patient_level_validation":False,"malignancy_histology_confirmed":False,
              "source_training_frames":len(x),"weak_normal_training_frames":len(xn),
              "source_validation_frames":len(xv),"normal_duplicate_exclusions":normal_duplicates,
              "source_duplicates":{"train":train_duplicates,"val":val_duplicates,"test":test_duplicates},
              "pixel_threshold":PIXEL_THRESHOLD,"area_threshold":AREA_THRESHOLD,
              "model_selection":"EEC validation Dice; UGIAD never used for training or selection",
              "history":history,"selected_epoch":chosen,"source_validation_dice":best,
              "original_source_test_reuse":{"baseline":old_test,"fine_tuned":new_test},
              "external":external,"baseline_sha256":BASELINE_SHA,
              "artifact":{"file":mp.name,"sha256":digest(mp),"verified_replay":True,"private_cache":True},
              "sources":[provenance(gastro,EXTERNAL_IMAGING),provenance(ugiad,EXTERNAL_IMAGING),provenance(eec_path,EEC)],
              "limitations":["Independent image source but no patient/site IDs or malignant histology labels.",
                             "Normal vs esophageal neoplasm is not proven cancer vs healthy patients.",
                             "Weak-negative source labels; possible center-related shortcuts.",
                             "No clinical release, no operational clinical validation."]}
    write_json(DOCS/"external_endoscopy_validation_2026-12-31.json",report)
    print(json.dumps(external,indent=2),flush=True)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=EXTERNAL_CACHE)
    p.add_argument("--eec-cache", type=Path, default=EEC_CACHE)
    p.add_argument("--download",action="store_true")
    a=p.parse_args()
    run(a.cache,a.eec_cache,a.download)
