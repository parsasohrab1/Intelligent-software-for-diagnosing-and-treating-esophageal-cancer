from scripts.qc_dicom_dataset import header_record, summarize_records, pseudonym


class FakeDataset(dict):
    def __getattr__(self, key):
        return self.get(key, "")


def test_pseudonym_is_stable_and_collection_scoped():
    assert pseudonym("tcga_esca", "case-1") == pseudonym("tcga_esca", "case-1")
    assert pseudonym("tcga_esca", "case-1") != pseudonym("cmb_gec", "case-1")


def test_header_record_does_not_store_raw_identifiers():
    ds = FakeDataset({
        "PatientID": "TCGA-XX-0001", "PatientName": "TEST^PATIENT",
        "Modality": "CT", "Rows": 512, "Columns": 512,
        "SeriesInstanceUID": "1.2.3", "StudyInstanceUID": "1.2",
        "SOPInstanceUID": "1.2.3.4", "PixelData": b"pixels",
        "PatientIdentityRemoved": "YES", "DeidentificationMethod": "DICOM PS3.15",
    })
    record = header_record(ds, "tcga_esca", 1024)
    assert record["subject_key"] == pseudonym("tcga_esca", "TCGA-XX-0001")
    assert "PatientID" not in record and "PatientName" not in record
    assert record["identifier_field_presence"] == ["PatientName"]
    assert record["pixel_data_present"] is True


def test_summary_flags_missing_pixel_data_and_identifier_presence():
    record = {
        "collection": "tcga_esca", "subject_key": "hash1", "series_key": "s1",
        "study_key": "st1", "sop_key": "sop1", "modality": "CT",
        "rows": 0, "columns": 0, "frames": 1, "pixel_data_present": False,
        "patient_identity_removed": "MISSING", "deidentification_method_present": False,
        "identifier_field_presence": ["PatientName"], "file_size": 100,
    }
    report = summarize_records([record], unreadable=2)
    item = report["collections"]["tcga_esca"]
    assert report["files_unreadable_or_non_dicom"] == 2
    assert item["pixel_data_missing_for_pixel_modalities"] == 1
    assert item["invalid_dimensions_for_pixel_modalities"] == 1
    assert item["patient_name_present"] == 1
    assert item["patient_identity_removed_missing"] == 1
    assert report["identifier_field_counts"] == {"PatientName": 1}
