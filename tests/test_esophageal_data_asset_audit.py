from scripts.audit_esophageal_data_assets import build_audit


def test_audit_uses_protocol_eligibility_and_reports_missing_image_pixels():
    report = build_audit()
    summary = report["summary"]
    assert summary["eligible_records_across_cohorts_not_deduplicated"] == 391
    assert summary["events_across_cohorts_not_deduplicated"] == 190
    assert summary["cohort_count"] == 3
    assert summary["local_image_asset_count"] == 0
    assert summary["image_model_training_ready"] is False
    assert summary["local_clinical_validation_complete"] is False


def test_audit_records_exact_cohort_flow_without_patient_identifiers():
    report = build_audit()
    cohorts = {item["cohort"]: item for item in report["cohorts"]}
    assert cohorts["TCGA-ESCA"]["parsed_source_records"] == 185
    assert cohorts["TCGA-ESCA"]["patients_after_protocol_inclusion_rules"] == 184
    assert cohorts["GSE53624"]["patients_after_protocol_inclusion_rules"] == 119
    assert cohorts["ICGC-ESCC"]["patients_after_protocol_inclusion_rules"] == 88
    def keys(value):
        if isinstance(value, dict):
            for key, child in value.items():
                yield key
                yield from keys(child)
        elif isinstance(value, list):
            for child in value:
                yield from keys(child)

    assert "patient_id" not in set(keys(report))
    assert "submitter_id" not in set(keys(report))
