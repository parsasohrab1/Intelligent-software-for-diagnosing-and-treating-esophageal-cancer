"""Network-free unit and real-data replay tests. Large data reside in ignored cache."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.endpoints import real_data
from app.services.real_data import molecular as mol
from scripts.train_molecular_research import DOCS, metrics

@pytest.fixture(scope="module")
def evidence():
    return json.loads((DOCS/"molecular_validation_results.json").read_text())

@pytest.fixture(scope="module")
def confirmation():
    return json.loads((DOCS/"molecular_forest_confirmation.json").read_text())

@pytest.fixture(scope="module")
def client():
    app = FastAPI()
    app.include_router(real_data.router, prefix="/api/v1/real-data")
    return TestClient(app)

def test_source_allowlist():
    assert mol.source_url("GSE161533").endswith("GSE161533_series_matrix.txt.gz")
    with pytest.raises(ValueError):
        mol.source_url("../unknown")

def test_ranks_are_sample_local_and_invariant_to_monotone_scale():
    a = pd.DataFrame([[2,3,1],[9,9,0]], columns=["a","b","c"])
    assert np.allclose(mol.ranks(a, list(a.columns)), mol.ranks(a*5+10, list(a.columns)))
    assert np.allclose(mol.ranks(a.iloc[:1], list(a.columns)), mol.ranks(a,list(a.columns))[:1])

@pytest.mark.parametrize("bad", [
    pd.DataFrame([[1, 2]], columns=["a","c"]),
    pd.DataFrame([[1, 1]], columns=["a","b"]),
    pd.DataFrame([[np.nan, 2]], columns=["a","b"]),
])
def test_bad_probes_fail_closed(bad):
    with pytest.raises(ValueError):
        mol.ranks(bad, ["a", "b"])

def test_primary_failure_kept_and_release_blocked(evidence, confirmation):
    assert evidence["diagnosis"]["all_checks_passed"] is False
    assert evidence["diagnosis"]["models"]["logistic"]["sensitivity"] < .8
    assert evidence["clinical_release"] is False
    assert evidence["crt_response"]["external_validation"] is False
    assert confirmation["clinical_release"] is False
    assert evidence["whole_product_trl"] == 4

def test_model_and_protocol_hashes(evidence, confirmation):
    for record in [*evidence["models"].values(), confirmation["model"]]:
        path = DOCS/record["file"]
        assert mol.sha256_file(path) == record["sha256"]
        assert json.loads(path.read_text())["clinical_release"] is False
    assert mol.sha256_file(DOCS/evidence["protocol"]) == evidence["protocol_sha256"]
    assert mol.sha256_file(DOCS/confirmation["amendment"]) == confirmation["amendment_sha256"]

def test_no_sample_overlap_and_response_folds(evidence):
    path = DOCS/"molecular_split_manifest.json"
    assert mol.sha256_file(path) == evidence["split_manifest_sha256"]
    manifest = json.loads(path.read_text())
    assert len(manifest["diagnosis_train"]) == 72
    assert len(manifest["diagnosis_external"]) == 28
    assert not set(manifest["diagnosis_train"]) & set(manifest["diagnosis_external"])
    held = []
    for fold in manifest["response_folds"]:
        assert not set(fold["train"]) & set(fold["test"])
        held.extend(fold["test"])
    assert len(held) == len(set(held)) == 28

def test_read_only_api(client):
    res = client.get("/api/v1/real-data/molecular-validation")
    assert res.status_code == 200
    output = res.json()
    assert output["clinical_release"] is False and output["whole_product_trl"] == 4
    assert len(output["data"]) == 4
    assert output["independent_confirmation"]["all_checks_passed"] is True
    assert output["imaging_smoke_test"]["images_decoded"] == 21
    assert client.post("/api/v1/real-data/molecular-validation", json={}).status_code == 405

def test_missing_api_evidence(client, monkeypatch, tmp_path):
    monkeypatch.setattr(real_data,"VALIDATION_DIR",tmp_path)
    assert client.get("/api/v1/real-data/molecular-validation").status_code == 404

def test_corrupt_evidence_fails_closed(client, monkeypatch, tmp_path):
    monkeypatch.setattr(real_data,"VALIDATION_DIR",tmp_path)
    (tmp_path/"molecular_validation_results.json").write_text('{"clinical_release":true}')
    assert client.get("/api/v1/real-data/molecular-validation").status_code == 503

def test_new_catalog_status_preserves_prognostic_filter(client):
    items = client.get("/api/v1/real-data/catalog?integration=research_evaluated").json()["datasets"]
    assert {"gse20347","gse45670","gse26886","gse161533"}.issubset({d["id"] for d in items})
    validated = client.get("/api/v1/real-data/catalog?integration=validated").json()["datasets"]
    assert len(validated) == 3

@pytest.mark.parametrize("accession,npos,nneg", [
    ("GSE20347",17,17), ("GSE45670",28,10), ("GSE26886",9,19), ("GSE161533",28,28)])
def test_real_source_counts_and_digest(accession,npos,nneg,evidence,confirmation):
    path = mol.CACHE / f"{accession}_series_matrix.txt.gz"
    if not path.exists():
        pytest.skip("run acquisition to replay real files")
    c = mol.parse_matrix(accession,path)
    y = mol.diagnosis_labels(c)
    assert (int(y.sum()),int((1-y).sum())) == (npos,nneg)
    provenance = {d["accession"]: d for d in evidence["data"]+confirmation["data"]}
    assert c.provenance["sha256"] == provenance[accession]["sha256"]
    if accession == "GSE45670":
        response=mol.response_labels(c)
        assert len(response)==28 and response.sum()==11

def test_real_forest_artifact_replays_confirmation(confirmation):
    path=mol.CACHE/"GSE161533_series_matrix.txt.gz"
    if not path.exists():
        pytest.skip("run acquisition to replay real files")
    c=mol.parse_matrix("GSE161533",path)
    labels=mol.diagnosis_labels(c)
    artifact=json.loads((DOCS/confirmation["model"]["file"]).read_text())
    scores=mol.replay_forest(artifact,c.x.loc[labels.index])
    result=metrics(labels,scores)
    assert result["confusion"] == confirmation["metrics"]["confusion"]
    assert result["roc_auc"] == pytest.approx(confirmation["metrics"]["roc_auc"])

def test_real_logistic_artifact_replays_external(evidence):
    path=mol.CACHE/"GSE26886_series_matrix.txt.gz"
    if not path.exists():
        pytest.skip("run acquisition to replay real files")
    c=mol.parse_matrix("GSE26886",path)
    labels=mol.diagnosis_labels(c)
    artifact=json.loads((DOCS/evidence["models"]["tissue"]["file"]).read_text())
    scores=mol.replay_logistic(artifact,c.x.loc[labels.index])
    assert metrics(labels,scores)["confusion"] == evidence["diagnosis"]["models"]["logistic"]["confusion"]
