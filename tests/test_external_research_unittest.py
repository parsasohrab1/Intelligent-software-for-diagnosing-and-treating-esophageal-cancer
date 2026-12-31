import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.endpoints import real_data
from app.services.real_data.additional_sources import digest, download_locked
from app.services.real_data.external_sources import EXTERNAL_CACHE, EXTERNAL_GEO, EXTERNAL_IMAGING
from scripts.train_external_response import load_dcf, agilent_mapping
from scripts.train_molecular_research import DOCS


class ExternalResearchTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(real_data.router)
        self.client = TestClient(app)

    def test_api_contract(self):
        r = self.client.get("/external-validation")
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertIs(d["clinical_release"], False)
        self.assertEqual(d["whole_product_trl"], 4)
        self.assertIs(d["response"]["independent_cohort"], True)
        self.assertIs(d["response"]["matched_regimen"], False)
        self.assertIs(d["response"]["dcf_internal_cv"]["external_validation"], False)
        self.assertIs(d["response_threshold"]["exploratory_reuse"], True)
        self.assertIs(d["endoscopy"]["patient_level_validation"], False)
        self.assertIs(d["endoscopy"]["malignancy_histology_confirmed"], False)
        self.assertIs(d["ugiad_classifier"]["independent_validation"], False)
        self.assertIs(d["ugiad_transfer"]["pooled_metrics"], False)
        self.assertEqual(d["ugiad_classifier"]["test_images"], 65)
        self.assertEqual(self.client.post("/external-validation").status_code, 405)

    def test_report_hashes(self):
        for filename in ("external_response_validation_2026-12-31.json",
                         "external_response_threshold_followup.json",
                         "external_endoscopy_validation_2026-12-31.json",
                         "ugiad_classifier_validation_2026-12-31.json",
                         "ugiad_classifier_transfer_2026-12-31.json"):
            d = json.loads((DOCS / filename).read_text())
            self.assertEqual(digest(DOCS / d["protocol"]), d["protocol_sha256"])
        d = json.loads((DOCS / "external_response_validation_2026-12-31.json").read_text())
        self.assertEqual(digest(DOCS / d["artifact"]["file"]), d["artifact"]["sha256"])

    def test_metrics_and_exclusions(self):
        d = self.client.get("/external-validation").json()
        r = d["response"]
        self.assertEqual((r["target_n"], r["target_positive"]), (38, 9))
        self.assertEqual(sum(r["target_exclusions"].values()) + r["target_n"], 46)
        i = d["endoscopy"]
        self.assertEqual(i["source_training_frames"], 1081)
        self.assertEqual(i["weak_normal_training_frames"], 140)
        for group, expected in (("esophagus", (222, 98)), ("squamocolumnar_junction", (35, 96))):
            for k in ("baseline", "fine_tuned"):
                m = i["external"][group][k]
                self.assertEqual((m["positive"], m["negative"]), expected)
                c = m["confusion"]
                self.assertEqual(c["tp"]+c["fn"], m["positive"])
                self.assertEqual(c["tn"]+c["fp"], m["negative"])
                self.assertAlmostEqual(m["sensitivity"], c["tp"]/m["positive"])
                self.assertAlmostEqual(m["specificity"], c["tn"]/m["negative"])

    def test_missing_and_bad_scope_fail_closed(self):
        with TemporaryDirectory() as d, patch.object(real_data, "VALIDATION_DIR", Path(d)):
            self.assertEqual(self.client.get("/external-validation").status_code, 404)
            (Path(d) / "external_response_validation_2026-12-31.json").write_text(
                '{"clinical_release":true,"whole_product_trl":4}')
            self.assertEqual(self.client.get("/external-validation").status_code, 503)
        with TemporaryDirectory() as d, patch.object(real_data, "VALIDATION_DIR", Path(d)):
            for filename in ("external_response_validation_2026-12-31.json",
                             "external_response_threshold_followup.json",
                             "external_endoscopy_validation_2026-12-31.json",
                         "ugiad_classifier_validation_2026-12-31.json",
                         "ugiad_classifier_transfer_2026-12-31.json"):
                (Path(d) / filename).write_bytes((DOCS / filename).read_bytes())
            target = Path(d) / "external_endoscopy_validation_2026-12-31.json"
            report = json.loads(target.read_text())
            report["patient_level_validation"] = True
            target.write_text(json.dumps(report))
            self.assertEqual(self.client.get("/external-validation").status_code, 503)

    def test_locked_geo_if_present(self):
        if not all((EXTERNAL_CACHE / n).exists() for n in EXTERNAL_GEO):
            self.skipTest("Raw GEO cache not available")
        paths = {n:download_locked(n,EXTERNAL_CACHE,sources=EXTERNAL_GEO) for n in EXTERNAL_GEO}
        x,y,reasons = load_dcf(paths["GSE104958_series_matrix.txt.gz"])
        self.assertEqual((len(y), int(y.sum()), len(x)), (38,9,38))
        self.assertEqual(reasons["conflicting_outcome"], 1)
        self.assertGreater(len(agilent_mapping(paths["GPL21185_platform.soft"])), 10000)

    def test_locked_images_if_present(self):
        if not all((EXTERNAL_CACHE / n).exists() for n in EXTERNAL_IMAGING):
            self.skipTest("Private image cache not available")
        for name in EXTERNAL_IMAGING:
            p=download_locked(name,EXTERNAL_CACHE,sources=EXTERNAL_IMAGING)
            with zipfile.ZipFile(p) as z:
                self.assertGreater(len(z.namelist()), 3000)
        ug=EXTERNAL_CACHE/"UGIAD.zip"
        with zipfile.ZipFile(ug) as z:
            self.assertEqual(sum(n.startswith("UGIAD-dataset/images/normal/esophagus/") and n.endswith(".png") for n in z.namelist()),98)
            self.assertEqual(sum(n.startswith("UGIAD-dataset/images/esophageal_neoplasm/esophagus/") and n.endswith(".png") for n in z.namelist()),222)

    def test_source_digest_guard(self):
        with TemporaryDirectory() as d:
            p=Path(d)
            name=next(iter(EXTERNAL_GEO))
            (p/name).write_bytes(b"invalid")
            with self.assertRaises(ValueError): download_locked(name,p,sources=EXTERNAL_GEO)


if __name__ == "__main__":
    unittest.main()
