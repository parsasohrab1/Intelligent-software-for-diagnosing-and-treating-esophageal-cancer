"""Source-only OOF sensitivity threshold; exploratory reuse of Oita test cohort."""
import argparse
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from sklearn.metrics import confusion_matrix, roc_auc_score
from sklearn.model_selection import StratifiedKFold

from app.services.real_data.additional_sources import CACHE, digest, download_locked, provenance
from app.services.real_data.external_sources import EXTERNAL_CACHE, EXTERNAL_GEO
from app.services.real_data.molecular import CACHE as ORIGINAL_CACHE, acquire, parse_matrix, response_labels
from scripts.evaluate_response_transport import align_genes, annotation, rank_frame
from scripts.train_additional_response import rf
from scripts.train_external_response import agilent_mapping, load_dcf, auc_interval
from scripts.train_molecular_research import DOCS, wilson, write_json

PROTOCOL = DOCS / "EXTERNAL_RESPONSE_THRESHOLD_FOLLOWUP_2026-12-31.md"


def at_threshold(y,p,t):
    tn,fp,fn,tp = map(int,confusion_matrix(y,p>=t,labels=[0,1]).ravel())
    return {"n":len(y),"positive":tp+fn,"negative":tn+fp,
            "roc_auc":float(roc_auc_score(y,p)),"accuracy":(tp+tn)/len(y),
            "sensitivity":tp/(tp+fn),"specificity":tn/(tn+fp),
            "balanced_accuracy":.5*(tp/(tp+fn)+tn/(tn+fp)),
            "sensitivity_ci95":wilson(tp,tp+fn),"specificity_ci95":wilson(tn,tn+fp),
            "confusion":{"tn":tn,"fp":fp,"fn":fn,"tp":tp}}


def choose(y,p):
    candidates = [(t,at_threshold(y,p,t)) for t in np.round(np.arange(.05,.951,.05),2)]
    feasible = [(t,m) for t,m in candidates if m["sensitivity"] >= .70]
    if not feasible:
        raise ValueError("No source threshold meets sensitivity target")
    t,m=max(feasible,key=lambda q:(q[1]["balanced_accuracy"],q[1]["specificity"],q[0]))
    return float(t),m


def run(cache,source_cache,download=False):
    paths={n:download_locked(n,cache,download=download,sources=EXTERNAL_GEO) for n in EXTERNAL_GEO}
    target,yt,_=load_dcf(paths["GSE104958_series_matrix.txt.gz"])
    original=parse_matrix("GSE45670",acquire("GSE45670",source_cache,download=download))
    ys=response_labels(original)
    platform=download_locked("GPL570.annot.gz",CACHE,download=download)
    source=align_genes(original.x.loc[ys.index],annotation(platform))
    target=align_genes(target,agilent_mapping(paths["GPL21185_platform.soft"]))
    genes=sorted(set(source.columns)&set(target.columns))
    xs,xt=rank_frame(source,genes),rank_frame(target,genes)
    oof=np.full(len(ys),np.nan)
    for tr,te in StratifiedKFold(5,shuffle=True,random_state=42).split(xs,ys):
        model=rf().fit(xs.iloc[tr],ys.iloc[tr])
        oof[te]=model.predict_proba(xs.iloc[te])[:,1]
    if not np.isfinite(oof).all():raise ValueError("Incomplete source OOF")
    threshold,source_oof=choose(ys,oof)
    score=rf().fit(xs,ys).predict_proba(xt)[:,1]
    result=at_threshold(yt,score,threshold)
    result["auc_ci95"]=auc_interval(yt,score)
    gate={k:result[k]>=lim for k,lim in (("roc_auc",.75),("sensitivity",.70),("specificity",.70))}
    report={"schema_version":1,"clinical_release":False,"whole_product_trl":4,
            "generated_at":datetime.now(timezone.utc).isoformat(),
            "protocol":PROTOCOL.name,"protocol_sha256":digest(PROTOCOL),
            "exploratory_reuse":True,"matched_regimen":False,"target_used_to_select_threshold":False,
            "source_cohort":"GSE45670","target_cohort":"GSE104958","threshold":threshold,
            "source_oof":source_oof,"target":result,"baseline_threshold_0_5":at_threshold(yt,score,.5),
            "gates":gate,"all_gates_passed":all(gate.values()),
            "sources":[provenance(p,EXTERNAL_GEO) for p in paths.values()]}
    write_json(DOCS/"external_response_threshold_followup.json",report)
    print(report,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,default=EXTERNAL_CACHE)
    p.add_argument("--source-cache",type=Path,default=ORIGINAL_CACHE)
    p.add_argument("--download",action="store_true")
    a=p.parse_args();run(a.cache,a.source_cache,a.download)
