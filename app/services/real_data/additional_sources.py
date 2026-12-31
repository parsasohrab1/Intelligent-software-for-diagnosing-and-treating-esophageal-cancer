"""Download and verify exact public-source research snapshots; raw data stay local."""
from hashlib import sha256
from pathlib import Path
import gzip
import os
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "real_world" / "cache" / "followup"

# Each digest is from bytes acquired directly from NCBI GEO, 2026-12-31.
GEO = {
    "GSE165252_series_matrix.txt.gz": ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE165nnn/GSE165252/matrix/GSE165252_series_matrix.txt.gz", "23a59a542a4e00d33c68b61f741323d610cbcc573a2bd425afb80b3c4b9f8f8f"),
    "GSE165252_norm.cnt_PERFECT.txt.gz": ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE165nnn/GSE165252/suppl/GSE165252_norm.cnt_PERFECT.txt.gz", "fea83024431252f6b0b9b17cdef1214dfc7b2e6cb6309fed9b3a012a83d32307"),
    "GPL570.annot.gz": ("https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPLnnn/GPL570/annot/GPL570.annot.gz", "d7cd44352127b1e34f3a720ebea86093ef255a38f1612a85a2962b71bde8f394"),
    "GSE199630_ESCC28-CPM.txt.gz": ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE199nnn/GSE199630/suppl/GSE199630_ESCC28-CPM.txt.gz", "bd109b5d78b70756cc617ee174fd21e3e7dc80db17dad2e3a54942297b02db8d"),
    "GSE199630_series_matrix.txt.gz": ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE199nnn/GSE199630/matrix/GSE199630_series_matrix.txt.gz", "cd25c8b39d6ca4efa6bb725c85c6c060075edd4cd9eace7f903dcb9c7b06dea5"),
    "GSE43519_series_matrix.txt.gz": ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE43nnn/GSE43519/matrix/GSE43519_series_matrix.txt.gz", "34ea252a62e0d89136a7c86a51a51f5d04ead0951012b2144fb78dd3665d7d54"),
    "GSE207526_series_matrix.txt.gz": ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE207nnn/GSE207526/matrix/GSE207526_series_matrix.txt.gz", "0c216532095c84e0064a97b4108acde12f6f2fff6d44b1055d9f7393f76dfba3"),
    "GSE207526_110.EAC.and.10.Normal.for.GSEA.txt.gz": ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE207nnn/GSE207526/suppl/GSE207526_110.EAC.and.10.Normal.for.GSEA.txt.gz", "024cf307f5301c5382ae653acc3e0e345ec77fb4b9d7942e6c7bba60b2c34fb0"),
}


def digest(path: Path) -> str:
    h = sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def download_locked(name: str, cache: Path = CACHE, *, download: bool = False, sources=GEO) -> Path:
    if name not in sources:
        raise ValueError("Unregistered source")
    url, expected = sources[name]
    path = cache / name
    if path.exists():
        if digest(path) != expected:
            raise ValueError(f"Locked source checksum mismatch: {name}")
        return path
    if not download:
        raise FileNotFoundError(f"Acquire registered research source {name}")
    cache.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=cache, suffix=".part")
    try:
        with os.fdopen(fd, "wb") as target, urllib.request.urlopen(url, timeout=120) as source:
            while block := source.read(1024 * 1024):
                target.write(block)
        if digest(Path(tmp)) != expected:
            raise ValueError(f"Downloaded source checksum mismatch: {name}")
        if name.endswith(".gz"):
            with gzip.open(tmp, "rb") as f:
                while f.read(1024 * 1024): pass
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return path


def provenance(path: Path, registry=GEO) -> dict:
    url, expected = registry[path.name]
    actual = digest(path)
    if actual != expected:
        raise ValueError("Source hash mismatch")
    return {"file": path.name, "url": url, "sha256": actual, "bytes": path.stat().st_size}
