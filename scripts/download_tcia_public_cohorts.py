"""Inventory and download public TCIA DICOM series with explicit CC-BY licenses.

Patient images and acquisition manifests are written outside the Git repository.
No clinical labels are inferred from collection membership.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import Any, Dict, Iterable, List, Optional, Tuple

import requests

API = "https://services.cancerimagingarchive.net/nbia-api/services/v1"
COLLECTIONS = ("TCGA-ESCA", "CMB-GEC")
ALLOWED_LICENSES = {
    "Creative Commons Attribution 3.0 Unported License",
    "Creative Commons Attribution 4.0 International License",
}
DEFAULT_ROOT = Path.home() / "Documents" / "INEsCape-Research-Data" / "imaging"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pseudonym(collection: str, patient_id: str) -> str:
    return hashlib.sha256(f"{collection}:{patient_id}".encode("utf-8")).hexdigest()[:20]


def fetch_series(collection: str, timeout: int = 90) -> List[Dict[str, Any]]:
    response = requests.get(
        f"{API}/getSeries",
        params={"Collection": collection, "format": "json"},
        timeout=timeout,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list):
        raise RuntimeError(f"Unexpected TCIA response for {collection}: {type(payload).__name__}")
    return payload


def summarize(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    licensed = [r for r in rows if r.get("LicenseName") in ALLOWED_LICENSES]
    return {
        "series": len(rows),
        "eligible_series": len(licensed),
        "subjects": len({r.get("PatientID") for r in licensed if r.get("PatientID")}),
        "images": sum(int(r.get("ImageCount") or 0) for r in licensed),
        "bytes": sum(int(r.get("FileSize") or 0) for r in licensed),
        "modalities": dict(Counter(r.get("Modality", "UNKNOWN") for r in licensed)),
        "licenses": dict(Counter(r.get("LicenseName", "UNKNOWN") for r in rows)),
        "excluded_series": len(rows) - len(licensed),
    }


def safe_extract(zip_path: Path, destination: Path) -> int:
    destination.mkdir(parents=True, exist_ok=True)
    root = destination.resolve()
    with zipfile.ZipFile(zip_path) as archive:
        members = archive.infolist()
        for member in members:
            candidate = (root / PurePosixPath(member.filename)).resolve()
            try:
                candidate.relative_to(root)
            except ValueError as exc:
                raise ValueError(f"Unsafe archive member path: {member.filename!r}") from exc
            if PurePosixPath(member.filename).is_absolute() or ".." in PurePosixPath(member.filename).parts:
                raise ValueError(f"Unsafe archive member path: {member.filename!r}")
        if archive.testzip() is not None:
            raise zipfile.BadZipFile("CRC check failed")
        archive.extractall(destination)
    return sum(1 for p in destination.rglob("*") if p.is_file())


def download_one(row: Dict[str, Any], collection: str, root: Path, retries: int = 3) -> Dict[str, Any]:
    patient = str(row.get("PatientID") or "")
    series_uid = str(row.get("SeriesInstanceUID") or "")
    if not patient or not series_uid:
        raise ValueError("TCIA series row is missing PatientID or SeriesInstanceUID")
    if row.get("LicenseName") not in ALLOWED_LICENSES:
        raise PermissionError(f"License not in allow-list for series {series_uid}")
    subject_key = pseudonym(collection, patient)
    series_key = hashlib.sha256(series_uid.encode("utf-8")).hexdigest()[:24]
    series_dir = root / "dicom" / collection / subject_key / series_key
    zip_dir = root / "archives" / collection / subject_key
    zip_dir.mkdir(parents=True, exist_ok=True)
    zip_path = zip_dir / f"{series_key}.zip"
    extracted_count = sum(1 for p in series_dir.rglob("*") if p.is_file()) if series_dir.exists() else 0
    if zip_path.is_file() and extracted_count:
        return {
            "collection": collection, "subject_key": subject_key, "study_key": hashlib.sha256(str(row.get("StudyInstanceUID", "")).encode()).hexdigest()[:24],
            "series_key": series_key, "series_uid": series_uid, "modality": row.get("Modality"),
            "image_count_reported": int(row.get("ImageCount") or 0), "bytes_reported": int(row.get("FileSize") or 0),
            "license": row.get("LicenseName"), "license_uri": row.get("LicenseURI"),
            "zip_path": str(zip_path.relative_to(root)), "sha256": sha256_file(zip_path),
            "download_status": "already_present", "extracted_files": extracted_count,
        }

    last_error = None
    for attempt in range(1, retries + 1):
        part = zip_path.with_suffix(".zip.part")
        try:
            with requests.get(
                f"{API}/getImage",
                params={"SeriesInstanceUID": series_uid},
                stream=True,
                timeout=(30, 240),
            ) as response:
                response.raise_for_status()
                content_type = response.headers.get("content-type", "").lower()
                if "zip" not in content_type and "octet-stream" not in content_type:
                    raise RuntimeError(f"Unexpected content type: {content_type}")
                with part.open("wb") as stream:
                    for chunk in response.iter_content(chunk_size=1024 * 1024):
                        if chunk:
                            stream.write(chunk)
            if not zipfile.is_zipfile(part):
                raise zipfile.BadZipFile("Response is not a valid ZIP archive")
            os.replace(part, zip_path)
            count = safe_extract(zip_path, series_dir)
            return {
                "collection": collection, "subject_key": subject_key, "study_key": hashlib.sha256(str(row.get("StudyInstanceUID", "")).encode()).hexdigest()[:24],
                "series_key": series_key, "series_uid": series_uid, "modality": row.get("Modality"),
                "image_count_reported": int(row.get("ImageCount") or 0), "bytes_reported": int(row.get("FileSize") or 0),
                "license": row.get("LicenseName"), "license_uri": row.get("LicenseURI"),
                "zip_path": str(zip_path.relative_to(root)), "sha256": sha256_file(zip_path),
                "download_status": "downloaded", "extracted_files": count,
            }
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            try:
                part.unlink(missing_ok=True)
            except OSError:
                pass
            if attempt < retries:
                time.sleep(2 ** attempt)
    raise RuntimeError(last_error or "unknown download error")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collections", default=",".join(COLLECTIONS))
    parser.add_argument("--data-root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--max-series", type=int, default=0, help="limit for smoke tests; 0 means all eligible series")
    parser.add_argument("--download", action="store_true", help="actually download; otherwise inventory only")
    args = parser.parse_args()
    if args.workers < 1 or args.workers > 8:
        parser.error("--workers must be between 1 and 8")

    root = args.data_root.expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    all_rows: List[Tuple[str, Dict[str, Any]]] = []
    summaries: Dict[str, Any] = {}
    raw_metadata: Dict[str, Any] = {}
    for collection in [c.strip() for c in args.collections.split(",") if c.strip()]:
        if collection not in COLLECTIONS:
            raise ValueError(f"Collection not allow-listed: {collection}")
        rows = fetch_series(collection)
        raw_metadata[collection] = rows
        summaries[collection] = summarize(rows)
        eligible = [r for r in rows if r.get("LicenseName") in ALLOWED_LICENSES]
        if args.max_series:
            eligible = eligible[:args.max_series]
        all_rows.extend((collection, row) for row in eligible)

    (root / "source_inventory.json").write_text(
        json.dumps({"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sources": summaries}, indent=2),
        encoding="utf-8",
    )
    # Raw API metadata can contain provider subject identifiers; keep it in the external data area only.
    metadata_dir = root / "provider_metadata"
    metadata_dir.mkdir(exist_ok=True)
    for collection, rows in raw_metadata.items():
        (metadata_dir / f"{collection}_series.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")

    print(json.dumps({"data_root": str(root), "sources": summaries, "selected_series": len(all_rows), "download_enabled": args.download}, indent=2))
    if not args.download:
        print("Inventory-only run. Pass --download to acquire all allow-listed public series.")
        return 0

    results: List[Dict[str, Any]] = []
    errors: List[Dict[str, str]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        future_map = {pool.submit(download_one, row, collection, root): (collection, row) for collection, row in all_rows}
        for future in concurrent.futures.as_completed(future_map):
            collection, row = future_map[future]
            try:
                result = future.result()
                results.append(result)
                print(f"OK {collection} {result['series_key']} {result['download_status']} files={result['extracted_files']}", flush=True)
            except Exception as exc:
                errors.append({"collection": collection, "series_uid_hash": hashlib.sha256(str(row.get("SeriesInstanceUID", "")).encode()).hexdigest()[:24], "error": f"{type(exc).__name__}: {exc}"})
                print(f"ERROR {collection}: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)

    results.sort(key=lambda r: (r["collection"], r["subject_key"], r["series_key"]))
    acquisition = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "data_root": str(root),
        "results": results,
        "errors": errors,
        "completed": len(results),
        "failed": len(errors),
    }
    (root / "acquisition_manifest.json").write_text(json.dumps(acquisition, indent=2), encoding="utf-8")
    print(json.dumps({"completed": len(results), "failed": len(errors), "data_root": str(root)}, indent=2))
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
