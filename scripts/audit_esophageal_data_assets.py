"""Audit locally cached, real esophageal-cancer research data without exposing patient IDs.

This is a provenance/readiness audit, not a clinical validation or a patient-level
export. It deliberately distinguishes clinical cohort snapshots from image assets.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.real_data.cohort import apply_eligibility
from app.services.real_data.sources import (
    fetch_gse53624,
    fetch_icgc_escc,
    fetch_tcga_esca,
)

CACHE = ROOT / "data" / "real_world" / "cache"
IMAGE_SUFFIXES = {".dcm", ".nii", ".nii.gz", ".mha", ".mhd", ".svs", ".tif", ".tiff", ".png", ".jpg", ".jpeg"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _cohort_record(name: str, frame: Any, flow: Dict[str, Any], provenance: Dict[str, Any], cache_name: str) -> Dict[str, Any]:
    cache_path = CACHE / cache_name
    eligible_n = int(flow.get("n_eligible", 0))
    return {
        "cohort": name,
        "status": "cached_real_research_data",
        "parsed_source_records": int(flow.get("n_source", len(frame))),
        "patients_after_protocol_inclusion_rules": eligible_n,
        "excluded_invalid_follow_up_time": int(flow.get("excluded_invalid_follow_up_time", 0)),
        "excluded_missing_vital_status": int(flow.get("excluded_missing_vital_status", 0)),
        "events_after_protocol_inclusion": int(flow.get("n_events", 0)),
        "source": provenance.get("source"),
        "source_url": provenance.get("url"),
        "retrieved_at": provenance.get("retrieved_at"),
        "source_release": provenance.get("data_release"),
        "cache_file": str(cache_path.relative_to(ROOT)).replace("\\", "/"),
        "cache_bytes": cache_path.stat().st_size if cache_path.exists() else None,
        "cache_sha256": sha256_file(cache_path) if cache_path.exists() else None,
        "limitations": {
            "retrospective_public_cohort": True,
            "local_clinical_site_validation": False,
            "patient_identifiers_exported": False,
        },
    }


def build_audit() -> Dict[str, Any]:
    cohorts = []
    frames = []
    fetched = []
    for name, fetcher, cache_name in [
        ("TCGA-ESCA", fetch_tcga_esca, "tcga_esca_gdc_cases.json"),
        ("GSE53624", fetch_gse53624, "gse53624_series_matrix_header.txt"),
        ("ICGC-ESCC", fetch_icgc_escc, "icgc_escc_cbioportal.json"),
    ]:
        frame, provenance = fetcher(cache_dir=CACHE, refresh=False)
        frames.append(frame)
        fetched.append((name, frame, provenance, cache_name))
    import pandas as pd
    combined = pd.concat(frames, ignore_index=True)
    eligible, flow = apply_eligibility(combined)
    for name, frame, provenance, cache_name in fetched:
        cohorts.append(_cohort_record(name, frame, flow.get(name, {}), provenance, cache_name))

    roots = [ROOT / "collected_data", ROOT / "data" / "real_world"]
    image_files = []
    metadata_files = []
    for base in roots:
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            suffix = ".nii.gz" if path.name.lower().endswith(".nii.gz") else path.suffix.lower()
            if suffix in IMAGE_SUFFIXES:
                image_files.append(path)
            elif suffix == ".json" and "metadata" in path.name.lower():
                metadata_files.append(path)

    return {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "product": "INEsCape",
        "purpose": "local data readiness and provenance audit; not clinical validation",
        "cohorts": cohorts,
        "summary": {
            "eligible_records_across_cohorts_not_deduplicated": int(len(eligible)),
            "events_across_cohorts_not_deduplicated": int(eligible["event"].sum()),
            "cohort_count": len(cohorts),
            "local_image_asset_count": len(image_files),
            "metadata_json_count": len(metadata_files),
            "image_model_training_ready": False,
            "local_clinical_validation_complete": False,
        },
        "interpretation": [
            "Cohort counts are cohort-level records after the current product inclusion rules; do not interpret their sum as unique people across studies.",
            "Clinical/survival cohort snapshots are real research data; they are not local-hospital patient data.",
            "Metadata JSON files are not image pixels and do not qualify as an imaging dataset.",
            "A retrospective prognostic module passing its locked protocol does not validate diagnosis, imaging, treatment recommendation, or the full product.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="docs/validation/REAL_DATA_ASSET_AUDIT.json")
    args = parser.parse_args()
    result = build_audit()
    output = ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2))
    print(f"Audit written: {output.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
