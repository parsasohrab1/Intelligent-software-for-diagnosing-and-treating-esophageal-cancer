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
