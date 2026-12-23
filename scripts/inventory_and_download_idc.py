"""Inventory IDC esophageal cohorts and download a storage-safe, licensed subset.

The default download plan includes every public series for TCGA-ESCA CT+SEG and
all CMB-GEC modalities. TCGA-ESCA whole-slide microscopy (SM) is inventoried
but excluded from this local plan because it alone is ~242 GB and would leave
insufficient free disk for safe extraction/processing.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Any, Dict, List

DEFAULT_ROOT = Path.home() / "Documents" / "INEsCape-Research-Data" / "imaging" / "IDC"
LICENSES = {"CC BY 3.0", "CC BY 4.0"}
PLAN = {"tcga_esca": {"CT", "SEG"}, "cmb_gec": {"CT", "MR", "PT", "SEG", "SR", "SM"}}


def subject_key(collection: str, patient_id: str) -> str:
    return hashlib.sha256(f"{collection}:{patient_id}".encode("utf-8")).hexdigest()[:20]


def mb_to_bytes(size_mb: float) -> int:
    # IDC series_size_MB and idc-index disk estimates use decimal MB/GB.
    return int(round(float(size_mb) * 1_000_000))


def build_inventory(client: Any) -> Dict[str, Any]:
    query = """
    SELECT collection_id, Modality, license_short_name,
           COUNT(DISTINCT PatientID) AS subjects,
           COUNT(DISTINCT SeriesInstanceUID) AS series,
           SUM(series_size_MB) AS size_MB
    FROM index
    WHERE collection_id IN ('tcga_esca', 'cmb_gec')
    GROUP BY collection_id, Modality, license_short_name
    ORDER BY collection_id, Modality, license_short_name
    """
    frame = client.sql_query(query)
    rows = frame.to_dict(orient="records")
    totals: Dict[str, Dict[str, Any]] = {}
    for collection in ("tcga_esca", "cmb_gec"):
        subset = [r for r in rows if r["collection_id"] == collection]
        totals[collection] = {
            "modalities": subset,
            "series": sum(int(r["series"]) for r in subset),
            "max_modality_subject_count": max((int(r["subjects"]) for r in subset), default=0),
            "size_MB": round(sum(float(r["size_MB"] or 0) for r in subset), 3),
            "licenses": sorted({str(r["license_short_name"]) for r in subset}),
        }
    return {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sources": totals}


def build_download_selection(client: IDCClient, include_tcga_sm: bool = False, max_series: int = 0):
    allowed = []
    for collection, modalities in PLAN.items():
        if collection == "tcga_esca" and include_tcga_sm:
            modalities = set(modalities) | {"SM"}
        quoted = ",".join("'" + m + "'" for m in sorted(modalities))
        query = f"""
        SELECT collection_id, PatientID, StudyInstanceUID, SeriesInstanceUID,
               Modality, license_short_name, series_size_MB, series_aws_url
        FROM index
        WHERE collection_id = '{collection}'
          AND Modality IN ({quoted})
          AND license_short_name IN ('CC BY 3.0', 'CC BY 4.0')
        ORDER BY Modality, PatientID, SeriesInstanceUID
        """
        frame = client.sql_query(query)
        allowed.extend(frame.to_dict(orient="records"))
    if max_series:
        allowed = allowed[:max_series]
    return allowed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--download", action="store_true", help="download the storage-safe selection")
    parser.add_argument("--include-tcga-sm", action="store_true", help="include all ~242 GB TCGA-ESCA WSI; requires separate capacity planning")
    parser.add_argument("--max-series", type=int, default=0, help="smoke-test limit; 0 means all selected series")
    parser.add_argument("--dry-run", action="store_true", help="ask idc-index to print its download plan without transferring data")
    args = parser.parse_args()
    root = args.data_root.expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)

    from idc_index import IDCClient
    client = IDCClient.client()
    inventory = build_inventory(client)
    (root / "idc_source_inventory.json").write_text(json.dumps(inventory, indent=2), encoding="utf-8")
    selection = build_download_selection(client, include_tcga_sm=args.include_tcga_sm, max_series=args.max_series)
    selected_bytes = mb_to_bytes(sum(float(r.get("series_size_MB") or 0) for r in selection))
    selected_subjects = {
        (r["collection_id"], r["PatientID"]) for r in selection
    }
    manifest = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "data_root": str(root),
        "download_enabled": args.download,
        "include_tcga_sm": args.include_tcga_sm,
        "selection_policy": {k: sorted(v) for k, v in PLAN.items()},
        "selected_series": len(selection),
        "selected_subjects_by_collection": {
            collection: len({pid for col, pid in selected_subjects if col == collection})
            for collection in PLAN
        },
        "estimated_size_bytes": int(selected_bytes),
        "series": [
            {
                "collection_id": r["collection_id"],
                "subject_key": subject_key(r["collection_id"], str(r["PatientID"])),
                "study_key": hashlib.sha256(str(r["StudyInstanceUID"]).encode()).hexdigest()[:24],
                "series_key": hashlib.sha256(str(r["SeriesInstanceUID"]).encode()).hexdigest()[:24],
                "modality": r["Modality"],
                "license": r["license_short_name"],
                "size_MB": float(r["series_size_MB"] or 0),
                "series_uid": r["SeriesInstanceUID"],
            }
            for r in selection
        ],
    }
    manifest_path = root / "idc_download_selection_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({
        "inventory": inventory,
        "selection": {
            "series": len(selection),
            "subjects_by_collection": manifest["selected_subjects_by_collection"],
            "estimated_GB": round(selected_bytes / 1e9, 3),
            "include_tcga_sm": args.include_tcga_sm,
            "manifest": str(manifest_path),
        },
        "download_enabled": args.download,
    }, indent=2))

    if not args.download:
        return 0
    if args.include_tcga_sm:
        raise SystemExit("Refusing full TCGA-ESCA SM download by default: ~242 GB requires a separate storage approval.")
    series_uids = [r["SeriesInstanceUID"] for r in selection]
    client.download_dicom_series(
        seriesInstanceUID=series_uids,
        downloadDir=str(root / "files"),
        dry_run=args.dry_run,
        quiet=False,
        show_progress_bar=True,
        use_s5cmd_sync=True,
        source_bucket_location="aws",
    )
    manifest["download_finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    manifest["download_status"] = "download_command_completed"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
