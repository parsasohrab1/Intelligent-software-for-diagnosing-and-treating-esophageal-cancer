"""Privacy-conscious DICOM header and pixel-presence QC for acquired IDC assets."""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List


PIXEL_MODALITIES = {"CT", "MR", "PT", "SM", "SEG"}
DIRECT_IDENTIFIER_FIELDS = (
    "PatientName", "PatientBirthDate", "PatientAddress", "PatientTelephoneNumbers",
    "OtherPatientIDs", "PatientComments", "ReferringPhysicianName",
    "PerformingPhysicianName", "OperatorsName",
)


def pseudonym(collection: str, patient_id: str) -> str:
    return hashlib.sha256(f"{collection}:{patient_id}".encode("utf-8")).hexdigest()[:20]


def header_record(ds: Any, collection: str, file_size: int) -> Dict[str, Any]:
    patient_id = str(getattr(ds, "PatientID", "") or "").strip()
    modality = str(getattr(ds, "Modality", "") or "UNKNOWN").upper()
    identity_removed = str(getattr(ds, "PatientIdentityRemoved", "") or "").strip().upper()
    return {
        "collection": collection,
        "subject_key": pseudonym(collection, patient_id) if patient_id else None,
        "series_key": str(getattr(ds, "SeriesInstanceUID", "") or ""),
        "study_key": str(getattr(ds, "StudyInstanceUID", "") or ""),
        "sop_key": str(getattr(ds, "SOPInstanceUID", "") or ""),
        "modality": modality,
        "rows": int(getattr(ds, "Rows", 0) or 0),
        "columns": int(getattr(ds, "Columns", 0) or 0),
        "frames": int(getattr(ds, "NumberOfFrames", 1) or 1),
        "pixel_data_present": "PixelData" in ds,
        "patient_identity_removed": identity_removed or "MISSING",
        "deidentification_method_present": bool(str(getattr(ds, "DeidentificationMethod", "") or "").strip()),
        "identifier_field_presence": [field for field in DIRECT_IDENTIFIER_FIELDS if str(getattr(ds, field, "") or "").strip()],
        "file_size": int(file_size),
    }


def summarize_records(records: List[Dict[str, Any]], unreadable: int = 0) -> Dict[str, Any]:
    by_collection = defaultdict(list)
    by_modality = Counter()
    for record in records:
        by_collection[record["collection"]].append(record)
        by_modality[(record["collection"], record["modality"])] += 1
    duplicate_sops = len(records) - len({r["sop_key"] for r in records if r["sop_key"]})
    summaries = {}
    for collection, items in by_collection.items():
        summaries[collection] = {
            "files": len(items),
            "subjects": len({r["subject_key"] for r in items if r["subject_key"]}),
            "series": len({r["series_key"] for r in items if r["series_key"]}),
            "modalities": dict(Counter(r["modality"] for r in items)),
            "bytes": sum(r["file_size"] for r in items),
            "missing_patient_id": sum(not r["subject_key"] for r in items),
            "missing_series_uid": sum(not r["series_key"] for r in items),
            "missing_sop_uid": sum(not r["sop_key"] for r in items),
            "pixel_data_missing_for_pixel_modalities": sum(
                r["modality"] in PIXEL_MODALITIES and not r["pixel_data_present"] for r in items
            ),
            "invalid_dimensions_for_pixel_modalities": sum(
                r["modality"] in PIXEL_MODALITIES and (r["rows"] <= 0 or r["columns"] <= 0) for r in items
            ),
            "patient_name_present": sum("PatientName" in r["identifier_field_presence"] for r in items),
            "other_direct_identifier_field_present": sum(
                any(f != "PatientName" for f in r["identifier_field_presence"]) for r in items
            ),
            "patient_identity_removed_yes": sum(r["patient_identity_removed"] == "YES" for r in items),
            "patient_identity_removed_no": sum(r["patient_identity_removed"] == "NO" for r in items),
            "patient_identity_removed_missing": sum(r["patient_identity_removed"] == "MISSING" for r in items),
            "deidentification_method_missing": sum(not r["deidentification_method_present"] for r in items),
        }
    identifier_counts = Counter(
        field for record in records for field in record["identifier_field_presence"]
    )
    return {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "files_parsed": len(records),
        "files_unreadable_or_non_dicom": unreadable,
        "duplicate_sop_uid_count": duplicate_sops,
        "collections": summaries,
        "identifier_field_counts": dict(identifier_counts),
        "privacy_note": "No PatientID, PatientName, birth date or raw DICOM UID values are written to this report.",
    }


def scan_dataset(root: Path, max_files: int = 0, progress_every: int = 500) -> Dict[str, Any]:
    try:
        import pydicom
    except ImportError as exc:
        raise RuntimeError("Install pydicom in the active environment before DICOM QC.") from exc
    files = [p for p in root.rglob("*") if p.is_file()]
    if max_files:
        files = files[:max_files]
    records: List[Dict[str, Any]] = []
    unreadable = 0
    for index, path in enumerate(files, 1):
        try:
            relative = path.relative_to(root)
            collection = relative.parts[0] if relative.parts else "unknown"
            ds = pydicom.dcmread(str(path), defer_size="1 MB", force=False)
            records.append(header_record(ds, collection, path.stat().st_size))
        except Exception:
            unreadable += 1
        if progress_every and index % progress_every == 0:
            print(f"scanned={index} parsed={len(records)} unreadable={unreadable}", flush=True)
    return summarize_records(records, unreadable)


def render_markdown(report: Dict[str, Any]) -> str:
    lines = [
        "# INEsCape — DICOM acquisition quality-control report",
        "",
        f"- Generated: {report['generated_at']}",
        f"- Parsed DICOM files: {report['files_parsed']:,}",
        f"- Unreadable/non-DICOM files: {report['files_unreadable_or_non_dicom']:,}",
        f"- Duplicate SOP Instance UIDs: {report['duplicate_sop_uid_count']:,}",
        "",
        "| Collection | Files | Subjects | Series | Modalities | Missing pixel data | Invalid dimensions | PatientName present |",
        "|---|---:|---:|---:|---|---:|---:|---:|",
    ]
    for collection, item in sorted(report["collections"].items()):
        lines.append(
            f"| {collection} | {item['files']:,} | {item['subjects']:,} | {item['series']:,} | "
            f"{', '.join(f'{k}:{v}' for k, v in sorted(item['modalities'].items()))} | "
            f"{item['pixel_data_missing_for_pixel_modalities']:,} | "
            f"{item['invalid_dimensions_for_pixel_modalities']:,} | {item['patient_name_present']:,} |"
        )
    lines += [
        "",
        "## Privacy and label limitations",
        "",
        "The report contains only pseudonymous subject keys internally and aggregate counts externally; it does not export raw patient identifiers or DICOM UIDs. Presence of direct-identifier fields is counted, never their values. Any non-zero direct-identifier count or missing de-identification evidence requires manual review before broader use.",
        "",
        "DICOM readability and pixel-data presence do not establish clinical labels, diagnosis accuracy, or model eligibility. Structured reports and segmentation objects must be interpreted with their source documentation.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="directory containing downloaded IDC collection folders")
    parser.add_argument("--output-dir", type=Path, help="defaults to <root>/quality_control")
    parser.add_argument("--max-files", type=int, default=0)
    args = parser.parse_args()
    root = args.root.expanduser().resolve()
    output = (args.output_dir or (root / "quality_control")).resolve()
    output.mkdir(parents=True, exist_ok=True)
    report = scan_dataset(root, max_files=args.max_files)
    (output / "dicom_qc_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (output / "dicom_qc_report.md").write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("files_parsed", "files_unreadable_or_non_dicom", "duplicate_sop_uid_count", "collections")}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
