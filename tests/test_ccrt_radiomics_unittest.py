"""Research-only CCRT radiomics evidence and guarded source loading."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.endpoints import real_data
from app.services.real_data.additional_sources import digest, download_locked
from app.services.real_data.external_sources import CCRT_RADIOMICS, CCRT_RADIOMICS_CACHE
from scripts.train_ccrt_radiomics_response import load_cohort, SPLITS
from scripts.train_molecular_research import DOCS
from scripts.tune_ccrt_radiomics_response_threshold import choose_threshold


class CcrtRadiomicsTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(real_data.router)
        self.client = TestClient(app)

    def test_api_aggregate_only(self):
        response = self.client.get("/ccrt-radiomics-validation")
        self.assertEqual(response.status_code, 200)
        d = response.json()
        self.assertEqual((d["patients"], d["responders"]), (105, 67))
        self.assertIs(d["clinical_release"], False)
        self.assertIs(d["site_independent_validation"], False)
        self.assertIs(d["surgical_pcr"], False)
        self.assertIs(d["raw_ct_available"], False)
        self.assertEqual(d["whole_product_trl"], 4)
        self.assertTrue(d["artifact"]["replay_verified"])
        self.assertEqual(digest(DOCS / d["protocol"]), d["protocol_sha256"])
        self.assertEqual(self.client.post("/ccrt-radiomics-validation").status_code, 405)
        self.assertIs(d["exploratory_threshold"]["holdouts_reused"], True)
        self.assertIs(d["exploratory_threshold"]["target_used_to_select_threshold"], False)
        self.assertEqual(digest(DOCS / d["exploratory_threshold"]["protocol"]), d["exploratory_threshold"]["protocol_sha256"])
        self.assertEqual(d["primary"], max(d["training"], key=lambda k: d["training"][k]["train_cv_auc"]))

    def test_report_metrics(self):
        d = self.client.get("/ccrt-radiomics-validation").json()
        for split, models in d["holdouts"].items():
            n, pos = SPLITS[split]
            for m in models.values():
                c = m["confusion"]
                self.assertEqual(sum(c.values()), n)
                self.assertEqual(c["tp"]+c["fn"], pos)
                self.assertAlmostEqual(m["sensitivity"], c["tp"]/pos)
                self.assertAlmostEqual(m["specificity"], c["tn"]/(n-pos))
                self.assertAlmostEqual(m["accuracy"], (c["tp"]+c["tn"])/n)
                self.assertTrue(0 <= m["auc_ci95"][0] <= m["auc_ci95"][1] <= 1)

    def test_fail_closed(self):
        original = json.loads((DOCS / "ccrt_radiomics_validation_2026-12-31.json").read_text())
        with TemporaryDirectory() as d, patch.object(real_data, "VALIDATION_DIR", Path(d)):
            self.assertEqual(self.client.get("/ccrt-radiomics-validation").status_code, 404)
            path = Path(d) / "ccrt_radiomics_validation_2026-12-31.json"
            for key, value in (("clinical_release", True), ("site_independent_validation", True),
                               ("surgical_pcr", True), ("patients", 106)):
                path.write_text(json.dumps({**original, key: value}))
                self.assertEqual(self.client.get("/ccrt-radiomics-validation").status_code, 503)

    def test_threshold_uses_only_train_predictions(self):
        self.assertAlmostEqual(choose_threshold([0, 0, 1, 1], [.1, .2, .8, .9]), .8)
        with self.assertRaises(ValueError):
            choose_threshold([1, 1], [.3, .8])

    def test_locked_cache_if_available(self):
        if not all((CCRT_RADIOMICS_CACHE / name).is_file() for name in CCRT_RADIOMICS):
            self.skipTest("Private raw research data not present")
        paths = {name: download_locked(name, CCRT_RADIOMICS_CACHE, sources=CCRT_RADIOMICS) for name in CCRT_RADIOMICS}
        x,y,g = load_cohort(paths)
        self.assertEqual(x["gtv"].shape, (105, 1762))
        self.assertEqual(x["gtv_clinical"].shape, (105, 1778))
        self.assertEqual(y.sum(), 67)
        for name,(n,pos) in SPLITS.items():
            self.assertEqual((int(g.eq(name).sum()), int(y[g.eq(name)].sum())), (n,pos))
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as d:
            p = Path(d) / "clinical.csv"
            p.write_bytes(b"corrupt")
            with self.assertRaises(ValueError):
                download_locked("clinical.csv", Path(d), sources=CCRT_RADIOMICS)


if __name__ == "__main__":
    unittest.main()
