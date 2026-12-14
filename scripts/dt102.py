"""One CLI for reproducible batch research; run --help from any directory."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dt102.io import read_json, write_json


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare-oscal")
    p.add_argument("--output", type=Path, default=Path("data/knowledge/oscal"))
    p.add_argument("--cache", type=Path)
    p = sub.add_parser("prepare-data")
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--smoke", action="store_true")
    for name in ("train", "calibrate", "evaluate", "run"):
        p = sub.add_parser(name)
        p.add_argument("--input", type=Path, required=True, help="JSON records; prepared.json for train/calibrate")
        p.add_argument("--output", type=Path, required=True)
        if name in ("train", "calibrate", "run"):
            p.add_argument("--config", type=Path, required=True)
        if name == "run":
            p.add_argument("--smoke", action="store_true")
        if name == "evaluate":
            p.add_argument("--model", type=Path, required=True)
    p = sub.add_parser("report")
    p.add_argument("--experiment", type=Path, required=True)
    p = sub.add_parser("prepare-policies", help="Import pinned, real MAPP EN and OPP-115 native annotations")
    p.add_argument("--mapp", type=Path, required=True)
    p.add_argument("--opp", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("run-policies", help="Nested group CV on real native policy labels; no smoke option")
    p.add_argument("--prepared", type=Path, required=True)
    p.add_argument("--config", type=Path, default=Path("configs/policy_experiments.yaml"))
    p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("report-policies", help="Immutable static report of completed real-policy group CV")
    p.add_argument("--experiment", type=Path, required=True)
    p = sub.add_parser("download-policies", help="Download or verify pinned real corpus archives")
    p.add_argument("--output", type=Path, default=Path("data/raw/external/2026-12-14"))
    p = sub.add_parser("policy-eda", help="Real-corpus label distribution, cooccurrence and quality audit")
    p.add_argument("--prepared", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("collect-pia", help="Collect versioned public PIA evidence; no risk labels are generated")
    p.add_argument("--registry", type=Path, default=Path("configs/pia_sources.json"))
    p.add_argument("--raw-output", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("prepare-pia-review", help="Blank worksheets for two independent human reviewers")
    p.add_argument("--collection", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("evaluate-pia-reviews", help="Reject blank/nonindependent review; compute agreement when supplied")
    p.add_argument("--collection", type=Path, required=True)
    p.add_argument("--reviewer-a", type=Path, required=True)
    p.add_argument("--reviewer-b", type=Path, required=True)
    p.add_argument("--review-plan", type=Path)
    p.add_argument("--phase", choices=['all','pilot','main'], default='all')
    p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("build-pia-candidates", help="Source-anchored proposals; never validated risk/control labels")
    p.add_argument("--collection", type=Path, required=True)
    p.add_argument("--proposals", type=Path, default=Path("configs/pia_candidate_proposals.json"))
    p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("audit-policy-followup", help="Audit frozen real-data capacity follow-up; no figures or test tuning")
    p.add_argument("--reference", type=Path, required=True)
    p.add_argument("--followup", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("verify-pia", help="Verify provenance and re-extract original public snapshots")
    p.add_argument("--collection", type=Path, required=True)
    p.add_argument("--raw-directory", type=Path, required=True)
    p = sub.add_parser("prepare-guided-pia-review", help="Readable blank forms with frozen pilot/main split")
    p.add_argument("--collection", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare-guided-pia-review":
            from dt102.pia_evidence import prepare_guided_pia_review
            result = prepare_guided_pia_review(args.collection,args.output)
        elif args.command == "verify-pia":
            from dt102.pia_evidence import verify_pia_collection
            result = verify_pia_collection(args.collection,args.raw_directory)
        elif args.command == "audit-policy-followup":
            from dt102.policy_followup import audit_policy_followup
            result = audit_policy_followup(args.reference,args.followup,args.output)
        elif args.command == "build-pia-candidates":
            from dt102.pia_evidence import build_pia_candidates
            from dt102.catalog import CATALOG_SHA256
            result = build_pia_candidates(args.collection,args.proposals,Path('data/knowledge/oscal/catalog.json'),CATALOG_SHA256,args.output)
        elif args.command == "collect-pia":
            from dt102.pia_evidence import collect_pia_evidence
            result = collect_pia_evidence(args.registry,args.raw_output,args.output)
            if not result['completed']:
                print(json.dumps(result['failed_sources']),file=sys.stderr)
                return 2
        elif args.command == "prepare-pia-review":
            from dt102.pia_evidence import prepare_pia_review
            result = prepare_pia_review(args.collection,args.output)
        elif args.command == "evaluate-pia-reviews":
            from dt102.pia_evidence import evaluate_pia_reviews
            result = evaluate_pia_reviews(args.collection,args.reviewer_a,args.reviewer_b,args.output,args.review_plan,args.phase)
        elif args.command == "policy-eda":
            from dt102.policy_report import build_policy_eda
            result = build_policy_eda(args.prepared,args.output)
        elif args.command == "download-policies":
            from dt102.policy_data import download_policy_archives
            result = download_policy_archives(args.output)
        elif args.command == "report-policies":
            from dt102.policy_report import build_policy_report
            result = build_policy_report(args.experiment)
        elif args.command == "prepare-policies":
            from dt102.policy_data import prepare_policies
            result = prepare_policies(args.mapp, args.opp, args.output)
        elif args.command == "run-policies":
            import yaml
            from dt102.policy_experiments import run_policy_experiments
            result = run_policy_experiments(args.prepared, yaml.safe_load(args.config.read_text(encoding="utf-8")), args.output)
        elif args.command == "prepare-oscal":
            from dt102.catalog import prepare_oscal, COMMIT
            result = prepare_oscal(COMMIT, args.output, args.cache)
        elif args.command == "prepare-data":
            from dt102.dataset import quality_summary, require_ready, assign_groups, build_splits
            records = read_json(args.input)
            if args.output.exists():
                raise FileExistsError(args.output)
            write_json(args.output / "quality.json", quality_summary(records))
            require_ready(records, smoke=args.smoke)
            grouped = assign_groups(records)
            result = {"records": grouped, "splits": build_splits(grouped, {"seed": 42}), "smoke": args.smoke}
            write_json(args.output / "prepared.json", result)
        elif args.command == "report":
            from dt102.reporting import build_report
            result = build_report(args.experiment)
        else:
            import yaml
            data = read_json(args.input)
            config = yaml.safe_load(args.config.read_text(encoding="utf-8")) if hasattr(args, "config") else {}
            if args.command == "run":
                from dt102.experiments import run_experiments
                result = run_experiments(data, config, args.output, smoke=args.smoke)
            elif args.command == "evaluate":
                from dt102.evaluation import evaluate_locked
                result = evaluate_locked(args.model, data, args.output)
            else:
                parts = {name: [r for r in data["records"] if r["id"] in ids] for name, ids in data["splits"].items()}
                if args.command == "train":
                    from dt102.models import train_model
                    result = train_model(parts["train"], parts["valid"], {**config, "smoke": data["smoke"]}, args.output)
                else:
                    from dt102.calibration import lock_bundle
                    result = lock_bundle(args.output, parts["calibration"], parts["threshold"], config)
        print(json.dumps({"status": "ok", "command": args.command, "scope": result.get("status", result.get("claim_scope", "artifact"))}, ensure_ascii=False))
        return 0
    except (ValueError, FileNotFoundError, FileExistsError, KeyError) as exc:
        print(f"Cannot run {args.command}: {exc}. Check source/annotation/config; do not substitute fabricated labels.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
