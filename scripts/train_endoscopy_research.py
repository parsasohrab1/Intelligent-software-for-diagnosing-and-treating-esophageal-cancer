"""EEC-2022 author-split lesion localization, not cancer screening.
Use the original positive image/mask pairs. The non-EEC frames have ambiguous
patient overlap and are not used. Raw filenames and pixels remain in cache.
"""
import argparse
import hashlib
import io
import json
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, sobel
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from app.services.real_data.additional_sources import ROOT, digest, download_locked, provenance
from scripts.train_molecular_research import DOCS, write_json

EEC_CACHE = ROOT / "data" / "real_world" / "imaging" / "eec2022"
EEC = {"EEC.zip":("https://drive.usercontent.google.com/download?id=1hBHj4dy_dESjmq496TbZpLYXKIpnrSww&export=download&confirm=t",
                   "674728f1c81b502b3184f8704c72d888e5f7e94b5058de3414dc250f17bf8627")}
SOURCE = "https://github.com/lhaippp/YOHO"
COUNTS = {"train":1092,"val":135,"test":138}
AUTHOR_PATIENT_COUNTS={"train":225,"val":52,"test":50}
SIZE = 64
PROTOCOL=DOCS/"ADDITIONAL_REAL_DATA_PROTOCOL_2026-12-31.md"


def pairs(z, split):
    def entries(directory):
        prefix=f"EEC/{directory}/"
        out={}
        for item in z.infolist():
            p=PurePosixPath(item.filename)
            if item.is_dir() or str(p.parent)!=prefix.rstrip("/") or p.suffix.lower()!=".png": continue
            if item.file_size>5_000_000 or p.name in out: raise ValueError("Unexpected archive member")
            out[p.name]=item
        return out
    images, masks=entries(split), entries(split+"mask")
    if set(images)!=set(masks) or len(images)!=COUNTS[split]:
        raise ValueError("Missing or additional image/mask pairs")
    return [(images[key],masks[key]) for key in sorted(images)]


def decode(z, image, mask):
    with Image.open(io.BytesIO(z.read(image))) as im:
        if im.size!=(480,480) or im.mode!="RGB": raise ValueError("Unexpected EEC RGB shape")
        rgb=np.asarray(im,dtype=np.uint8)
        resized=np.asarray(im.resize((SIZE,SIZE),Image.Resampling.BILINEAR),dtype=np.float32)/255.
    with Image.open(io.BytesIO(z.read(mask))) as m:
        if m.size!=(480,480) or m.mode!="L": raise ValueError("Unexpected mask shape")
        a=np.asarray(m)
        if set(np.unique(a))!={0,1}: raise ValueError("Non-binary or empty positive mask")
        y=np.asarray(m.resize((SIZE,SIZE),Image.Resampling.NEAREST),dtype=np.uint8)
    if len(np.unique(y))!=2: raise ValueError("Reduced resolution lost lesion or background")
    return resized,y,hashlib.sha256(rgb.tobytes()).hexdigest()


def features(rgb):
    hsv=np.asarray(Image.fromarray(np.uint8(np.clip(rgb,0,1)*255)).convert("HSV"),dtype=np.float32)/255.
    gray=rgb@np.asarray([.299,.587,.114],dtype=np.float32)
    yy,xx=np.mgrid[0:SIZE,0:SIZE].astype(np.float32)/(SIZE-1)
    f=[rgb[:,:,i] for i in range(3)]+[hsv[:,:,i] for i in range(3)]
    f += [gray,xx,yy]
    for sigma in (1.,3.,6.):
        mean=gaussian_filter(gray,sigma=sigma)
        sd=np.sqrt(np.maximum(gaussian_filter(gray**2,sigma=sigma)-mean**2,0))
        f.extend([mean,sd,gray-mean])
    f.extend([np.hypot(sobel(gray,axis=0),sobel(gray,axis=1)),
              rgb[:,:,0]-rgb[:,:,1],rgb[:,:,1]-rgb[:,:,2]])
    return np.stack(f,axis=-1).reshape(SIZE*SIZE,-1).astype(np.float32)


def prepare(z, split, seen, *, sampling=False):
    rng=np.random.default_rng(42)
    X,y=[],[]
    duplicates, groups=0,set()
    for im,mask in pairs(z,split):
        basename=PurePosixPath(im.filename).stem
        # The naming schemes differ. These are filename prefixes, not verified
        # patient identifiers. The documented original split is kept as-is.
        group=(re.fullmatch(r"(.+)\d{3}OR",basename) if split=="train" else
               re.fullmatch(r"(.+?)(20(?:1[5-9]|2[0-5])(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{6})\d{2,4}_",basename))
        if group: groups.add(group.group(1))
        rgb,lab,sha=decode(z,im,mask)
        # Exclude duplicates within/across splits before fitting or evaluation.
        if sha in seen:
            duplicates+=1
            continue
        seen.add(sha)
        x=features(rgb); flat=lab.ravel()
        if sampling:
            ix=np.concatenate([rng.choice(np.flatnonzero(flat==cl),size=min(64,int((flat==cl).sum())),replace=False) for cl in (0,1)])
            x,flat=x[ix],flat[ix]
        X.append(x); y.append(flat)
    if not X: raise ValueError("No eligible EEC images")
    return np.concatenate(X),np.concatenate(y),len(X),duplicates,groups


def scores(y,prob,n,threshold):
    d=prob>=threshold
    y=y.astype(bool)
    if y.size!=n*SIZE*SIZE: raise ValueError("Image-level grouping corrupted")
    y=y.reshape(n,-1); d=d.reshape(n,-1)
    tp=np.sum(y&d,axis=1);fp=np.sum(~y&d,axis=1)
    fn=np.sum(y&~d,axis=1);tn=np.sum(~y&~d,axis=1)
    dice=2*tp/(2*tp+fp+fn); iou=tp/(tp+fp+fn)
    return {"images":n,"mean_dice":float(np.mean(dice)),"median_dice":float(np.median(dice)),
      "mean_iou":float(np.mean(iou)),"pixel_sensitivity":float(tp.sum()/(tp.sum()+fn.sum())),
      "pixel_specificity":float(tn.sum()/(tn.sum()+fp.sum())),
      "pixel_confusion":{"tp":int(tp.sum()),"fp":int(fp.sum()),"fn":int(fn.sum()),"tn":int(tn.sum())}}


def forest_json(model):
    trees=[]
    for e in model.estimators_:
        t=e.tree_; counts=t.value[:,0,:]
        trees.append({"children_left":t.children_left.tolist(),
                      "children_right":t.children_right.tolist(),"feature":t.feature.tolist(),
                      "threshold":t.threshold.tolist(),
                      "positive_probability":(counts[:,1]/counts.sum(axis=1)).tolist()})
    return {"type":"random_forest","trees":trees}


def lr_json(model):
    scale,clf=model[0],model[1]
    return {"type":"logistic","mean":scale.mean_.tolist(),"scale":scale.scale_.tolist(),
            "weights":clf.coef_[0].tolist(),"intercept":float(clf.intercept_[0])}


def predict_artifact(artifact, features):
    if artifact.get("clinical_release") is not False: raise ValueError("Not research artifact")
    if artifact["type"]=="logistic":
        from scipy.special import expit
        return expit((features-artifact["mean"])/artifact["scale"]@artifact["weights"]+artifact["intercept"])
    rows=np.asarray(features, dtype=np.float32)
    sums=np.zeros(len(rows), dtype=np.float64)
    for tree in artifact["trees"]:
        left=np.asarray(tree["children_left"]); right=np.asarray(tree["children_right"])
        feat=np.asarray(tree["feature"]); th=np.asarray(tree["threshold"]); p=np.asarray(tree["positive_probability"])
        nodes=np.zeros(len(rows),dtype=np.int32)
        while True:
            mask=left[nodes]!=-1
            if not mask.any(): break
            ids=np.flatnonzero(mask); n=nodes[ids]
            nodes[ids]=np.where(rows[ids,feat[n]]<=th[n],left[n],right[n])
        sums+=p[nodes]
    return sums/len(artifact["trees"])


def run(cache,download):
    path=download_locked("EEC.zip",cache,download=download,sources=EEC)
    with zipfile.ZipFile(path) as z:
        seen=set()
        train,yt,nt,dt,gt=prepare(z,"train",seen,sampling=True)
        val,yv,nv,dv,gv=prepare(z,"val",seen)
        models={"logistic":make_pipeline(StandardScaler(),LogisticRegression(max_iter=1000,random_state=42)).fit(train,yt),
                "random_forest":RandomForestClassifier(n_estimators=40,max_depth=8,min_samples_leaf=10,
                                                      random_state=42,n_jobs=4).fit(train,yt)}
        # Lock the best validation combination, never inspect test predictions for selection.
        candidates=[]
        for name,m in models.items():
            prob=m.predict_proba(val)[:,1]
            for threshold in (.35,.5,.65):
                candidates.append({"name":name,"threshold":threshold,**scores(yv,prob,nv,threshold)})
        winner=max(candidates,key=lambda d:d["mean_dice"])
        name=winner["name"]; threshold=winner["threshold"]
        model=models[name]
        artifact=lr_json(model) if name=="logistic" else forest_json(model)
        artifact.update({"clinical_release":False,"intended_use":"positive_EEC_lesion_localization_research",
                         "input_size":SIZE,"threshold":threshold,"feature_version":1})
        # Test is read only after model and threshold are fixed.
        test,ys,ns,ds,gs=prepare(z,"test",seen)
        pred=model.predict_proba(test)[:,1]; replay=predict_artifact(artifact,test)
        if not np.allclose(replay,pred,atol=1e-6): raise RuntimeError("Export does not replay")
        result=scores(ys,pred,ns,threshold)
        non_eec=sum(1 for i in z.infolist() if str(PurePosixPath(i.filename).parent)=="EEC/no-eec" and i.filename.endswith(".png"))
    # Model coefficients/trees only; no individual scores or image identifiers.
    model_dir=cache/"research_models"; model_dir.mkdir(parents=True,exist_ok=True)
    mp=model_dir/"eec_lesion_localization_research_model.json"; write_json(mp,artifact)
    report={"schema_version":1,"clinical_release":False,"whole_product_trl":4,
            "generated_at":datetime.now(timezone.utc).isoformat(),"source":provenance(path,EEC),
            "source_readme":SOURCE,"protocol":PROTOCOL.name,"protocol_sha256":digest(PROTOCOL),
            "training_images":nt,"validation_images":nv,"test_images":ns,"excluded_non_eec":non_eec,
            "duplicate_exclusions":{"train":dt,"val":dv,"test":ds},
            "author_reported_patients":AUTHOR_PATIENT_COUNTS,
            "inferred_filename_prefix_counts":{"train":len(gt),"val":len(gv),"test":len(gs)},
            "prefix_overlap":{"train_val":len(gt&gv),"train_test":len(gt&gs),"val_test":len(gv&gs)},
            "verified_patient_identity_linkage":False,"original_author_split":True,
            "input_size":SIZE,"training_pixels_sampled":len(yt),"validation_results":candidates,
            "selected_model":{"name":name,"threshold":threshold},"test":result,
            "artifact":{"file":mp.name,"sha256":digest(mp),"verified_replay":True,"storage":"private_ignored_imaging_cache"},
            "limitations":["Original author-defined split; independent patient linkage cannot be verified from differing filename conventions.",
                "Exact-pixel duplicates excluded; near-duplicates and external-site independence not established.",
                "Positive EEC masks only; non-EEC frames overlap patients, so no patient-level diagnostic sensitivity or specificity.",
                "64x64 image resolution; pixel metrics not clinical diagnosis; no external clinical environment.",
                "Full dataset shared by authors for research; test archive MIT statement, commercial rights of full archive not confirmed."]}
    write_json(DOCS/"eec_lesion_validation_2026-12-31.json",report)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--cache",type=Path,default=EEC_CACHE);p.add_argument("--download",action="store_true")
    a=p.parse_args();run(a.cache,a.download)
