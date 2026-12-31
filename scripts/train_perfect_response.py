"""Baseline-only EAC PERFECT trial response, exploratory internal evaluation."""
import argparse
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from app.services.real_data.additional_sources import CACHE, digest, download_locked, provenance
from scripts.train_additional_response import series, evaluate, ensure_xy
from scripts.train_molecular_research import DOCS, write_json

PROTOCOL=DOCS/"PERFECT_RESPONSE_PROTOCOL_2026-12-31.md"
NAMES=("GSE165252_series_matrix.txt.gz","GSE165252_norm.cnt_PERFECT.txt.gz")

def load(paths):
    meta,header=series(paths[NAMES[0]])
    if len(meta)!=77 or set(meta.platform)!={"GPL20301"} or not header.empty:
        raise ValueError("Unexpected PERFECT series")
    patient=meta.title.str.extract(r"^Patient tumor sample_(\d+)_(baseline|on_treatment|resection)$")
    if patient.isna().any().any(): raise ValueError("Unknown timepoint")
    pre=meta.loc[patient[1]=="baseline"].copy()
    if patient.loc[pre.index,0].duplicated().any() or pre.description.duplicated().any():
        raise ValueError("Multiple baseline samples per patient")
    eligible=pre[pre.response.isin(["responder","non-responder"])]
    y=eligible.response.map({"responder":1,"non-responder":0})
    counts=pd.read_csv(paths[NAMES[1]],sep="\t",compression="gzip",index_col=0)
    if counts.index.has_duplicates or counts.columns.has_duplicates: raise ValueError("Invalid counts matrix")
    if not set(eligible.description).issubset(counts.columns): raise ValueError("Unmatched baseline aliases")
    x=counts.loc[:,eligible.description].T.astype(float)
    x.index=eligible.index
    if (x.to_numpy()<0).any(): raise ValueError("Invalid negative count")
    x,y=ensure_xy(x,y,len(eligible),int(y.sum()))
    return x,y,{"source_specimens":len(meta),"baseline":len(pre),"excluded_nonbaseline":len(meta)-len(pre),"excluded_unlabeled_baseline":len(pre)-len(eligible),"unlinked_matrix_columns":len(set(counts.columns)-set(meta.description))}

def run(cache,download=False):
    paths={n:download_locked(n,cache,download=download) for n in NAMES}
    x,y,flow=load(paths)
    validation,artifact=evaluate(np.log1p(x),y)
    artifact["input_transform"]="log1p_normalized_count"
    mp=DOCS/"perfect_response_research_model.json";write_json(mp,artifact)
    report={"schema_version":1,"clinical_release":False,"whole_product_trl":4,
            "generated_at":datetime.now(timezone.utc).isoformat(),"cohort":"GSE165252",
            "protocol":PROTOCOL.name,"protocol_sha256":digest(PROTOCOL),
            "endpoint":"responder vs non-responder to CRT + atezolizumab","n":len(y),"positive":int(y.sum()),
            "features":len(x.columns),"participant_flow":flow,
            "sources":[provenance(p) for p in paths.values()],**validation,
            "artifact":{"file":mp.name,"sha256":digest(mp)},
            "limitations":["Small internal EAC cohort, not external ESCC pCR validation.",
                           "No treatment selection advice or clinical release."]}
    write_json(DOCS/"perfect_response_validation_2026-12-31.json",report)
    print(report)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--cache",type=Path,default=CACHE);p.add_argument("--download",action="store_true");a=p.parse_args();run(a.cache,a.download)
