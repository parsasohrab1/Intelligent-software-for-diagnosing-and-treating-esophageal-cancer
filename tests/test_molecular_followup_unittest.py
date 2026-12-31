import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.endpoints import real_data
from app.services.real_data.molecular import CACHE, acquire, parse_matrix, sha256_file
from scripts.evaluate_molecular_followup import paired_bootstrap, PROTOCOL

class FollowupTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(real_data.router, prefix="/api/v1/real-data")
        self.client = TestClient(app)

    def test_pair_resampling_is_deterministic(self):
        args = ([0, 1, 0, 1], [.1, .9, .2, .8], ["a", "a", "b", "b"])
        r = paired_bootstrap(*args, n_boot=10)
        self.assertEqual(r, paired_bootstrap(*args, n_boot=10))
        self.assertEqual(r["both_specimens_correct"], 2)
        self.assertEqual(r["ci95"]["roc_auc"], [1.0, 1.0])

    def test_incomplete_pair_rejected(self):
        with self.assertRaises(ValueError):
            paired_bootstrap([0, 1], [.1, .8], ["a", "b"], n_boot=10)

    def test_followup_route_research_guard_and_metrics(self):
        response = self.client.get("/api/v1/real-data/molecular-followup")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertFalse(data["clinical_release"])
        self.assertEqual(data["whole_product_trl"], 4)
        self.assertFalse(data["response_nested_cv"]["external_validation"])
        self.assertEqual(data["response_nested_cv"]["metrics"]["n"], 28)
        self.assertEqual(data["tissue_paired_uncertainty"]["n_patient_pairs"], 28)
        self.assertEqual(data["protocol_sha256"], sha256_file(PROTOCOL))
        self.assertEqual(self.client.post("/api/v1/real-data/molecular-followup").status_code, 405)

    def test_missing_and_tampered_evidence(self):
        with TemporaryDirectory() as d, patch.object(real_data, "VALIDATION_DIR", Path(d)):
            url = "/api/v1/real-data/molecular-followup"
            self.assertEqual(self.client.get(url).status_code, 404)
            (Path(d) / "molecular_followup_2026-12-31.json").write_text('{"clinical_release":true}')
            self.assertEqual(self.client.get(url).status_code, 503)

    def test_new_cohort_status_matches_real_research(self):
        rows = self.client.get("/api/v1/real-data/catalog").json()["datasets"]
        selected = {r["id"]:r for r in rows}
        for key in ("gse199630", "gse43519", "gse165252", "eec2022-yoho"):
            self.assertEqual(selected[key]["integration"], "research_evaluated")
        self.assertEqual(selected["gse207526"]["integration"], "verified_only")
        self.assertIn("No response training", selected["gse207526"]["notes"])

    def test_prior_evidence_endpoint(self):
        d = self.client.get("/api/v1/real-data/molecular-validation").json()
        self.assertFalse(d["clinical_release"])
        self.assertTrue(d["independent_confirmation"]["all_checks_passed"])
        self.assertFalse(d["diagnosis"]["all_checks_passed"])

    def test_source_cache_when_present(self):
        for accession in ("GSE45670", "GSE161533"):
            path = CACHE / f"{accession}_series_matrix.txt.gz"
            if not path.exists():
                self.skipTest("Research data cache not supplied")
            with self.subTest(accession=accession):
                c = parse_matrix(accession, acquire(accession, CACHE))
                self.assertEqual(c.provenance["sha256"], sha256_file(path))

if __name__ == "__main__":
    unittest.main()
