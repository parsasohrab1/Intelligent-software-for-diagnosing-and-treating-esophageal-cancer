"""Validate a de-identified imaging intake manifest before model development."""
from __future__ import annotations
import argparse, hashlib, json, re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "data" / "real_world" / "imaging_sources_registry.json"
HEX64 = re.compile(r"^[a-fA-F0-9]{64}$")
FORBIDDEN_KEYS = {"patient_name", "patient_id", "submitter_id", "subject_id", "name", "date_of_birth", "dob", "address", "phone", "email", "mrn", "medical_record_number", "accession_number", "national_id"}
VALID_SPLITS = {"train", "validation", "test", "external_test", "excluded"}
VALID_ACCESS = {"public_verified", "controlled_authorized"}
VALID_QC = {"pending", "pass", "fail", "not_applicable"}

def _walk_keys(value: Any):
    if isinstance(value, dict):
        for key, child in value.items():
            yield str(key).lower()
            yield from _walk_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_keys(child)

def validate_manifest(manifest: Dict[str, Any], registry: Dict[str, Any], image_root: Optional[Path] = None, verify_hashes: bool = False) -> List[str]:
    errors: List[str] = []
    if not isinstance(manifest, dict):
        return ["manifest must be a JSON object"]
    if manifest.get("schema_version") != "1.0":
        errors.append("schema_version must be '1.0'")
    records = manifest.get("records")
    if not isinstance(records, list):
        return errors + ["records must be a JSON array"]
    forbidden = sorted(set(_walk_keys(manifest)) & FORBIDDEN_KEYS)
    if forbidden:
        errors.append("potential direct-identifier fields are forbidden: " + ", ".join(forbidden))
    registered = {item.get("id") for item in registry.get("sources", [])}
    seen_series, subject_splits, source_splits = set(), defaultdict(set), defaultdict(set)
    required = ("source_id", "subject_key", "study_key", "series_key", "modality", "anatomy", "histology", "diagnosis_label", "label_source", "relative_path", "sha256", "access_status", "license_id", "permission_verified", "intended_use", "split", "qc_status")
    for index, record in enumerate(records):
        p = f"records[{index}]"
        if not isinstance(record, dict):
            errors.append(f"{p} must be an object")
            continue
        missing = [key for key in required if key not in record]
        if missing:
            errors.append(f"{p} missing fields: {', '.join(missing)}")
            continue
        source_id = record["source_id"]
        if source_id not in registered:
            errors.append(f"{p}.source_id is not present in the source registry")
        for key in ("subject_key", "study_key", "series_key", "modality", "anatomy", "histology", "diagnosis_label", "label_source", "license_id"):
            if not isinstance(record[key], str) or not record[key].strip():
                errors.append(f"{p}.{key} must be a non-empty string")
        split = record["split"]
        if split not in VALID_SPLITS:
            errors.append(f"{p}.split must be one of {sorted(VALID_SPLITS)}")
        if record["access_status"] not in VALID_ACCESS:
            errors.append(f"{p}.access_status must be one of {sorted(VALID_ACCESS)}")
        if record["permission_verified"] is not True:
            errors.append(f"{p} is blocked: permission_verified must be true")
        uses = record["intended_use"]
        if not isinstance(uses, list) or not uses:
            errors.append(f"{p}.intended_use must be a non-empty array")
        elif any(use not in {"ingestion_qc", "research_training", "research_validation"} for use in uses):
            errors.append(f"{p}.intended_use contains an unsupported use")
        if record["qc_status"] not in VALID_QC:
            errors.append(f"{p}.qc_status must be one of {sorted(VALID_QC)}")
        if not isinstance(record["sha256"], str) or not HEX64.fullmatch(record["sha256"]):
            errors.append(f"{p}.sha256 must be a 64-character hexadecimal digest")
        rel = record["relative_path"]
        if not isinstance(rel, str) or not rel.strip():
            errors.append(f"{p}.relative_path must be a non-empty storage-relative path")
        elif Path(rel).is_absolute() or ".." in Path(rel).parts or Path(rel).drive:
            errors.append(f"{p}.relative_path must be relative and cannot traverse parent directories")
        key = (source_id, record["subject_key"], record["study_key"], record["series_key"])
        if key in seen_series:
            errors.append(f"{p} duplicates a source/subject/study/series key")
        seen_series.add(key)
        if split != "excluded" and isinstance(record["subject_key"], str):
            subject_splits[(source_id, record["subject_key"])].add(split)
            source_splits[source_id].add(split)
        if image_root is not None and isinstance(rel, str):
            root, candidate = image_root.resolve(), (image_root / rel).resolve()
            if root not in candidate.parents and candidate != root:
                errors.append(f"{p}.relative_path escapes the configured image root")
            elif not candidate.is_file():
                errors.append(f"{p}.relative_path does not exist under image root")
            elif verify_hashes and HEX64.fullmatch(str(record["sha256"])):
                digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
                if digest.lower() != record["sha256"].lower():
                    errors.append(f"{p}.sha256 does not match the stored asset")
    for (source_id, subject_key), splits in subject_splits.items():
        if len(splits) > 1:
            errors.append(f"patient-level leakage: subject_key {subject_key!r} in source {source_id!r} appears in splits {sorted(splits)}")
    for source_id, splits in source_splits.items():
        if "external_test" in splits and splits - {"external_test", "excluded"}:
            errors.append(f"source {source_id!r} mixes external_test with development splits")
    return errors

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--registry", type=Path, default=REGISTRY)
    parser.add_argument("--image-root", type=Path)
    parser.add_argument("--verify-hashes", action="store_true")
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    registry = json.loads(args.registry.read_text(encoding="utf-8-sig"))
    errors = validate_manifest(manifest, registry, args.image_root, args.verify_hashes)
    if errors:
        print(json.dumps({"status": "BLOCKED", "error_count": len(errors), "errors": errors}, indent=2, ensure_ascii=False))
        return 1
    print(json.dumps({"status": "PASS", "record_count": len(manifest["records"]), "note": "Mechanical manifest checks only; not clinical validation."}, indent=2, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
