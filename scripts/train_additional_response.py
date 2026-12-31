"""Research-only internally validated response models on two additional cohorts."""
import argparse
import csv
import gzip
import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from scipy.stats import rankdata
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif, VarianceThreshold
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.services.real_data.additional_sources import CACHE, GEO, digest, download_locked, provenance
from app.services.real_data.molecular import CACHE as ORIGINAL_CACHE, acquire, parse_matrix, response_labels
from scripts.train_molecular_research import metrics, write_json, DOCS

PROTOCOL = DOCS / "ADDITIONAL_REAL_DATA_PROTOCOL_2026-12-31.md"


def series(path: Path):
    fields, characteristics, data = {}, {}, []
    started = ended = False
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.startswith("!series_matrix_table_begin"):
                started = True
            elif line.startswith("!series_matrix_table_end"):
                ended = True
                break
            elif started:
                data.append(line)
            elif line.startswith("!Sample_"):
                row = next(csv.reader([line], delimiter="\t"))
                key, vals = row[0], row[1:]
                if key == "!Sample_characteristics_ch1":
                    pairs = [v.split(": ", 1) for v in vals]
                    if any(len(p) != 2 for p in pairs) or len({p[0] for p in pairs}) != 1:
                        raise ValueError("Inconsistent characteristic labels")
                    if pairs[0][0] in characteristics: raise ValueError("Duplicate characteristic")
                    characteristics[pairs[0][0]] = [p[1] for p in pairs]
                elif key in ("!Sample_title", "!Sample_geo_accession", "!Sample_platform_id", "!Sample_description"):
                    fields[key] = vals
    if not (started and ended and data): raise ValueError("Incomplete GEO series")
    ids = fields["!Sample_geo_accession"]
    if len(ids) != len(set(ids)): raise ValueError("Duplicate GEO IDs")
    meta = pd.DataFrame({**characteristics, "title":fields["!Sample_title"],
                         "platform":fields["!Sample_platform_id"]}, index=ids)
    if "!Sample_description" in fields: meta["description"] = fields["!Sample_description"]
    x = pd.read_csv(io.StringIO("".join(data)), sep="\t", index_col=0)
    if list(x.columns) != ids or x.index.has_duplicates: raise ValueError("Invalid matrix alignment")
    return meta, x.T.astype(float)


def ensure_xy(x, y, n, positives):
    if len(x) != n or len(y) != n or int(y.sum()) != positives or not x.index.equals(y.index):
        raise ValueError("Unexpected sample count or label alignment")
    if x.index.has_duplicates or x.columns.has_duplicates or not np.isfinite(x.to_numpy()).all():
        raise ValueError("Duplicate or non-finite observations")
    return x, y.astype(int)


def load_ccrt(paths):
    meta, header = series(paths["GSE199630_series_matrix.txt.gz"])
    if len(meta) != 28 or set(meta.platform) != {"GPL18573"} or not header.empty:
        raise ValueError("Unexpected GSE199630 metadata")
    ids = meta.title.str.extract(r"^(\d+T) Esophageal Squamous Cell Carcinoma$", expand=False)
    if ids.isna().any() or ids.duplicated().any(): raise ValueError("Ambiguous specimen ID")
    frame = pd.read_csv(paths["GSE199630_ESCC28-CPM.txt.gz"], sep="\t", compression="gzip")
    sample_cols = [c for c in frame if re.fullmatch(r"\d+T", c)]
    if set(sample_cols) != set(ids): raise ValueError("CPM column-to-title mismatch")
    symbols = frame["Gene Symbol"].astype("string").str.strip()
    good = symbols.str.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", na=False)
    matrix = frame.loc[good, sample_cols].apply(pd.to_numeric, errors="raise")
    matrix.index = symbols[good].str.upper()
    matrix = matrix.groupby(level=0).median()
    if (matrix.to_numpy() < 0).any(): raise ValueError("Invalid CPM")
    x = matrix.loc[:, ids].T
    x.index = meta.index
    y = meta["ccrt response"].map({"good": 1, "poor": 0})
    if y.isna().any(): raise ValueError("Missing response label")
    return ensure_xy(x, y, 28, 16)


def load_blood(paths):
    meta, x = series(paths["GSE43519_series_matrix.txt.gz"])
    if len(meta) != 42 or set(meta.platform) != {"GPL6884"}: raise ValueError("Wrong blood cohort")
    paired = meta.groupby("patient identifier")
    if len(paired) != 21 or not all(len(g) == 2 and set(g.treatment) == {"none", "neoadjuvant chemoradiation"}
                              and g["patient response"].nunique() == 1 for _,g in paired):
        raise ValueError("Pairing / pre-post status inconsistent")
    pre = meta[meta.treatment == "none"]
    y = pre["patient response"].map({"complete": 1, "non-complete": 0})
    if y.isna().any() or pre["patient identifier"].duplicated().any(): raise ValueError("Invalid outcomes")
    return ensure_xy(x.loc[pre.index], y, 21, int(y.sum()))


def lr():
    return Pipeline([
        ("vary", VarianceThreshold()), ("select", SelectKBest(f_classif, k=25)),
        ("scale", StandardScaler()),
        ("clf", LogisticRegression(class_weight="balanced", max_iter=1500, random_state=42)),
    ])


def rf():
    return Pipeline([
        ("vary", VarianceThreshold()), ("select", SelectKBest(f_classif, k=25)),
        ("clf", RandomForestClassifier(n_estimators=200, min_samples_leaf=2,
                                       class_weight="balanced", random_state=42, n_jobs=1)),
    ])


def search(x, y, seed):
    inner = StratifiedKFold(3, shuffle=True, random_state=seed)
    return GridSearchCV(lr(), {"select__k": [5,10,25], "clf__C":[.01,.1,1.]},
                        scoring="roc_auc", cv=inner, n_jobs=1, error_score="raise").fit(x,y)


def evaluate(x: pd.DataFrame, y: pd.Series):
    minority = int(y.value_counts().min())
    if minority < 4: raise ValueError("Too few cases in minority outcome")
    nfolds = min(5, minority)
    outer = StratifiedKFold(nfolds, shuffle=True, random_state=42)
    outputs = {k:np.full(len(y), np.nan) for k in ("dummy", "nested_lr", "fixed_rf")}
    choices = []
    for i,(train,test) in enumerate(outer.split(x,y),1):
        if set(train) & set(test): raise ValueError("Split overlap")
        a,b=x.iloc[train],y.iloc[train]
        models={"dummy":DummyClassifier(strategy="prior").fit(a,b),
                "nested_lr":search(a,b,42+i), "fixed_rf":rf().fit(a,b)}
        choices.append({"fold":i,"n_train":len(train),"n_test":len(test),
                        "selected":models["nested_lr"].best_params_})
        for k,model in models.items(): outputs[k][test] = model.predict_proba(x.iloc[test])[:,1]
    if any(not np.isfinite(v).all() for v in outputs.values()): raise ValueError("Incomplete OOF")
    final = search(x,y,42).best_estimator_
    kept = np.asarray(x.columns)[final.named_steps["vary"].get_support()]
    names = kept[final.named_steps["select"].get_support()]
    scale = final.named_steps["scale"]; clf = final.named_steps["clf"]
    artifact={"clinical_release":False,"intended_use":"research_only",
              "features":names.tolist(),"mean":scale.mean_.tolist(),"scale":scale.scale_.tolist(),
              "weights":clf.coef_[0].tolist(),"intercept":float(clf.intercept_[0]),"threshold":.5}
    return {"outer_folds":nfolds,"metrics":{k:metrics(y,v) for k,v in outputs.items()},
            "folds":choices,"external_validation":False}, artifact


def run(cache:Path, download:bool):
    paths={name:download_locked(name,cache,download=download) for name in GEO if name.startswith(("GSE199630", "GSE43519", "GSE207526"))}
    ccrt,yc = load_ccrt(paths)
    blood,yb = load_blood(paths)
    cr,ca=evaluate(np.log1p(ccrt),yc)
    br,ba=evaluate(blood,yb)
    ca["input_transform"]="log1p_processed_CPM"; ba["input_transform"]="GEO_processed_intensity"
    artifacts={}
    for k,a in (("ccrt_rnaseq",ca),("blood_precrt",ba)):
        p=DOCS/f"additional_{k}_research_model.json"; write_json(p,a); artifacts[k]={"file":p.name,"sha256":digest(p)}
    meta,header=series(paths["GSE207526_series_matrix.txt.gz"])
    # Dataset has expression but no per-specimen response label in the series metadata.
    if len(meta)!=120 or not header.empty or set(meta.platform)!={"GPL18573"}: raise ValueError("Unexpected EAC metadata")
    eac_path=paths["GSE207526_110.EAC.and.10.Normal.for.GSEA.txt.gz"]
    eac=pd.read_csv(eac_path,sep="\t",compression="gzip")
    report={"schema_version":1,"clinical_release":False,"whole_product_trl":4,
            "generated_at":datetime.now(timezone.utc).isoformat(),"protocol":PROTOCOL.name,
            "protocol_sha256":digest(PROTOCOL),"sklearn_version":sklearn.__version__,
            "sources":[provenance(p) for p in paths.values()],
            "ccrt_rnaseq":{"cohort":"GSE199630","n":len(yc),"positive":int(yc.sum()),
                           "features":ccrt.shape[1],"endpoint":"good vs poor CCRT response",**cr},
            "blood_precrt":{"cohort":"GSE43519","n":len(yb),"positive":int(yb.sum()),
                            "excluded_post_treatment":21,"features":blood.shape[1],
                            "endpoint":"complete vs non-complete response",**br},
            "eac":{"cohort":"GSE207526","metadata_samples":len(meta),
                   "expression_rows":len(eac),"expression_columns":len(eac.columns),
                   "response_labels_available":False,"trained":False},
            "artifacts":artifacts,"limitations":["Distinct outcomes and assays; no external validation of prior pCR model.",
                         "Internal small cohorts, no clinical deployment. EAC response labels unavailable."]}
    write_json(DOCS/"additional_response_validation_2026-12-31.json",report)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--cache",type=Path,default=CACHE);p.add_argument("--download",action="store_true")
    a=p.parse_args();run(a.cache,a.download)
