from scripts.inventory_and_download_idc import mb_to_bytes, subject_key


def test_idc_mb_to_bytes_uses_decimal_units():
    assert mb_to_bytes(45.28) == 45_280_000


def test_subject_key_is_stable_and_collection_scoped():
    assert subject_key("tcga_esca", "TCGA-XX-0001") == subject_key("tcga_esca", "TCGA-XX-0001")
    assert subject_key("tcga_esca", "TCGA-XX-0001") != subject_key("cmb_gec", "TCGA-XX-0001")
