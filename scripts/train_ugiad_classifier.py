"""Dedicated exploratory image classifier on the author's UGIAD split."""
import argparse
import csv
import io
from datetime import datetime, timezone
from pathlib import Path
import zipfile

import numpy as np
import torch
from PIL import Image
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from app.services.real_data.additional_sources import digest, download_locked, provenance
from app.services.real_data.external_sources import EXTERNAL_CACHE, EXTERNAL_IMAGING
from scripts.train_external_endoscopy import read_rgb, restore, PIXEL_THRESHOLD
from scripts.train_endoscopy_research import EEC_CACHE
from scripts.train_molecular_research import DOCS, metrics, write_json

PROTOCOL=DOCS/"UGIAD_CLASSIFIER_PROTOCOL_2026-12-31.md"


def manifest(z):
    groups={}
    seen=set()
    for split in ("train&val","test"):
        xs,ys=[],[]
        for disease,label in (("normal",0),("esophageal_neoplasm",1)):
            root=f"UGIAD-dataset/splits/{disease}/esophagus/{split}.csv"
            rows=list(csv.reader(io.StringIO(z.read(root).decode("utf-8"))))
            for row in rows:
                if len(row)!=1 or "/" in row[0] or "\\" in row[0]:
                    raise ValueError("Invalid author split entry")
                filename=f"UGIAD-dataset/images/{disease}/esophagus/{row[0]}"
                if filename not in z.namelist():
                    if (split,disease,row[0]) != ("train&val","esophageal_neoplasm","EN_E_0223.png"):
                        raise ValueError("Unexpected missing author split member")
                    continue
                member=z.getinfo(filename)
                im,h=read_rgb(z,member)
                if h in seen:
                    raise ValueError("Duplicate resized image across or within author split")
                seen.add(h)
                xs.append(im);ys.append(label)
        groups[split]=(np.stack(xs),np.asarray(ys))
    if (len(groups["train&val"][1]),len(groups["test"][1]))!=(254,65):
        raise ValueError("Author split incomplete")
    return groups


def features(x,model):
    out=[]
    model.eval()
    with torch.no_grad():
        for a in torch.from_numpy(x).split(32):
            f1=model.a(a)
            f2=model.b(torch.nn.functional.max_pool2d(f1,2))
            f3=model.c(torch.nn.functional.max_pool2d(f2,2))
            p=model(a).sigmoid()
            pooled=[]
            for f in (f1,f2,f3):
                pooled += [f.mean((2,3)), f.std((2,3)), f.amax((2,3))]
            pooled.append(torch.cat([p.mean((2,3)),p.amax((2,3)),(p>=PIXEL_THRESHOLD).float().mean((2,3))],1))
            out.append(torch.cat(pooled,1).numpy())
    engineered=[]
    for a in x:
        rgb=a.transpose(1,2,0)
        hsv=np.asarray(Image.fromarray(np.rint(rgb*255).astype(np.uint8)).convert("HSV"))/255.
        vals=[]
        gray=rgb@np.array([.299,.587,.114])
        gy,gx=np.gradient(gray)
        angle=(np.arctan2(gy,gx)+np.pi)%(2*np.pi)
        magnitude=np.hypot(gx,gy)
        for y in range(0,64,16):
            for col in range(0,64,16):
                sl=np.s_[y:y+16,col:col+16]
                block=np.concatenate([rgb[sl],hsv[sl]],axis=2).reshape(-1,6)
                vals.extend(np.quantile(block,[.1,.5,.9],axis=0).ravel())
                h=np.histogram(angle[sl],bins=8,range=(0,2*np.pi),weights=magnitude[sl])[0]
                vals.extend(h/(h.sum()+1e-9))
        engineered.append(vals)
    return np.concatenate([np.concatenate(out),np.asarray(engineered)],axis=1)


def run(cache,eec_cache,download=False):
    torch.set_num_threads(4)
    path=download_locked("UGIAD.zip",cache,download=download,sources=EXTERNAL_IMAGING)
    frozen=restore(eec_cache/"research_models"/"eec_cnn_research_model.json")
    with zipfile.ZipFile(path) as z: groups=manifest(z)
    a,ya=groups["train&val"];b,yb=groups["test"]
    x,xt=features(a,frozen),features(b,frozen)
    lr=GridSearchCV(make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000,class_weight="balanced",random_state=42)),
                    {"logisticregression__C":[.01,.1,1.,10.]},scoring="roc_auc",
                    cv=StratifiedKFold(5,shuffle=True,random_state=42),n_jobs=1).fit(x,ya)
    models={"primary_lr":lr,"fixed_rf":RandomForestClassifier(n_estimators=300,class_weight="balanced",
              min_samples_leaf=2,random_state=42,n_jobs=2).fit(x,ya),
            "dummy":DummyClassifier(strategy="prior").fit(x,ya)}
    result={k:metrics(yb,m.predict_proba(xt)[:,1]) for k,m in models.items()}
    scaler=lr.best_estimator_.named_steps["standardscaler"]
    classifier=lr.best_estimator_.named_steps["logisticregression"]
    artifact={"clinical_release":False,"intended_use":"research_only","feature_schema":"frozen_minunet_color_hog_v1",
              "mean":scaler.mean_.tolist(),"scale":scaler.scale_.tolist(),
              "weights":classifier.coef_[0].tolist(),"intercept":float(classifier.intercept_[0]),"threshold":.5}
    mp=eec_cache/"research_models"/"ugiad_classifier_research_model.json"
    write_json(mp,artifact)
    r=json_load(mp)
    q=(xt-np.array(r["mean"]))/np.array(r["scale"])
    p=1/(1+np.exp(-(q@np.array(r["weights"])+r["intercept"])))
    assert np.allclose(p,lr.predict_proba(xt)[:,1],atol=1e-10)
    report={"schema_version":1,"clinical_release":False,"whole_product_trl":4,
            "generated_at":datetime.now(timezone.utc).isoformat(),"protocol":PROTOCOL.name,
            "protocol_sha256":digest(PROTOCOL),"exploratory_reuse":True,"patient_level_validation":False,
            "independent_validation":False,"training_images":len(ya),"training_positive":int(ya.sum()),
            "author_missing_train_member":1,"unlisted_actual_image_excluded":1,
            "test_images":len(yb),"test_positive":int(yb.sum()),"feature_count":x.shape[1],
            "selected_hyperparameters":lr.best_params_,"metrics":result,
            "source":provenance(path,EXTERNAL_IMAGING),
            "artifact":{"file":mp.name,"sha256":digest(mp),"verified_replay":True,"private_cache":True}}
    write_json(DOCS/"ugiad_classifier_validation_2026-12-31.json",report)
    print(report,flush=True)


def json_load(p):
    import json
    return json.loads(p.read_text())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,default=EXTERNAL_CACHE)
    p.add_argument("--eec-cache",type=Path,default=EEC_CACHE)
    p.add_argument("--download",action="store_true")
    a=p.parse_args();run(a.cache,a.eec_cache,a.download)
