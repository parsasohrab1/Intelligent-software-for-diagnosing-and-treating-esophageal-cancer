"""Separate cross-source positive/normal stress tests; no pooled diagnostic claims."""
from datetime import datetime, timezone
import json
import zipfile
import numpy as np
import torch
from app.services.real_data.additional_sources import digest, download_locked, provenance
from app.services.real_data.external_sources import EXTERNAL_CACHE, EXTERNAL_IMAGING
from scripts.train_endoscopy_research import EEC, EEC_CACHE
from scripts.train_endoscopy_cnn import load
from scripts.train_external_endoscopy import restore, normal_frames, fingerprint_tensor
from scripts.train_ugiad_classifier import features
from scripts.train_molecular_research import DOCS, wilson, write_json

PROTOCOL=DOCS/"UGIAD_CLASSIFIER_TRANSFER_PROTOCOL_2026-12-31.md"

def run():
    torch.set_num_threads(4)
    path=EEC_CACHE/"research_models"/"ugiad_classifier_research_model.json"
    expected=json.loads((DOCS/"ugiad_classifier_validation_2026-12-31.json").read_text())["artifact"]["sha256"]
    if digest(path)!=expected:raise ValueError("Classifier artifact mismatch")
    a=json.loads(path.read_text())
    if a["clinical_release"] is not False:raise ValueError("Invalid release guard")
    model=restore(EEC_CACHE/"research_models"/"eec_cnn_research_model.json")
    eec=download_locked("EEC.zip",EEC_CACHE,sources=EEC)
    gastro=download_locked("Gastrovision.zip",EXTERNAL_CACHE,sources=EXTERNAL_IMAGING)
    with zipfile.ZipFile(eec) as z:
        x,y,d=load(z,"test",set())
    with zipfile.ZipFile(gastro) as z:
        n,dn=normal_frames(z,fingerprint_tensor(x))
    def predict(t):
        f=features(t.numpy(),model)
        q=(f-np.array(a["mean"]))/np.array(a["scale"])
        p=1/(1+np.exp(-(q@np.array(a["weights"])+a["intercept"])))
        return p>=.5
    tp=int(predict(x).sum())
    tn=int((~predict(n)).sum())
    report={"schema_version":1,"clinical_release":False,"whole_product_trl":4,
            "generated_at":datetime.now(timezone.utc).isoformat(),"protocol":PROTOCOL.name,
            "protocol_sha256":digest(PROTOCOL),"exploratory_reuse":True,
            "independent_patient_validation":False,"pooled_metrics":False,
            "eec_positive":{"n":len(x),"detected":tp,"sensitivity":tp/len(x),"ci95":wilson(tp,len(x))},
            "gastrovision_normal":{"n":len(n),"correct_normal":tn,"specificity":tn/len(n),"ci95":wilson(tn,len(n))},
            "duplicate_exclusions":{"eec":d,"gastrovision":dn},"classifier_sha256":expected,
            "sources":[provenance(eec,EEC),provenance(gastro,EXTERNAL_IMAGING)],
            "limitations":["Separate sources by class; center confounding precludes pooled metrics.",
                           "EEC test reused at study level and encoder has EEC training history.",
                           "No patient-level diagnosis, clinical release or matched clinical setting."]}
    write_json(DOCS/"ugiad_classifier_transfer_2026-12-31.json",report)
    print(report,flush=True)

if __name__=="__main__":
    run()
