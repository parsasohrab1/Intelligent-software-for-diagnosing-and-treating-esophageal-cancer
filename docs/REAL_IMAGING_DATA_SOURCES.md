# INEsCape — Real imaging data sources and integration registry

**Updated:** 2026-12-22  
**Purpose:** Register verified external imaging cohorts and define safe, reproducible acquisition. This does not claim images have been downloaded, approved for every use, or clinically validated.

## Registered sources

| Source | Subjects reported | Modalities | Access / licensing | Planned role |
|---|---:|---|---|---|
| NCI IDC TCGA-ESCA | 185 | CT, SEG, slide microscopy (SM) | Public; check license per file/series. Mostly CC-BY, smaller CC-BY-NC subset. | Primary multimodal discovery and image-ingestion source |
| TCIA TCGA-ESCA | 16 | CT (DICOM); 17 studies, 126 series, 20,593 images; 10.94 GB | Public; CC BY 3.0, subject to TCIA attribution and use policies | DICOM pipeline smoke test and linkage feasibility |
| TCIA CMB-GEC | 27 | CT, MR, PT, whole-slide images | Mixed public CC BY 4.0 and NIH Controlled Data Access subsets | Multimodal feasibility; verify esophageal diagnosis and outcomes |

## Official source pages and identifiers

1. **IDC TCGA-ESCA:** https://portal.imaging.datacommons.cancer.gov/collections/tcga_esca/  
   DOIs: `10.7937/K9/TCIA.2016.VPTNRGFY`; `10.5281/zenodo.12690012`.
2. **TCIA TCGA-ESCA:** https://www.cancerimagingarchive.net/collection/tcga-esca/  
   DOI: `10.7937/K9/TCIA.2016.VPTNRGFY`.
3. **TCIA CMB-GEC:** https://www.cancerimagingarchive.net/collection/cmb-gec/  
   DOI: `10.7937/E7KH-R486`.

## Acquisition and integration rules

- Initial operation is metadata-only. Registering a source does not trigger a bulk download.
- For IDC, use the official `idc-index` workflow and select required series. IDC reports the full TCGA-ESCA export exceeds 1 TB; do not start a full download by default.
- For TCIA, use the official collection portal and NBIA Data Retriever with a filtered manifest.
- CMB-GEC has mixed access categories. A public collection label does not mean every asset is open. Check each category and obtain dbGaP/NIH controlled access approval where required.
- Do not commit DICOM, SVS, NIfTI, patient-level manifests containing identifiers, or patient data to Git. Keep image payloads in approved storage outside the repository.
- Record retrieval timestamp, collection release, series-level license, source DOI, checksum, modality, de-identification/QC result and permitted-use decision.
- Verify pathology, histology and anatomy labels. CMB-GEC includes gastroesophageal cancer; do not classify all cases as esophageal carcinoma without subject-level review.
- Create patient-level splits, not image/series-level splits. Keep external validation cohorts isolated.
- Count downloaded, readable, labeled and protocol-eligible cases separately. Never equate collection subject count with training sample count.

## Current implementation state

- Registry and integration protocol added to the repository.
- Sources are **identified**, not downloaded by this change.
- Existing local asset audit found zero image-pixel assets in configured local data directories. JSON metadata does not count as an image dataset.
- No diagnosis model training or clinical validation is claimed by this registry update.

## Next technical sequence

1. Generate metadata-only inventories for IDC and TCIA; choose a small CT subset for DICOM parser smoke tests.
2. Build a controlled mapping table between permitted de-identified image subject keys and existing TCGA-ESCA clinical keys.
3. Add pathology slide support (SVS/whole-slide pyramid) and segmentation support only after licensing and label review.
4. Review CMB-GEC access by data category; request controlled access if clinically relevant outcomes are needed.
5. Produce a data card and image-QC report before any model training.
