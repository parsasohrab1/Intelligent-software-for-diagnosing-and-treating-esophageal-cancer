"""Pinned source snapshots for external response evaluation."""
from app.services.real_data.additional_sources import CACHE

EXTERNAL_CACHE = CACHE.parent / "external"
EXTERNAL_GEO = {
    "GSE104958_series_matrix.txt.gz": (
        "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE104nnn/GSE104958/matrix/GSE104958_series_matrix.txt.gz",
        "49e299640a5dc3e51bf4d091e48e33eacd3b5c494f78ef9d53f4978f6cb573a4",
    ),
    "GPL21185_platform.soft": (
        "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GPL21185&targ=self&form=text&view=full",
        "7ef18a7f859f7b4697e1a4e08ddf3aad25dfb0f82f3704a1b832f147d768b65d",
    ),
}

EXTERNAL_IMAGING = {
    "Gastrovision.zip": (
        "https://osf.io/download/gvx3q/",
        "583bb7c35871c7e1414f2357aaaee74a724c41367860177ef63eeec74e011800",
    ),
    "UGIAD.zip": (
        "https://drive.usercontent.google.com/download?id=1mrJiWXsGEDMog2uoM5EmBtjEtYbx8t2F&export=download&confirm=t",
        "b3b88ad2ae5e2ae20612968f47830c6e7eb5e75f63a31defbc31a5fe26de34a7",
    ),
}

# Author-published pretreatment CT feature tables, not raw scans. 2026-12-31.
CCRT_RADIOMICS_CACHE = EXTERNAL_CACHE / "ccrt-radiomics"
CCRT_RADIOMICS_COMMIT = "5ea6785fdacbc82032b9890d3702ce4581cc9376"
_CCRT_BASE = (
    "https://raw.githubusercontent.com/zyx-wu/Predict-CCRT-Response-in-ESCC/"
    + CCRT_RADIOMICS_COMMIT
    + "/features/"
)
CCRT_RADIOMICS = {
    name: (_CCRT_BASE + name, sha)
    for name, sha in {
        "clinical.csv": "fef9a735e2e7b034b6123ea67a613dde0679949d4460570fb6544826eded7cf9",
        "ctv_nonResponse.csv": "ae1544aa1bb6bfcca27be45ee365890bc7ac73b3b28b5301efd0b910dc46233a",
        "ctv_response.csv": "bf5cab3aa8de0bd1aa166e1ab95dd9c7c1b2eff67df28751969810d826e50c8a",
        "gtv_nonResponse.csv": "4dc515c458c870ace4a60241bdce6fae6d01b0cdb1d364eab7d6f348aa57703d",
        "gtv_response.csv": "885578ec352ef5fdfd919ced8bd01f1b8ca1a5d40ba315c93d80a24ea04d2472",
    }.items()
}
