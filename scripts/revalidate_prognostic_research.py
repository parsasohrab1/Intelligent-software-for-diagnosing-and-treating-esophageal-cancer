"""Re-run existing locked Cox validation separately from deployed evidence."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from app.services.real_data.sources import load_all_cohorts
from app.services.validation.loco_validator import run_loco_validation

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs" / "validation"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--output-dir", type=Path, default=DOCS)
    args = parser.parse_args()
    cohort, provenance = load_all_cohorts(cache_dir=ROOT/"data"/"real_world"/"cache", refresh=args.refresh)
    prior = json.loads((DOCS/"real_data_validation_results_v2.json").read_text())
    results, model = run_loco_validation(cohort, provenance, protocol_commit=prior.get("protocol_commit","upstream"))
    date = datetime.now(timezone.utc).date().isoformat()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir/f"prognostic_revalidation_{date}.json").write_text(json.dumps(results,indent=2, default=str)+"\n")
    model.save(args.output_dir/f"prognostic_revalidation_candidate_{date}.json")
    print(json.dumps(results["verdict"],indent=2))
    return 0 if results["verdict"]["all_passed"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
