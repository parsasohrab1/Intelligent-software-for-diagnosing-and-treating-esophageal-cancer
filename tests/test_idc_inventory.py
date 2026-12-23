from scripts.inventory_and_download_idc import subject_key


def test_subject_key_is_stable_and_collection_scoped():
    assert subject_key("tcga_esca", "TCGA-XX-0001") == subject_key("tcga_esca", "TCGA-XX-0001")
    assert subject_key("tcga_esca", "TCGA-XX-0001") != subject_key("cmb_gec", "TCGA-XX-0001")
