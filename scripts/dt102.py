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
    args = parser.parse_args(argv)
    try:
        if args.command == "policy-eda":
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
