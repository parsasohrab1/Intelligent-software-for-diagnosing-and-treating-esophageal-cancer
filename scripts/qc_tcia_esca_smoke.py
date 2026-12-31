"""Acquire and decode one licensed real CT series, not a cancer image classifier."""
import argparse
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
import urllib.request
import zipfile

import numpy as np
import pydicom

from scripts.qc_dicom_dataset import header_record, summarize_records

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT/"data"/"real_world"/"imaging"
API = "https://services.cancerimagingarchive.net/nbia-api/services/v1"
COLLECTION = "TCGA-ESCA"
UID = "1.3.6.1.4.1.14519.5.2.1.6354.4026.965018503860181021682177136522"
LICENSE = "Creative Commons Attribution 3.0 Unported License"


def run(cache: Path, download: bool):
    cache.mkdir(parents=True, exist_ok=True)
    metadata_path = cache/"tcia_tcga_esca_series.json"
    archive_path = cache/"tcia_esca_ct_smoke.zip"
    meta_url = f"{API}/getSeries?Collection=TCGA-ESCA&format=json"
    image_url = f"{API}/getImage?SeriesInstanceUID={UID}"
    for path, url in [(metadata_path, meta_url), (archive_path, image_url)]:
        if not path.exists():
            if not download:
                raise FileNotFoundError(f"{path}; run --download")
            # Read bounded content; do not allow unbounded series acquisition.
            with urllib.request.urlopen(url, timeout=120) as source:
                data = source.read(40*1024*1024+1)
            if len(data) > 40*1024*1024:
                raise ValueError("Unexpectedly large smoke series")
            part = path.with_suffix(path.suffix+".part")
            part.write_bytes(data)
            part.replace(path)
    metadata = json.loads(metadata_path.read_text())
    row, = [r for r in metadata if r.get("SeriesInstanceUID") == UID]
    if row["LicenseName"] != LICENSE or row["Modality"] != "CT":
        raise ValueError("License or modality changed")
    records, decoded, burn_in_unknown = [], 0, 0
    with zipfile.ZipFile(archive_path) as z:
        if z.testzip() is not None:
            raise ValueError("Corrupt archive")
        members = [m for m in z.infolist() if m.filename.lower().endswith(".dcm")]
        if len(members) != int(row["ImageCount"]):
            raise ValueError("Unexpected DICOM count")
        for member in members:
            if member.file_size > 10*1024*1024:
                raise ValueError("Unexpected DICOM file size")
            ds = pydicom.dcmread(io.BytesIO(z.read(member)))
            record = header_record(ds, COLLECTION, member.file_size)
            if str(ds.SeriesInstanceUID) != UID:
                raise ValueError("Series mismatch")
            records.append(record)
            arr = ds.pixel_array
            if arr.shape != (record["rows"], record["columns"]) or not np.isfinite(arr).all():
                raise ValueError("Corrupt pixel array")
            decoded += 1
            burn_in_unknown += str(getattr(ds, "BurnedInAnnotation", "")).upper() != "NO"
    summary = summarize_records(records)
    result = {"generated_at": datetime.now(timezone.utc).isoformat(),
              "collection": COLLECTION, "citation": "Lucchesi, F. R., and Aredes, N. D. (2016). TCGA-ESCA (Version 3). The Cancer Imaging Archive. https://doi.org/10.7937/K9/TCIA.2016.VPTNRGFY",
              "source": "https://www.cancerimagingarchive.net/collection/tcga-esca/",
              "usage": "Real CT ingestion smoke test only, no tumour annotations or classifier training.",
              "license": LICENSE, "archive_sha256": hashlib.sha256(archive_path.read_bytes()).hexdigest(),
              "archive_bytes": archive_path.stat().st_size, "inventory_series": len(metadata),
              "images_decoded": decoded, "burned_in_annotation_not_explicit_no": burn_in_unknown,
              "qc_summary": summary, "clinical_release": False,
              "permissions": "No public redistribution of local raw cache; review de-identification before wider use."}
    # summary is aggregate; never write record identifiers, UIDs, or pixel content to git.
    (ROOT/"docs"/"validation"/"tcia_ct_smoke_qc_2026-12-30.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=CACHE)
    p.add_argument("--download", action="store_true")
    args = p.parse_args()
    run(args.cache, args.download)
