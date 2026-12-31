"""Compact U-Net research segmentation on the same author-provided EEC split."""
import argparse
import copy
import json
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import torch
from torch import nn
import torch.nn.functional as F

from app.services.real_data.additional_sources import digest, download_locked, provenance
from scripts.train_endoscopy_research import EEC, EEC_CACHE, SIZE, pairs, decode, scores
from scripts.train_molecular_research import DOCS, write_json

PROTOCOL=DOCS/"EEC_CNN_PROTOCOL_2026-12-31.md"

def conv(i,o):
    return nn.Sequential(nn.Conv2d(i,o,3,padding=1),nn.GroupNorm(4,o),nn.ReLU(),
                         nn.Conv2d(o,o,3,padding=1),nn.GroupNorm(4,o),nn.ReLU())

class MiniUNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.a=conv(3,8); self.b=conv(8,16); self.c=conv(16,32)
        self.d=conv(48,16); self.e=conv(24,8); self.out=nn.Conv2d(8,1,1)
    def forward(self,x):
        a=self.a(x); b=self.b(F.max_pool2d(a,2)); c=self.c(F.max_pool2d(b,2))
        d=self.d(torch.cat([F.interpolate(c,scale_factor=2,mode="nearest"),b],dim=1))
        e=self.e(torch.cat([F.interpolate(d,scale_factor=2,mode="nearest"),a],dim=1))
        return self.out(e)

def load(z,split,seen):
    xs,ys=[],[]; excluded=0
    for im,ma in pairs(z,split):
        x,y,sha=decode(z,im,ma)
        if sha in seen:
            excluded+=1;continue
        seen.add(sha)
        xs.append(np.moveaxis(x,-1,0));ys.append(y[None,:,:])
    return torch.from_numpy(np.stack(xs)),torch.from_numpy(np.stack(ys)).float(),excluded

def probs(model,x):
    model.eval()
    with torch.no_grad():
        return torch.cat([model(x[i:i+32]).sigmoid().cpu() for i in range(0,len(x),32)]).numpy()

def loss_fn(logit,y):
    p=logit.sigmoid(); inter=(p*y).sum((1,2,3))
    dice=(2*inter+1)/(p.sum((1,2,3))+y.sum((1,2,3))+1)
    return F.binary_cross_entropy_with_logits(logit,y)+1-dice.mean()

def run(cache,download=False):
    torch.manual_seed(42)
    torch.set_num_threads(4)
    torch.use_deterministic_algorithms(True)
    path=download_locked("EEC.zip",cache,download=download,sources=EEC)
    with zipfile.ZipFile(path) as z:
        seen=set()
        x,y,dt=load(z,"train",seen)
        xv,yv,dv=load(z,"val",seen)
        model=MiniUNet()
        opt=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.0001)
        rng=torch.Generator().manual_seed(42)
        hist=[]; best=-1; state=None; threshold=None; best_epoch=None
        for ep in range(1,13):
            model.train(); ls=[]
            for ix in torch.randperm(len(x),generator=rng).split(32):
                a,b=x[ix],y[ix]
                flip=torch.rand(len(ix),generator=rng)<.5
                a[flip]=a[flip].flip(-1);b[flip]=b[flip].flip(-1)
                opt.zero_grad();loss=loss_fn(model(a),b);loss.backward();opt.step()
                ls.append(float(loss.detach()))
            p=probs(model,xv)
            candidates=[(t,scores(yv.numpy().ravel(),p.ravel(),len(xv),t)) for t in (.35,.5,.65)]
            t,v=max(candidates,key=lambda q:q[1]["mean_dice"])
            hist.append({"epoch":ep,"mean_train_loss":float(np.mean(ls)),"best_val_threshold":t,
                         "val_mean_dice":v["mean_dice"]})
            print("epoch",ep,"train loss",round(np.mean(ls),4),"validation dice",round(v["mean_dice"],4),flush=True)
            if v["mean_dice"]>best:
                best=v["mean_dice"];best_epoch=ep;threshold=t;state=copy.deepcopy(model.state_dict())
        model.load_state_dict(state)
        # Test pixels decoded only after checkpoint and threshold selected.
        xt,yt,ds=load(z,"test",seen)
        p=probs(model,xt)
        result=scores(yt.numpy().ravel(),p.ravel(),len(xt),threshold)
    # JSON state, no executable pickle. Verify exact artifact replay.
    artifact={"format":"MiniUNet-v1","input_size":SIZE,"clinical_release":False,
              "intended_use":"positive_EEC_lesion_localization_research","threshold":threshold,
              "state_dict":{k:v.cpu().tolist() for k,v in state.items()}}
    model_dir=cache/"research_models"; model_dir.mkdir(parents=True,exist_ok=True)
    mp=model_dir/"eec_cnn_research_model.json";write_json(mp,artifact)
    reload=MiniUNet(); parsed=json.loads(mp.read_text())
    reload.load_state_dict({k:torch.tensor(v,dtype=state[k].dtype) for k,v in parsed["state_dict"].items()})
    if not np.allclose(p,probs(reload,xt),atol=1e-6): raise RuntimeError("CNN replay failed")
    report={"schema_version":1,"clinical_release":False,"whole_product_trl":4,
      "generated_at":datetime.now(timezone.utc).isoformat(),"protocol":PROTOCOL.name,
      "protocol_sha256":digest(PROTOCOL),"source":provenance(path,EEC),"torch_version":torch.__version__,
      "training_images":len(x),"validation_images":len(xv),"test_images":len(xt),
      "duplicate_exclusions":{"train":dt,"val":dv,"test":ds},"epochs":hist,
      "selected_epoch":best_epoch,"validation_mean_dice":best,"selected_threshold":threshold,
      "test":result,"artifact":{"file":mp.name,"sha256":digest(mp),"verified_replay":True,"storage":"private_ignored_imaging_cache"},
      "limitations":["Exploratory reuse of EEC test study; independent external site needed.",
                     "Positive frames only; pixel localization is not patient-level cancer diagnosis.",
                     "Full archive commercial data rights unconfirmed; research only."]}
    write_json(DOCS/"eec_cnn_validation_2026-12-31.json",report)
    print(json.dumps(report,indent=2),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--cache",type=Path,default=EEC_CACHE);p.add_argument("--download",action="store_true");a=p.parse_args();run(a.cache,a.download)
