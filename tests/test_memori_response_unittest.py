"""MEMORI aggregate API guards and optional pinned real-data replay."""
import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.endpoints import real_data
from app.services.real_data.additional_sources import digest, download_locked
from app.services.real_data.external_sources import MEMORI, MEMORI_CACHE, MEMORI_COMMIT
from scripts.train_memori_response import load_cohort, PROTOCOL
from scripts.train_molecular_research import DOCS

NAME = "memori_response_validation_2026-12-31.json"
URL = "/memori-response-validation"


class MemoriTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(real_data.router)
        self.client = TestClient(app)

    def test_aggregate_contract(self):
        response = self.client.get(URL)
        self.assertEqual(response.status_code, 200, response.text)
        report = response.json()
        self.assertIs(report["clinical_release"], False)
        self.assertIs(report["external_model_validation"], False)
        self.assertIs(report["surgical_pcr"], False)
        self.assertEqual(report["participant_flow"]["eligible_patients"], 24)
        self.assertNotIn("artifacts", report)
        self.assertNotIn("sources", report)
        self.assertEqual(self.client.post(URL).status_code, 405)
        source = json.loads((DOCS / NAME).read_text())
        self.assertEqual(source["protocol_sha256"], digest(PROTOCOL))
        self.assertEqual(source["source_commit"], MEMORI_COMMIT)

    def test_fail_closed(self):
        report = json.loads((DOCS / NAME).read_text())
        with TemporaryDirectory() as tmp, patch.object(real_data, "VALIDATION_DIR", Path(tmp)):
            self.assertEqual(self.client.get(URL).status_code, 404)
            p = Path(tmp) / NAME
            for key, val in (
                ("clinical_release", True),
                ("surgical_pcr", True),
                ("external_model_validation", True),
                ("whole_product_trl", 5),
                ("patient_level_internal_cv", False),
            ):
                p.write_text(json.dumps({**report, key: val}))
                self.assertEqual(self.client.get(URL).status_code, 503, key)
            for action in ("count", "gate", "artifact", "nan"):
                r = copy.deepcopy(report)
                e = r["results"]["pet_metabolic_response"]
                if action == "count":
                    e["metrics"]["lr"]["confusion"]["tn"] += 1
                elif action == "gate":
                    e["all_gates_passed"] = not e["all_gates_passed"]
                elif action == "artifact":
                    r["artifacts"]["pet_metabolic_response"]["replay_verified"] = False
                else:
                    e["metrics"]["lr"]["roc_auc"] = float("nan")
                p.write_text(json.dumps(r))
                self.assertEqual(self.client.get(URL).status_code, 503, action)

    @unittest.skipUnless(
        all((MEMORI_CACHE / n).is_file() for n in MEMORI), "Authorized local data cache not present"
    )
    def test_real_patient_cohort(self):
        paths = {
            n: download_locked(n, MEMORI_CACHE, sources=MEMORI, download=False) for n in MEMORI
        }
        x, y, batches, flow = load_cohort(paths)
        self.assertEqual(x.shape, (24, 19818))
        self.assertTrue(x.index.is_unique)
        self.assertTrue(x.index.equals(batches.index))
        self.assertEqual(flow["replicate_samples_aggregated"], 3)
        self.assertEqual(int(y["pet_metabolic_response"].sum()), 16)
        self.assertEqual(int(y["becker_major_regression"].sum()), 13)
