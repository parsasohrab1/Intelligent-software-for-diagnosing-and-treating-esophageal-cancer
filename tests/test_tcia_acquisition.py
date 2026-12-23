import tempfile
import zipfile
from pathlib import Path

import pytest

from scripts.download_tcia_public_cohorts import (
    ALLOWED_LICENSES,
    pseudonym,
    safe_extract,
    summarize,
)


def test_pseudonym_is_stable_and_collection_scoped():
    assert pseudonym("TCGA-ESCA", "case-1") == pseudonym("TCGA-ESCA", "case-1")
    assert pseudonym("TCGA-ESCA", "case-1") != pseudonym("CMB-GEC", "case-1")


def test_summary_counts_only_explicitly_allowlisted_licenses():
    rows = [
        {"PatientID": "p1", "SeriesInstanceUID": "s1", "Modality": "CT", "ImageCount": 10, "FileSize": 100, "LicenseName": next(iter(ALLOWED_LICENSES))},
        {"PatientID": "p2", "SeriesInstanceUID": "s2", "Modality": "MR", "ImageCount": 5, "FileSize": 50, "LicenseName": "Controlled"},
    ]
    result = summarize(rows)
    assert result["series"] == 2
    assert result["eligible_series"] == 1
    assert result["subjects"] == 1
    assert result["images"] == 10
    assert result["bytes"] == 100
    assert result["excluded_series"] == 1


def test_safe_extract_rejects_path_traversal():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        archive = base / "bad.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("../escape.txt", "bad")
        with pytest.raises(ValueError):
            safe_extract(archive, base / "out")


def test_safe_extract_extracts_valid_archive():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        archive = base / "ok.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("series/image.dcm", b"test")
        count = safe_extract(archive, base / "out")
        assert count == 1
        assert (base / "out/series/image.dcm").read_bytes() == b"test"
