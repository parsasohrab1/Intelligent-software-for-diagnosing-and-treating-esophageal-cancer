"""Exploratory transfer of a source pCR classifier to a distinct CCRT endpoint.
No target labels are used for model fitting or feature selection.
"""
import argparse
import gzip
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from app.services.real_data.additional_sources import CACHE, GEO, digest, download_locked, provenance
from app.services.real_data.molecular import CACHE as ORIGINAL_CACHE, acquire, parse_matrix, response_labels
from scripts.train_additional_response import load_ccrt, search, PROTOCOL
from scripts.train_molecular_research import DOCS, metrics, write_json


def annotation(path):
    with gzip.open(path,"rt") as f:
        for line in f:
            if line.startswith("ID\t"):
                columns=line.rstrip("\n").split("\t")
                a=pd.read_csv(f,sep="\t",names=columns,dtype=str,keep_default_na=False)
                break
        else: raise ValueError("Missing platform header")
    if a["ID"].duplicated().any(): raise ValueError("Platform annotation duplicate")
    symbols=a["Gene symbol"].str.strip().str.upper()
    keep=symbols.str.fullmatch(r"[A-Z0-9][A-Z0-9_.-]*")
    return dict(zip(a.loc[keep,"ID"],symbols[keep]))


def align_genes(raw, mapping):
    probes=[p for p in raw.columns if p in mapping]
    mapped=raw.loc[:,probes].T
    mapped.index=[mapping[p] for p in probes]
    return mapped.groupby(level=0).median().T


def rank_frame(x, genes):
    return pd.DataFrame(rankdata(x.loc[:,genes].to_numpy(),axis=1)/len(genes),
                        index=x.index,columns=genes)


def run(cache,source_cache,download):
    names=["GSE199630_series_matrix.txt.gz","GSE199630_ESCC28-CPM.txt.gz","GPL570.annot.gz"]
    paths={n:download_locked(n,cache,download=download) for n in names}
    target,yt=load_ccrt(paths)
    original_path=acquire("GSE45670",source_cache,download=download)
    original=parse_matrix("GSE45670",original_path)
    ys=response_labels(original)
    source=align_genes(original.x.loc[ys.index],annotation(paths["GPL570.annot.gz"]))
    common=sorted(set(source.columns)&set(target.columns))
    if len(common)<1000: raise ValueError("Too few common genes")
    xs,xt=rank_frame(source,common),rank_frame(target,common)
    model=search(xs,ys,42)
    # Target label use starts only here.
    score=model.predict_proba(xt)[:,1]
    report={"schema_version":1,"generated_at":datetime.now(timezone.utc).isoformat(),
       "clinical_release":False,"whole_product_trl":4,"exploratory_transfer":True,
       "independent_pcr_validation":False,"protocol":PROTOCOL.name,"protocol_sha256":digest(PROTOCOL),
       "source_cohort":"GSE45670","source_n":len(ys),"source_endpoint":"surgical pCR vs non-pCR",
       "target_cohort":"GSE199630","target_n":len(yt),"target_endpoint":"good vs poor CCRT response",
       "common_genes":len(common),"source_selected_params":model.best_params_,
       "metrics":metrics(yt,score),"sources":[provenance(p) for p in paths.values()],
       "original_source_sha256":digest(original_path),
       "limitations":["Endpoint and technology shift, not independent pCR validation.",
                      "Feature universe intersection uses target platform availability only; target labels never used for fit."]}
    write_json(DOCS/"response_transport_2026-12-31.json", report)
    print(report)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--cache",type=Path,default=CACHE);p.add_argument("--source-cache",type=Path,default=ORIGINAL_CACHE);p.add_argument("--download",action="store_true");a=p.parse_args();run(a.cache,a.source_cache,a.download)
