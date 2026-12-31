import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.endpoints import real_data
from app.services.real_data.additional_sources import CACHE,GEO,digest,download_locked
from scripts.train_additional_response import load_ccrt,load_blood
from scripts.train_perfect_response import load as load_perfect, NAMES
from scripts.train_endoscopy_research import scores,SIZE,EEC,EEC_CACHE, pairs,decode
from scripts.train_molecular_research import DOCS
import zipfile

class AdditionalResearchTests(unittest.TestCase):
    def setUp(self):
        app=FastAPI()
        app.include_router(real_data.router,prefix="/real-data")
        self.client=TestClient(app)

    def test_source_registry_and_hash_failure(self):
        self.assertEqual(len(GEO),8)
        with TemporaryDirectory() as d:
            p=Path(d); name=next(iter(GEO))
            (p/name).write_bytes(b"not a valid locked file")
            with self.assertRaises(ValueError): download_locked(name,p)
            with self.assertRaises(ValueError): download_locked("../escape",p)

    def test_real_ccrt_and_pre_blood_if_available(self):
        names=["GSE199630_series_matrix.txt.gz","GSE199630_ESCC28-CPM.txt.gz","GSE43519_series_matrix.txt.gz"]
        if not all((CACHE/n).is_file() for n in names): self.skipTest("Locked source cache absent")
        paths={n:download_locked(n) for n in names}
        x,y=load_ccrt(paths)
        self.assertEqual((len(y),int(y.sum())),(28,16))
        x,y=load_blood(paths)
        self.assertEqual((len(y),int(y.sum())),(21,10))

    def test_real_perfect_baseline_only_if_available(self):
        if not all((CACHE/n).is_file() for n in NAMES): self.skipTest("Locked source cache absent")
        x,y,flow=load_perfect({n:download_locked(n) for n in NAMES})
        self.assertEqual(flow["source_specimens"],77)
        self.assertEqual(len(y)+flow["excluded_nonbaseline"]+flow["excluded_unlabeled_baseline"],77)
        self.assertEqual(len(x),len(y))

    def test_real_eec_pair_decode_if_available(self):
        path=EEC_CACHE/"EEC.zip"
        if not path.is_file(): self.skipTest("EEC private cache absent")
        self.assertEqual(digest(path), EEC[path.name][1])
        with zipfile.ZipFile(path) as z:
            self.assertEqual([len(pairs(z,s)) for s in ("train","val","test")],[1092,135,138])
            rgb,y,sha=decode(z,*pairs(z,"test")[0])
        self.assertEqual(rgb.shape,(SIZE,SIZE,3))
        self.assertEqual(set(np.unique(y)),{0,1})

    def test_segmentation_metrics(self):
        yy=np.tile([0,1], SIZE*SIZE//2)
        s=scores(yy,yy.astype(float),1,.5)
        self.assertEqual(s["mean_dice"],1)
        self.assertEqual(s["pixel_specificity"],1)

    def test_response_and_imaging_api_contract(self):
        r=self.client.get("/real-data/additional-validation")
        self.assertEqual(r.status_code,200)
        d=r.json()
        self.assertFalse(d["clinical_release"]);self.assertEqual(d["whole_product_trl"],4)
        self.assertFalse(d["response"]["eac"]["response_labels_available"])
        self.assertFalse(d["transport"]["independent_pcr_validation"])
        self.assertFalse(d["perfect"]["external_validation"])
        self.assertEqual(d["imaging"]["test"]["images"],138)
        self.assertEqual(d["imaging_cnn"]["test"]["images"],138)
        self.assertEqual(self.client.post("/real-data/additional-validation").status_code,405)
        for file in ("additional_response_validation_2026-12-31.json","response_transport_2026-12-31.json",
                     "perfect_response_validation_2026-12-31.json","eec_lesion_validation_2026-12-31.json",
                     "eec_cnn_validation_2026-12-31.json"):
            report=json.loads((DOCS/file).read_text())
            self.assertEqual(digest(DOCS/report["protocol"]),report["protocol_sha256"])

    def test_api_missing_tampered_report_fails_closed(self):
        with TemporaryDirectory() as d, patch.object(real_data,"VALIDATION_DIR",Path(d)):
            self.assertEqual(self.client.get("/real-data/additional-validation").status_code,404)
            (Path(d)/"additional_response_validation_2026-12-31.json").write_text('{"clinical_release":true,"whole_product_trl":4}')
            self.assertEqual(self.client.get("/real-data/additional-validation").status_code,503)

    def test_response_artifacts_hashes(self):
        r=json.loads((DOCS/"additional_response_validation_2026-12-31.json").read_text())
        p=json.loads((DOCS/"perfect_response_validation_2026-12-31.json").read_text())
        for a in [*r["artifacts"].values(),p["artifact"]]:
            path=DOCS/a["file"]
            self.assertEqual(digest(path),a["sha256"])
            self.assertFalse(json.loads(path.read_text())["clinical_release"])

if __name__=="__main__":
    unittest.main()
