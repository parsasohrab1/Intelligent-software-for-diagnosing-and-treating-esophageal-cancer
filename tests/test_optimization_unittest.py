"""Network-free optimization evidence contracts and source-only selection."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
import numpy as np

from app.api.v1.endpoints import real_data
from app.services.real_data.additional_sources import digest
from scripts.endoscopy_optimization_utils import weights, choose_operation
from scripts.optimize_ccrt_response import select_threshold, evaluate
from scripts.train_molecular_research import DOCS


class OptimizationTests(unittest.TestCase):
    def setUp(self):
        a = FastAPI()
        a.include_router(real_data.router)
        self.client = TestClient(a)

    def test_source_threshold(self):
        self.assertEqual(select_threshold([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]), 0.5)
        with self.assertRaises(ValueError):
            select_threshold([1, 1], [0.1, 0.2])
        with self.assertRaises(ValueError):
            select_threshold([0, 1], [0.1, np.nan])

    def test_group_weights(self):
        g = np.array(["large"] * 20 + ["small"] * 2)
        w = weights(g)
        self.assertAlmostEqual(w[g == "large"].sum(), w[g == "small"].sum())

    def test_choose_operation(self):
        groups = ["eec_positive", "gastro_normal", "ugiad_positive", "ugiad_normal"]
        t, r = choose_operation(np.array([1, 0, 1, 0]), np.array([0.8, 0.2, 0.9, 0.1]), groups)
        self.assertEqual(t, 0.5)
        self.assertEqual(set(r.values()), {1.0})
        with self.assertRaises(ValueError):
            choose_operation(np.array([0, 0, 1, 0]), np.array([0.8, 0.2, 0.9, 0.1]), groups)

    def test_threshold_metrics(self):
        d = evaluate(np.array([0, 0, 1, 1]), np.array([0.2, 0.6, 0.7, 0.9]), 0.65)
        self.assertEqual(d["confusion"], {"tp": 2, "tn": 2, "fp": 0, "fn": 0})
        self.assertEqual(d["balanced_accuracy"], 1.0)

    def test_api(self):
        r = self.client.get("/optimization-validation")
        self.assertEqual(r.status_code, 200, r.text)
        d = r.json()
        self.assertIs(d["clinical_release"], False)
        self.assertEqual(d["whole_product_trl"], 4)
        self.assertFalse(d["response"]["all_gates_passed"])
        self.assertIs(d["image"]["patient_level_validation"], False)
        for key in ("response", "image"):
            self.assertIs(d[key]["holdouts_reused"], True)
            self.assertEqual(digest(DOCS / d[key]["protocol"]), d[key]["protocol_sha256"])
        self.assertEqual(d["image"]["results"]["optimized"]["ugiad_author_test"]["n"], 65)
        self.assertEqual(self.client.post("/optimization-validation").status_code, 405)

    def test_api_fail_closed(self):
        names = ("ccrt_optimization_2026-12-31.json", "endoscopy_optimization_2026-12-31.json")
        with TemporaryDirectory() as tmp, patch.object(real_data, "VALIDATION_DIR", Path(tmp)):
            self.assertEqual(self.client.get("/optimization-validation").status_code, 404)
            for name in names:
                (Path(tmp) / name).write_bytes((DOCS / name).read_bytes())
            path = Path(tmp) / names[1]
            data = json.loads(path.read_text())
            for key, value in (
                ("clinical_release", True),
                ("patient_level_validation", True),
                ("holdouts_reused", False),
                ("site_independent_validation", True),
            ):
                path.write_text(json.dumps({**data, key: value}))
                self.assertEqual(self.client.get("/optimization-validation").status_code, 503)
            data["results"]["optimized"]["gastrovision_normal"]["correct"] = 22
            path.write_text(json.dumps(data))
            self.assertEqual(self.client.get("/optimization-validation").status_code, 503)
