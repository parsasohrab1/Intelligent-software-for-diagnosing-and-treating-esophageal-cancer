import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_real_imaging_sources_registry_is_machine_readable_and_cautious():
    registry = json.loads((ROOT / "data/real_world/imaging_sources_registry.json").read_text(encoding="utf-8"))
    sources = {item["id"]: item for item in registry["sources"]}
    assert set(sources) == {"IDC-TCGA-ESCA", "TCIA-TCGA-ESCA", "TCIA-CMB-GEC"}
    assert sources["IDC-TCGA-ESCA"]["subjects_reported"] == 185
    assert sources["TCIA-TCGA-ESCA"]["subjects_reported"] == 16
    assert sources["TCIA-CMB-GEC"]["subjects_reported"] == 27
    assert all(item["status"] != "downloaded" for item in sources.values())
    assert registry["acquisition_policy"]["never_commit_patient_images"] is True
    assert registry["acquisition_policy"]["require_patient_level_split"] is True
    assert "controlled access" in sources["TCIA-CMB-GEC"]["license"].lower()
