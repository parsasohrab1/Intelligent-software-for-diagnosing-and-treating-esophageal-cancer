"""Train a research-only endoscopy image classifier from a permissioned CSV manifest.

This script does not identify cancer unless the supplied expert labels actually encode
histopathology-confirmed cancer. HyperKvasir labels are not esophageal-cancer labels.
"""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
from typing import Dict, List
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset

REQUIRED = {"source_id", "subject_key", "relative_path", "diagnosis_label", "label_source", "anatomy", "modality", "split", "permission_verified", "qc_status", "sha256"}
SPLITS = {"train", "validation", "test", "external_test"}
HEX64 = re.compile(r"^[0-9a-fA-F]{64}$")
FORBIDDEN = {"patient_id", "patient_name", "mrn", "medical_record_number", "dob", "date_of_birth", "accession_number", "national_id"}

def validate_manifest(frame: pd.DataFrame, image_root: Path, verify_hashes: bool = True) -> List[str]:
    errors: List[str] = []
    missing = sorted(REQUIRED - set(frame.columns))
    if missing:
        return [f"missing columns: {', '.join(missing)}"]
    if frame.empty:
        return ["manifest contains no records"]
    if FORBIDDEN.intersection(str(c).lower() for c in frame.columns):
        errors.append("direct patient identifier columns are forbidden")
    if frame[list(REQUIRED)].isnull().any().any():
        errors.append("required manifest fields contain null values")
    if not frame["permission_verified"].map(lambda x: str(x).lower() in {"true", "1", "yes"}).all():
        errors.append("all records require permission_verified=true")
    if not (frame["qc_status"].astype(str) == "pass").all():
        errors.append("all records must pass image QC")
    if not frame["anatomy"].astype(str).str.lower().isin({"esophagus", "oesophagus"}).all():
        errors.append("this product-specific trainer accepts esophageal images only")
    if not set(frame["split"].astype(str)).issubset(SPLITS):
        errors.append(f"split must be one of {sorted(SPLITS)}")
    if not frame["sha256"].astype(str).map(lambda x: bool(HEX64.fullmatch(x))).all():
        errors.append("every image requires a 64-character SHA-256 digest")
    if frame.duplicated(["source_id", "subject_key", "relative_path"]).any():
        errors.append("duplicate source/patient/image records found")
    dev = frame[frame["split"].isin(["train", "validation", "test"])]
    ext = frame[frame["split"] == "external_test"]
    if dev.empty or ext.empty:
        errors.append("both development and independent external_test rows are required")
    if not set(dev["source_id"]).isdisjoint(set(ext["source_id"])):
        errors.append("external_test source must be independent from development sources")
    for _, group in frame.groupby("subject_key"):
        if group["split"].nunique() > 1:
            errors.append("patient-level leakage: one subject_key occurs in multiple splits")
            break
    root = image_root.resolve()
    for row in frame.itertuples(index=False):
        rel = Path(str(row.relative_path))
        if rel.is_absolute() or ".." in rel.parts or rel.drive:
            errors.append(f"unsafe relative_path: {row.relative_path}")
            continue
        path = (root / rel).resolve()
        if root not in path.parents:
            errors.append(f"image path escapes image_root: {row.relative_path}")
            continue
        if not path.is_file():
            errors.append(f"image file does not exist: {row.relative_path}")
            continue
        if verify_hashes:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest.lower() != str(row.sha256).lower():
                errors.append(f"SHA-256 mismatch: {row.relative_path}")
    return sorted(set(errors))

class EndoscopyDataset(Dataset):
    def __init__(self, frame: pd.DataFrame, image_root: Path, class_to_idx: Dict[str, int], size: int):
        self.frame, self.image_root, self.class_to_idx, self.size = frame.reset_index(drop=True), image_root, class_to_idx, size
    def __len__(self):
        return len(self.frame)
    def __getitem__(self, index):
        row = self.frame.iloc[index]
        with Image.open(self.image_root / str(row["relative_path"])) as im:
            array = np.asarray(im.convert("RGB").resize((self.size, self.size)), dtype=np.float32) / 255.0
        return torch.from_numpy(array).permute(2, 0, 1), self.class_to_idx[str(row["diagnosis_label"])]

class SmallCNN(nn.Module):
    def __init__(self, n_classes: int):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(3, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(64, 128, 3, padding=1), nn.BatchNorm2d(128), nn.ReLU(), nn.MaxPool2d(2),
            nn.AdaptiveAvgPool2d((1, 1)))
        self.classifier = nn.Linear(128, n_classes)
    def forward(self, x):
        return self.classifier(self.features(x).flatten(1))

def evaluate(model, loader, device, labels):
    model.eval()
    truth, pred = [], []
    with torch.no_grad():
        for images, targets in loader:
            pred.extend(model(images.to(device)).argmax(1).cpu().numpy().tolist())
            truth.extend(targets.numpy().tolist())
    return {"n_images": len(truth), "accuracy": float(accuracy_score(truth, pred)),
            "macro_f1": float(f1_score(truth, pred, average="macro", zero_division=0)),
            "labels": labels, "confusion_matrix": confusion_matrix(truth, pred, labels=list(range(len(labels)))).tolist(),
            "classification_report": classification_report(truth, pred, labels=list(range(len(labels))), target_names=labels, output_dict=True, zero_division=0)}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--image-root", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--image-size", type=int, default=224)
    parser.add_argument("--skip-hash-check", action="store_true")
    args = parser.parse_args()
    frame = pd.read_csv(args.manifest)
    errors = validate_manifest(frame, args.image_root, verify_hashes=not args.skip_hash_check)
    if errors:
        print(json.dumps({"status": "BLOCKED", "errors": errors}, indent=2))
        return 2
    train, val = frame[frame.split == "train"], frame[frame.split == "validation"]
    test, external = frame[frame.split == "test"], frame[frame.split == "external_test"]
    classes = sorted(frame.diagnosis_label.astype(str).unique())
    if len(classes) < 2 or train.diagnosis_label.nunique() < 2 or min(train.diagnosis_label.value_counts()) < 10:
        print(json.dumps({"status": "BLOCKED", "reason": "at least two classes and 10 training images per class are required"}))
        return 2
    if val.empty or test.empty or external.empty:
        print(json.dumps({"status": "BLOCKED", "reason": "train, validation, internal test and independent external test are required"}))
        return 2
    class_to_idx = {name: idx for idx, name in enumerate(classes)}
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    loaders = {name: DataLoader(EndoscopyDataset(part, args.image_root, class_to_idx, args.image_size), batch_size=args.batch_size, shuffle=(name == "train"))
               for name, part in [("train", train), ("validation", val), ("test", test), ("external_test", external)]}
    model, optimizer, criterion = SmallCNN(len(classes)).to(device), None, nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    best_loss, best_state = float("inf"), None
    for _ in range(args.epochs):
        model.train()
        for images, targets in loaders["train"]:
            images, targets = images.to(device), targets.to(device)
            optimizer.zero_grad()
            loss = criterion(model(images), targets)
            loss.backward()
            optimizer.step()
        model.eval()
        losses = []
        with torch.no_grad():
            for images, targets in loaders["validation"]:
                losses.append(float(criterion(model(images.to(device)), targets.to(device)).item()))
        val_loss = float(np.mean(losses)) if losses else float("inf")
        if val_loss < best_loss:
            best_loss, best_state = val_loss, {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    if best_state is None:
        raise RuntimeError("training did not produce a valid checkpoint")
    model.load_state_dict(best_state)
    metrics = {"product": "INEsCape", "model_type": "research_only_endoscopy_image_classifier", "classes": classes,
               "best_validation_loss": best_loss, "internal_test": evaluate(model, loaders["test"], device, classes),
               "external_test": evaluate(model, loaders["external_test"], device, classes),
               "external_test_sources": sorted(external.source_id.astype(str).unique().tolist()),
               "development_sources": sorted(frame[frame.split != "external_test"].source_id.astype(str).unique().tolist()),
               "patient_level_split_checked": True, "permission_gate_passed": True, "clinical_release_eligible": False,
               "warning": "Research metrics only. Labels are exactly those in the supplied manifest; this does not establish cancer-detection performance or clinical validity."}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "classes": classes, "image_size": args.image_size}, args.output_dir / "endoscopy_research_model.pt")
    (args.output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps({"status": "RESEARCH_TRAINING_COMPLETE", "metrics": str(args.output_dir / "metrics.json"), "clinical_release_eligible": False}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
