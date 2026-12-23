# INEsCape imaging acquisition plan and evidence — 2026-12-23

## Current source inventory

The live IDC index was queried on 2026-12-23 using idc-index 0.14.0 / index release 26.0.0. Counts are series-level and modality-specific; subject counts across modalities overlap and must not be added.

| Collection | Modality | Subjects | Series | Size (MB) | License |
|---|---:|---:|---:|---:|---|
| TCGA-ESCA | CT | 16 | 126 | 10,943.194 | CC BY 3.0 |
| TCGA-ESCA | SEG | 156 | 312 | 34.157 | CC BY 4.0 |
| TCGA-ESCA | SM | 185 | 396 | 242,339.906 | CC BY 3.0 |
| CMB-GEC | CT | 12 | 235 | 21,907.281 | CC BY 4.0 |
| CMB-GEC | MR | 1 | 14 | 167.377 | CC BY 4.0 |
| CMB-GEC | PT | 1 | 2 | 55.395 | CC BY 4.0 |
| CMB-GEC | SEG | 6 | 579 | 122.759 | CC BY 4.0 |
| CMB-GEC | SM | 16 | 20 | 11,829.965 | CC BY 4.0 |
| CMB-GEC | SR | 6 | 574 | 220.327 | CC BY 4.0 |

TCGA-ESCA has 185 subjects in IDC overall. CMB-GEC reports 27 collection subjects; the selected public IDC series cover 18 distinct subject IDs across modalities. The counts in the table are not additive because the same subject may have multiple modalities.

The TCIA public API independently returned 126 CT series for TCGA-ESCA (16 subjects; 20,593 images; 10.94 GB; all CC BY 3.0) and 251 CT/MR/PT series for CMB-GEC (12 subjects; 38,709 images; 22.13 GB; all CC BY 4.0). IDC adds CMB-GEC SEG, SR and SM assets. TCIA's TCGA-ESCA CT is mirrored in IDC and is acquired only once.

## Storage-aware acquisition selection

The connected Windows computer had approximately 291 GB free before acquisition. Downloading every indexed TCGA-ESCA and CMB-GEC series would require approximately 287.6 GB before temporary files, filesystem overhead and QC outputs; this is not a safe operating margin.

The active selection is therefore:
- all TCGA-ESCA CT and SEG series (438 series);
- all public CMB-GEC modalities CT, MR, PT, SEG, SR and SM (1,424 series);
- total: 1,862 series, approximately 45.28 GB according to idc-index.

The 396 TCGA-ESCA SM series (185 subjects; approximately 242.34 GB) are inventoried and explicitly deferred until additional storage is available. This is a capacity decision, not a license restriction. No controlled-access assets are included in this selection.

## Acquisition and storage

The data-tool dependencies are pinned in requirements-imaging-data.txt. Use a short-path virtual environment on Windows to avoid Windows MAX_PATH issues during installation:

~~~powershell
py -3.10 -m venv C:\Users\asus\venvs\inescape
C:\Users\asus\venvs\inescape\Scripts\python.exe -m pip install -r requirements-imaging-data.txt
~~~

All image pixels are written outside Git at:

    C:\Users\asus\Documents\INEsCape-Research-Data\imaging\IDC\files

The provider inventory and pseudonymous selection manifest are stored alongside the files. Raw patient identifiers and image pixels are not committed to the repository.

Reproduce the metadata inventory:

~~~powershell
C:\Users\asus\venvs\inescape\Scripts\python.exe scripts\inventory_and_download_idc.py --data-root C:\Users\asus\Documents\INEsCape-Research-Data\imaging\IDC
~~~

Reproduce the selected download:

~~~powershell
C:\Users\asus\venvs\inescape\Scripts\python.exe scripts\inventory_and_download_idc.py --data-root C:\Users\asus\Documents\INEsCape-Research-Data\imaging\IDC --download
~~~

The download is resumable by rerunning the same selection with the same destination; already-present objects are handled by idc-index/s5cmd. Check the acquisition manifest and disk space before rerunning.

## DICOM quality control

After acquisition:

~~~powershell
C:\Users\asus\venvs\inescape\Scripts\python.exe scripts\qc_dicom_dataset.py --root C:\Users\asus\Documents\INEsCape-Research-Data\imaging\IDC\files
~~~

The QC report records aggregate counts only, checks DICOM parseability, UIDs, dimensions and pixel-data presence, and counts de-identification evidence/direct-identifier tag presence without writing tag values. A populated PatientName field is not automatically proof of PHI, but requires review even when PatientIdentityRemoved is YES. Structured Reports (SR) and Segmentation (SEG) are not treated as ordinary CT/MR/PT images.

## Model training and limits

The clinical survival model was retrained from the existing three real tabular cohorts using the pre-registered LOCO protocol. The new run passed all eight unchanged acceptance criteria:
- pooled stratified C-index 0.6164 (95% CI 0.5719–0.6590);
- held-out cohort C-index: TCGA-ESCA 0.6329, GSE53624 0.5885, ICGC-ESCC 0.6332;
- 3-year AUC 0.6586;
- 1-year absolute calibration error 0.0178;
- log-rank p = 6.26e-7.

The validated Cox model was exported to the product model path after the pre-registered validation passed. A post-export API replay sent 391 real-cohort requests: 0 HTTP failures, 0 model/HTTP mismatches, 0 contract errors, p50 39.0 ms and p95 57.1 ms in-process. The validation endpoint returned all criteria PASS. The HTTP-derived C-index (0.649) is in-sample and is reported only as an integration consistency check, not as external performance. The legacy endpoint continues to emit its failure-validation notice.

The focused test run passed 50 tests with 3 existing Pydantic/SQLAlchemy deprecation or configuration warnings.

**No supervised image-diagnosis model is claimed as trained in this stage.** The downloaded imaging series do not, by themselves, provide clinically adjudicated tumor labels, treatment-response labels or a complete linked outcome table. CMB-GEC is gastroesophageal and must be phenotyped at subject level before any esophageal-only claim. The TCGA-ESCA SM collection is large but not yet downloaded. Imaging model training must wait for verified label linkage, QC, patient-level splits, pathology review and an untouched external test cohort.

## Evidence boundary

This acquisition plan is a research-data engineering milestone. It does not establish prospective clinical utility, diagnostic accuracy, medical-device conformity or market authorization. Product-wide TRL remains 4.

## Preliminary DICOM smoke-QC result (TCIA API subset; not the full IDC acquisition)

A partial, independently downloaded TCGA-ESCA CT subset was scanned using pydicom:
- 1,958 DICOM files parsed, 7 pseudonymized subjects, 18 series, CT only;
- 0 missing PatientID, SeriesInstanceUID or SOPInstanceUID;
- 0 missing pixel-data elements and 0 invalid Rows/Columns;
- 0 duplicate SOP Instance UIDs;
- 18 non-DICOM/unreadable artifacts were encountered (kept separate from parsed images);
- PatientName was populated in 1,958 headers, while PatientIdentityRemoved was YES and DeidentificationMethod was present in all 1,958. No other monitored direct-identifier fields were populated.

PatientName tag presence still requires a manual de-identification review before the dataset is cleared for broader model use. No raw tag values are included in the report. This is a smoke-QC subset only and must not be extrapolated to all 1,862 selected IDC series.

A second 1,000-file IDC smoke scan was run while the download was still active. It parsed 1,000 DICOM files with no unreadable files, but four WSI objects produced end-of-file delimiter warnings and four records lacked core identifiers; the sample also flagged direct-identifier tag presence and missing de-identification evidence in a small number of records. Because this scan overlapped active transfer, these records may be partial/in-flight objects. They are not declared acceptable or defective yet: the full QC must be rerun after transfer completion, with suspect files quarantined if warnings persist. The QC code now reports the names/counts of populated identifier fields without their values.

## Execution status at report authoring

The 1,862-series IDC download was started and was still in progress at the time of this update. The 45.28 GB estimate is the selected download size, not a claim that the full transfer has completed. Check the live acquisition manifest and actual directory size before marking it complete.
