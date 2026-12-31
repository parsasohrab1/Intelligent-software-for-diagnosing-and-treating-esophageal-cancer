"""
Real-world data resources and validation evidence endpoints (read-only).
"""
import json
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException, Query

from app.services.real_data.catalog import CATALOG, catalog_summary

router = APIRouter()

VALIDATION_DIR = Path(__file__).resolve().parents[4] / "docs" / "validation"
RESULT_FILES = {
    "v1": "real_data_validation_results.json",
    "v2": "real_data_validation_results_v2.json",
}


@router.get("/catalog")
async def get_dataset_catalog(
    integration: Optional[str] = Query(
        None, description="validated | verified_only | not_integrated | research_evaluated"
    ),
    verification: Optional[str] = Query(None, description="live | literature"),
) -> Dict[str, Any]:
    """Real public datasets relevant to esophageal cancer, with what was and wasn't verified."""
    items = [
        e
        for e in CATALOG
        if (integration is None or e["integration"] == integration)
        and (verification is None or e["verification"] == verification)
    ]
    return {"summary": catalog_summary(), "datasets": items}


@router.get("/validation")
async def get_validation_evidence(
    version: str = Query("v2", description="v1 = rule-based scorer, v2 = Cox model")
) -> Dict[str, Any]:
    """Headline results of the pre-registered real-data validation (full report in docs/validation/)."""
    if version not in RESULT_FILES:
        raise HTTPException(status_code=400, detail="version must be 'v1' or 'v2'")
    path = VALIDATION_DIR / RESULT_FILES[version]
    if not path.exists():
        raise HTTPException(
            status_code=404,
            detail="Validation results not found; run scripts/run_real_data_validation*.py",
        )
    r = json.loads(path.read_text(encoding="utf-8"))
    pooled = r["pooled_stratified"]
    return {
        "version": version,
        "model": r["model"],
        "protocol": r["protocol"],
        "generated_at": r["generated_at"],
        "all_criteria_passed": r["verdict"]["all_passed"],
        "criteria": {
            k: {"description": c["desc"], "passed": c["pass"]}
            for k, c in r["verdict"]["checks"].items()
        },
        "pooled_c_index": pooled["model"]["c_index"],
        "pooled_c_index_ci95": [pooled["model"]["ci95"]["lower"], pooled["model"]["ci95"]["upper"]],
        "baselines_c_index": {
            "ajcc_stage_only": pooled["baseline_stage_only"]["c_index"],
            "age_only": pooled["baseline_age_only"]["c_index"],
        },
        "per_cohort_c_index": {k: v["model"]["c_index"] for k, v in r["per_cohort"].items()},
        "participant_flow": r["participant_flow"],
        "data_provenance": {
            k: {
                "source": v["source"],
                "release": v.get("data_release"),
                "raw_sha256": v["raw_sha256"],
            }
            for k, v in r["provenance"].items()
        },
        "report": f"docs/validation/REAL_DATA_VALIDATION_REPORT{'_v2' if version == 'v2' else ''}.md",
    }


@router.get("/molecular-validation")
async def get_molecular_validation_evidence() -> Dict[str, Any]:
    """Read-only aggregate evidence; never a patient-specific clinical prediction."""

    def read_report(filename: str) -> Dict[str, Any]:
        path = VALIDATION_DIR / filename
        if not path.is_file():
            raise HTTPException(
                status_code=404, detail=f"Research evidence unavailable: {filename}"
            )
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
            if report.get("clinical_release") is not False:
                raise ValueError("Missing research-only release guard")
            return report
        except (ValueError, OSError):
            raise HTTPException(status_code=503, detail="Invalid research evidence")

    initial = read_report("molecular_validation_results.json")
    confirmation = read_report("molecular_forest_confirmation.json")
    imaging = read_report("tcia_ct_smoke_qc_2026-12-30.json")
    return {
        "clinical_release": False,
        "whole_product_trl": 4,
        "scope": "Retrospective molecular tissue research, not a screening or treatment tool",
        "data": list({d["accession"]: d for d in initial["data"] + confirmation["data"]}.values()),
        "diagnosis": initial["diagnosis"],
        "crt_response": initial["crt_response"],
        "independent_confirmation": confirmation,
        "imaging_smoke_test": imaging,
        "limitations": initial["limitations"],
    }


@router.get("/molecular-followup")
async def get_molecular_followup() -> Dict[str, Any]:
    """Aggregate exploratory study only; never serves patient scores."""
    path = VALIDATION_DIR / "molecular_followup_2026-12-31.json"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Follow-up evidence unavailable")
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        if (
            report.get("clinical_release") is not False
            or report.get("whole_product_trl") != 4
            or report["response_nested_cv"]["external_validation"] is not False
        ):
            raise ValueError("Invalid research guard")
        return report
    except (OSError, ValueError, KeyError, TypeError):
        raise HTTPException(status_code=503, detail="Invalid follow-up evidence")


@router.get("/additional-validation")
async def get_additional_validation() -> Dict[str, Any]:
    """Aggregate results only, with explicit separate endpoints and no clinical release."""
    names = {
        "response": "additional_response_validation_2026-12-31.json",
        "transport": "response_transport_2026-12-31.json",
        "perfect": "perfect_response_validation_2026-12-31.json",
        "imaging": "eec_lesion_validation_2026-12-31.json",
        "imaging_cnn": "eec_cnn_validation_2026-12-31.json",
    }
    result = {}
    for key, filename in names.items():
        path = VALIDATION_DIR / filename
        if not path.is_file():
            raise HTTPException(status_code=404, detail=f"Research evidence unavailable: {key}")
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
            if report.get("clinical_release") is not False or report.get("whole_product_trl") != 4:
                raise ValueError("Invalid clinical release guard")
            result[key] = report
        except (OSError, ValueError, TypeError, AttributeError):
            raise HTTPException(status_code=503, detail=f"Invalid research evidence: {key}")
    try:
        if any(
            v is not False
            for v in (
                result["transport"]["independent_pcr_validation"],
                result["response"]["ccrt_rnaseq"]["external_validation"],
                result["response"]["blood_precrt"]["external_validation"],
                result["perfect"]["external_validation"],
            )
        ):
            raise ValueError("Unvalidated scope")
    except (ValueError, KeyError, TypeError):
        raise HTTPException(status_code=503, detail="Invalid response validation scope")
    return {
        "clinical_release": False,
        "whole_product_trl": 4,
        "scope": "Separate retrospective research studies; no diagnostic or treatment recommendations",
        **result,
    }


@router.get("/external-validation")
async def get_external_validation() -> Dict[str, Any]:
    """Research-only external cohort evidence; no patient prediction or clinical release."""
    names = {
        "response": "external_response_validation_2026-12-31.json",
        "response_threshold": "external_response_threshold_followup.json",
        "endoscopy": "external_endoscopy_validation_2026-12-31.json",
        "ugiad_classifier": "ugiad_classifier_validation_2026-12-31.json",
        "ugiad_transfer": "ugiad_classifier_transfer_2026-12-31.json",
    }
    results: Dict[str, Any] = {}
    for key, name in names.items():
        path = VALIDATION_DIR / name
        if not path.is_file():
            raise HTTPException(status_code=404, detail=f"Evidence unavailable: {key}")
        try:
            report = json.loads(path.read_text(encoding="utf-8"))
            if report["clinical_release"] is not False or report["whole_product_trl"] != 4:
                raise ValueError("Invalid clinical release guard")
            results[key] = report
        except (OSError, ValueError, TypeError, KeyError):
            raise HTTPException(status_code=503, detail=f"Invalid external evidence: {key}")
    try:
        response = results["response"]
        threshold = results["response_threshold"]
        imaging = results["endoscopy"]
        classifier = results["ugiad_classifier"]
        transfer = results["ugiad_transfer"]
        if (
            response["independent_cohort"] is not True
            or response["matched_regimen"] is not False
            or response["dcf_internal_cv"]["external_validation"] is not False
            or threshold["exploratory_reuse"] is not True
            or threshold["target_used_to_select_threshold"] is not False
            or imaging["independent_image_cohort"] is not True
            or imaging["patient_level_validation"] is not False
            or imaging["malignancy_histology_confirmed"] is not False
            or classifier["independent_validation"] is not False
            or classifier["patient_level_validation"] is not False
            or transfer["independent_patient_validation"] is not False
            or transfer["pooled_metrics"] is not False
        ):
            raise ValueError("Evidence scope inconsistent")
        for group in ("esophagus", "squamocolumnar_junction"):
            for model in ("baseline", "fine_tuned"):
                score = imaging["external"][group][model]
                if score["n"] != score["positive"] + score["negative"]:
                    raise ValueError("Image denominators inconsistent")
                if any(not 0 <= score[k] <= 1 for k in ("roc_auc", "sensitivity", "specificity")):
                    raise ValueError("Invalid image metrics")
    except (KeyError, ValueError, TypeError):
        raise HTTPException(status_code=503, detail="Invalid external validation scope")
    return {
        "clinical_release": False,
        "whole_product_trl": 4,
        "scope": "Independent image labels and cross-regimen pCR research, not clinical diagnosis or treatment.",
        **results,
    }


@router.get("/ccrt-radiomics-validation")
async def get_ccrt_radiomics_validation() -> Dict[str, Any]:
    """Aggregate RECIST research evidence only; not pCR or a clinical prediction."""
    path = VALIDATION_DIR / "ccrt_radiomics_validation_2026-12-31.json"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="CCRT radiomics evidence unavailable")
    try:
        report = json.loads(path.read_text(encoding="utf-8"))
        if (
            report["clinical_release"] is not False
            or report["whole_product_trl"] != 4
            or report["site_independent_validation"] is not False
            or report["surgical_pcr"] is not False
            or report["raw_ct_available"] is not False
        ):
            raise ValueError("Invalid clinical scope")
        expected = {"train": (70, 47), "test": (24, 16), "validation": (11, 4)}
        if report["patients"] != 105 or report["responders"] != 67:
            raise ValueError("Invalid cohort counts")
        if report["primary"] not in report["training"] or report["threshold"] != 0.5:
            raise ValueError("Invalid model selection or threshold")
        for split, (n, pos) in expected.items():
            if report["splits"][split] != {"n": n, "positive": pos, "negative": n - pos}:
                raise ValueError("Invalid split counts")
            if split != "train":
                scores = report["holdouts"][split]
                if set(scores) != set(report["training"]) | {"prevalence"}:
                    raise ValueError("Missing holdout result")
                for score in scores.values():
                    if (score["n"], score["positive"], score["negative"]) != (n, pos, n - pos):
                        raise ValueError("Invalid holdout counts")
                    confusion = score["confusion"]
                    if (
                        confusion["tp"] + confusion["fn"] != pos
                        or confusion["tn"] + confusion["fp"] != n - pos
                    ):
                        raise ValueError("Invalid confusion totals")
                    for key in ("roc_auc", "accuracy", "sensitivity", "specificity", "brier"):
                        if not 0 <= score[key] <= 1:
                            raise ValueError("Invalid score")
        followup_path = VALIDATION_DIR / "ccrt_radiomics_threshold_followup_2026-12-31.json"
        if not followup_path.is_file():
            raise HTTPException(
                status_code=404, detail="CCRT exploratory threshold evidence unavailable"
            )
        followup = json.loads(followup_path.read_text(encoding="utf-8"))
        if (
            followup["clinical_release"] is not False
            or followup["whole_product_trl"] != 4
            or followup["holdouts_reused"] is not True
            or followup["target_used_to_select_threshold"] is not False
            or followup["site_independent_validation"] is not False
            or followup["surgical_pcr"] is not False
            or followup["primary"] != report["primary"]
            or not 0 <= followup["threshold"] <= 1
        ):
            raise ValueError("Invalid exploratory threshold scope")
        for split in ("test", "validation"):
            score = followup["holdouts"][split]
            if (
                score["n"] != expected[split][0]
                or score["roc_auc"] != report["holdouts"][split][report["primary"]]["roc_auc"]
            ):
                raise ValueError("Inconsistent fixed-model follow-up")
        return {**report, "exploratory_threshold": followup}
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        raise HTTPException(status_code=503, detail="Invalid CCRT radiomics research evidence")


@router.get("/optimization-validation")
async def get_optimization_validation() -> Dict[str, Any]:
    """Guarded aggregate, exploratory optimization evidence; no patient predictions."""
    files = {
        "response": "ccrt_optimization_2026-12-31.json",
        "image": "endoscopy_optimization_2026-12-31.json",
    }
    reports: Dict[str, Any] = {}
    for key, filename in files.items():
        path = VALIDATION_DIR / filename
        if not path.is_file():
            raise HTTPException(status_code=404, detail=f"Optimization evidence unavailable: {key}")
        try:
            r = json.loads(path.read_text(encoding="utf-8"))
            if (
                r["clinical_release"] is not False
                or r["whole_product_trl"] != 4
                or r["site_independent_validation"] is not False
                or r["holdouts_reused"] is not True
                or r["target_used_for_selection"] is not False
                or not 0 <= r["threshold"] <= 1
                or r["artifact"]["private_local_only"] is not True
                or r["artifact"]["replay_verified"] is not True
            ):
                raise ValueError("Invalid optimization scope")
            reports[key] = r
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            raise HTTPException(status_code=503, detail=f"Invalid optimization evidence: {key}")

    def check_score(m, n, pos):
        c = m["confusion"]
        if (
            (m["n"], m["positive"], m["negative"]) != (n, pos, n - pos)
            or set(c) != {"tp", "tn", "fp", "fn"}
            or any(type(v) is not int or v < 0 for v in c.values())
            or c["tp"] + c["fn"] != pos
            or c["tn"] + c["fp"] != n - pos
            or any(
                not 0 <= m[k] <= 1
                for k in ("roc_auc", "accuracy", "sensitivity", "specificity", "brier")
            )
            or abs(m["accuracy"] - (c["tp"] + c["tn"]) / n) > 1e-9
            or abs(m["sensitivity"] - c["tp"] / pos) > 1e-9
            or abs(m["specificity"] - c["tn"] / (n - pos)) > 1e-9
        ):
            raise ValueError("Inconsistent metrics")

    try:
        response, image = reports["response"], reports["image"]
        if (
            response["surgical_pcr"] is not False
            or response["training_patients"] != 70
            or response["training_responders"] != 47
            or response["primary"]
            != max(response["oof_candidate_auc"], key=response["oof_candidate_auc"].get)
            or image["patient_level_validation"] is not False
            or image["pooled_metrics"] is not False
        ):
            raise ValueError("Invalid research scope")
        for s, n, p in (("test", 24, 16), ("validation", 11, 4)):
            score = response["holdouts"][s]
            check_score(score, n, p)
            expected = {
                k: score[k] >= lim
                for k, lim in (("roc_auc", 0.75), ("sensitivity", 0.70), ("specificity", 0.70))
            }
            if response["gates"][s] != expected:
                raise ValueError("Invalid response gates")
        if response["all_gates_passed"] != all(all(g.values()) for g in response["gates"].values()):
            raise ValueError("Inconsistent response verdict")
        for result in image["results"].values():
            check_score(result["ugiad_author_test"], 65, 45)
            for k, n, lab in (("eec_positive", 138, 1), ("gastrovision_normal", 21, 0)):
                row = result[k]
                if (
                    row["n"] != n
                    or row["reference_label"] != lab
                    or type(row["correct"]) is not int
                    or not 0 <= row["correct"] <= n
                    or abs(row["rate"] - row["correct"] / n) > 1e-9
                ):
                    raise ValueError("Invalid image stratum counts")
        if (
            set(image["results"]) != {"prior", "optimized"}
            or image["selected"] not in image["validation"]
        ):
            raise ValueError("Missing optimization comparison")
    except (ValueError, TypeError, KeyError, AttributeError, ZeroDivisionError):
        raise HTTPException(status_code=503, detail="Invalid optimization metrics")
    return {
        "clinical_release": False,
        "whole_product_trl": 4,
        "scope": "Exploratory reused holdouts; no independent-center/patient clinical validation",
        **reports,
    }


@router.get("/memori-response-validation")
async def get_memori_response_validation() -> Dict[str, Any]:
    """Read-only aggregate research evidence, never a patient prediction."""
    path = VALIDATION_DIR / "memori_response_validation_2026-12-31.json"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="MEMORI evidence unavailable")
    try:
        r = json.loads(path.read_text(encoding="utf-8"))
        if (
            r["clinical_release"] is not False
            or r["whole_product_trl"] != 4
            or r["cohort"] != "MEMORI"
            or r["independent_source_cohort"] is not True
            or r["external_model_validation"] is not False
            or r["site_independent_validation"] is not False
            or r["surgical_pcr"] is not False
            or r["patient_level_internal_cv"] is not True
            or r["participant_flow"]["eligible_patients"] != 24
            or r["participant_flow"]["eligible_samples"] != 27
            or r["protein_coding_genes"] != 19818
        ):
            raise ValueError("Invalid MEMORI research scope")
        endpoints = {"pet_metabolic_response": 16, "becker_major_regression": 13}
        if set(r["results"]) != set(endpoints) or set(r["artifacts"]) != set(endpoints):
            raise ValueError("Unexpected endpoints")
        for name, pos in endpoints.items():
            row = r["results"][name]
            artifact = r["artifacts"][name]
            if (
                row["n"] != 24
                or row["positive"] != pos
                or row["primary"] != "lr"
                or row["threshold"] != 0.5
                or set(row["metrics"]) != {"lr", "rf", "prevalence", "batch_only"}
                or artifact["private_local_only"] is not True
                or artifact["replay_verified"] is not True
            ):
                raise ValueError("Invalid endpoint scope")
            for m in row["metrics"].values():
                c = m["confusion"]
                if (
                    (m["n"], m["positive"], m["negative"]) != (24, pos, 24 - pos)
                    or set(c) != {"tp", "tn", "fp", "fn"}
                    or any(type(v) is not int or v < 0 for v in c.values())
                    or c["tp"] + c["fn"] != pos
                    or c["tn"] + c["fp"] != 24 - pos
                    or any(
                        not 0 <= m[k] <= 1
                        for k in ("roc_auc", "accuracy", "sensitivity", "specificity", "brier")
                    )
                    or abs(m["accuracy"] - (c["tp"] + c["tn"]) / 24) > 1e-9
                    or abs(m["sensitivity"] - c["tp"] / pos) > 1e-9
                    or abs(m["specificity"] - c["tn"] / (24 - pos)) > 1e-9
                    or len(m["auc_ci95"]) != 2
                    or not 0 <= m["auc_ci95"][0] <= m["auc_ci95"][1] <= 1
                ):
                    raise ValueError("Invalid metrics")
            gates = {
                k: row["metrics"]["lr"][k] >= limit
                for k, limit in (("roc_auc", 0.75), ("sensitivity", 0.70), ("specificity", 0.70))
            }
            if row["gates"] != gates or row["all_gates_passed"] is not all(gates.values()):
                raise ValueError("Inconsistent research gate verdict")
        # Explicit aggregate projection: do not expose arbitrary report fields or private artifacts.
        return {
            k: r[k]
            for k in (
                "clinical_release",
                "whole_product_trl",
                "cohort",
                "independent_source_cohort",
                "external_model_validation",
                "site_independent_validation",
                "surgical_pcr",
                "patient_level_internal_cv",
                "participant_flow",
                "results",
                "limitations",
                "publication_doi",
            )
        }
    except (OSError, ValueError, TypeError, KeyError, AttributeError, ZeroDivisionError):
        raise HTTPException(status_code=503, detail="Invalid MEMORI research evidence")
