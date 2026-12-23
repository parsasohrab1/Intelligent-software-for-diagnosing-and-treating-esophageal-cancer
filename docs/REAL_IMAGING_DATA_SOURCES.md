# INEsCape — Real imaging data sources and acquisition status

**Updated:** 2026-12-23
**Purpose:** Record verified external imaging cohorts, exact modality-level inventory, licensing boundaries, acquisition state and model-readiness gates. Registry entries do not imply that every asset is authorized for every use or that images are clinically labeled.

## Live IDC inventory (index release 26.0.0)

Counts are series-level. Subject counts overlap across modalities and must not be added.

| IDC collection | Modality | Subjects | Series | Size (MB) | License |
|---|---|---:|---:|---:|---|
| TCGA-ESCA | CT | 16 | 126 | 10,943.194 | CC BY 3.0 |
| TCGA-ESCA | SEG | 156 | 312 | 34.157 | CC BY 4.0 |
| TCGA-ESCA | SM | 185 | 396 | 242,339.906 | CC BY 3.0 |
| CMB-GEC | CT | 12 | 235 | 21,907.281 | CC BY 4.0 |
| CMB-GEC | MR | 1 | 14 | 167.377 | CC BY 4.0 |
| CMB-GEC | PT | 1 | 2 | 55.395 | CC BY 4.0 |
| CMB-GEC | SEG | 6 | 579 | 122.759 | CC BY 4.0 |
| CMB-GEC | SM | 16 | 20 | 11,829.965 | CC BY 4.0 |
| CMB-GEC | SR | 6 | 574 | 220.327 | CC BY 4.0 |

- IDC TCGA-ESCA contains 185 collection subjects and 834 total series across CT/SEG/SM.
- IDC CMB-GEC reports 27 collection subjects; the selected public indexed series span 18 distinct subjects across modalities.
- All CMB-GEC series in this IDC index snapshot are CC BY 4.0. This does not grant access to separately controlled clinical/genomic assets.

## TCIA cross-check

1. **TCIA TCGA-ESCA:** 16 subjects, 17 studies, 126 CT series, 20,593 images, about 10.94 GB, CC BY 3.0. These CT series are mirrored in IDC and are acquired once through IDC to avoid duplicate storage. DOI: 10.7937/K9/TCIA.2016.VPTNRGFY.
2. **TCIA CMB-GEC:** public NBIA API inventory returned 12 subjects, 251 CT/MR/PT series, 38,709 images and about 22.13 GB, CC BY 4.0. IDC adds SEG, SR and SM series. The collection's other access categories are not treated as public by default. DOI: 10.7937/E7KH-R486.

Official source pages:
- IDC TCGA-ESCA: https://portal.imaging.datacommons.cancer.gov/collections/tcga_esca/
- IDC CMB-GEC: https://portal.imaging.datacommons.cancer.gov/collections/cmb_gec/
- TCIA TCGA-ESCA: https://www.cancerimagingarchive.net/collection/tcga-esca/
- TCIA CMB-GEC: https://www.cancerimagingarchive.net/collection/cmb-gec/

## Storage-aware acquisition plan and current state

The connected Windows computer had approximately 291 GB free before acquisition. Downloading every indexed TCGA-ESCA and CMB-GEC series would require approximately 287.6 GB before working-space overhead, so it is not a safe local download plan.

The active selection is:
- all TCGA-ESCA CT and SEG series (438 series);
- all public CMB-GEC modalities CT, MR, PT, SEG, SR and SM (1,424 series);
- total: 1,862 series, approximately 45.28 GB according to idc-index.

The 396 TCGA-ESCA SM series (185 subjects; approximately 242.34 GB) are inventoried and deferred until additional storage is available. This is a capacity decision, not a license restriction. No controlled-access assets are included in the active selection.

Image pixels are stored outside Git at:

    C:\Users\asus\Documents\INEsCape-Research-Data\imaging\IDC\files

At the last status update (2026-12-23 07:29:35Z), the IDC transfer was still running. The destination contained approximately 3.14 GB (about 6.94% of the estimated transfer); this is an observed directory size including in-flight files, not a validated completion count. Live status is in acquisition_status.json outside the repository. Keep the computer powered and connected; if interrupted, rerun the same idc-index selection into the same destination.

## Quality-control evidence

A partial TCGA-ESCA CT subset downloaded through the TCIA API was scanned using pydicom:
- 1,958 DICOM files parsed, 7 pseudonymized subjects and 18 series;
- no missing PatientID, SeriesInstanceUID, SOPInstanceUID, pixel-data elements or Rows/Columns;
- no duplicate SOP Instance UIDs;
- 18 non-DICOM/unreadable artifacts were kept separate from parsed images;
- PatientName was populated in 1,958 headers, while PatientIdentityRemoved was YES and DeidentificationMethod was present in all 1,958. No other monitored direct-identifier fields were populated.

A 1,000-file IDC smoke scan was run during active transfer. It parsed 1,000 files but four WSI objects produced end-of-file delimiter warnings and four records lacked core identifiers. Because the scan overlapped transfer, these may be in-flight files. No final QC verdict is made from this scan; rerun the full QC after transfer completion and quarantine any persistent failures. The QC tool reports populated identifier field names/counts without exporting their values.

## Model training and API verification

The clinical survival model was retrained from the existing three real tabular cohorts using the pre-registered LOCO protocol. All eight unchanged acceptance criteria passed:
- pooled stratified C-index 0.6164 (95% CI 0.5719–0.6590);
- held-out cohort C-index: TCGA-ESCA 0.6329, GSE53624 0.5885, ICGC-ESCC 0.6332;
- 3-year AUC 0.6586;
- 1-year absolute calibration error 0.0178;
- log-rank p = 6.26e-7.

After export, an API replay sent 391 real-cohort requests: 0 HTTP failures, 0 model/HTTP mismatches, 0 contract errors, p50 39.0 ms and p95 57.1 ms in-process. The validation endpoint returned all criteria PASS. The HTTP-derived C-index (0.649) is in-sample and is only an integration consistency check, not external performance. The legacy endpoint continues to emit its validation-failure notice.

The focused product/data/API/imaging suite passed 51 tests with 3 existing Pydantic/SQLAlchemy deprecation or configuration warnings.

**No supervised image-diagnosis model is claimed as trained.** The indexed images do not themselves provide clinically adjudicated tumor labels, treatment-response labels or a complete linked outcome table. CMB-GEC is gastroesophageal and must be phenotyped at subject level before any esophageal-only claim. Image-model training requires verified label linkage, completed image QC, patient-level splits, pathology review and an untouched external test cohort.

## Acquisition and integration rules

- Use the pinned optional dependencies in requirements-imaging-data.txt and a short-path Windows virtual environment.
- Do not commit DICOM, SVS, NIfTI, patient-level manifests containing identifiers, or patient data to Git.
- Re-check asset-level license terms and intended use before training or commercial use.
- Verify pathology, histology and anatomy labels; do not infer esophageal-only diagnosis from CMB-GEC membership.
- Create patient-level splits, not image/series-level splits. Keep external validation cohorts isolated.
- Count discovered, downloaded, readable, labeled, QC-passing and model-eligible cases separately.
- Do not treat metadata-only records, thumbnails, synthetic images, SEG or SR objects as ordinary diagnostic image examples.

## Evidence boundary

This is a research-data engineering milestone. It does not establish prospective clinical utility, diagnostic accuracy, medical-device conformity or market authorization. Product-wide TRL remains 4.
