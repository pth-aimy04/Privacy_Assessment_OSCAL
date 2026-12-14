"""Batch research: published native labels and evidence-based PIA case studies."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("prepare-oscal")
    p.add_argument("--output",type=Path,default=Path("data/knowledge/oscal"))
    p.add_argument("--cache",type=Path)
    p=sub.add_parser("download-policies")
    p.add_argument("--output",type=Path,default=Path("data/raw/external/2026-12-14"))
    p=sub.add_parser("prepare-policies")
    p.add_argument("--mapp",type=Path,required=True)
    p.add_argument("--opp",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p=sub.add_parser("run-policies",help="Only real published native categories; no new risk labels")
    p.add_argument("--prepared",type=Path,required=True)
    p.add_argument("--config",type=Path,default=Path("configs/policy_experiments.yaml"))
    p.add_argument("--output",type=Path,required=True)
    p=sub.add_parser("report-policies")
    p.add_argument("--experiment",type=Path,required=True)
    p=sub.add_parser("policy-eda")
    p.add_argument("--prepared",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p=sub.add_parser("audit-policy-followup")
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--followup",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p=sub.add_parser("collect-pia",help="Collect public evidence only, never training labels")
    p.add_argument("--registry",type=Path,default=Path("configs/pia_sources.json"))
    p.add_argument("--raw-output",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p=sub.add_parser("verify-pia")
    p.add_argument("--collection",type=Path,required=True)
    p.add_argument("--raw-directory",type=Path,required=True)
    p=sub.add_parser("build-pia-case-study",help="Descriptive, source-grounded cases; no annotation or risk classifier")
    p.add_argument("--collection",type=Path,required=True)
    p.add_argument("--raw-directory",type=Path,required=True)
    p.add_argument("--proposals",type=Path,default=Path("configs/pia_candidate_proposals.json"))
    p.add_argument("--analysis",type=Path,default=Path("configs/pia_case_analysis.json"))
    p.add_argument("--output",type=Path,required=True)
    p=sub.add_parser("build-research-pack",help="Figures, diagrams and tables from frozen real results only")
    p.add_argument("--prepared",type=Path,required=True)
    p.add_argument("--reference",type=Path,required=True)
    p.add_argument("--followup",type=Path,required=True)
    p.add_argument("--audit",type=Path,default=Path("docs/implementation/followup-20261214/followup-audit.json"))
    p.add_argument("--case-study",type=Path,default=Path("reports/pia-case-study-v1"))
    p.add_argument("--output",type=Path,required=True)
    args=parser.parse_args(argv)
    try:
        from dt102.research_scope import load_research_scope
        load_research_scope()
        if args.command=="build-research-pack":
            from dt102.research_pack import build_research_pack
            result=build_research_pack(args.prepared,args.reference,args.followup,args.audit,args.case_study,args.output)
        elif args.command=="prepare-oscal":
            from dt102.catalog import prepare_oscal,COMMIT
            result=prepare_oscal(COMMIT,args.output,args.cache)
        elif args.command=="download-policies":
            from dt102.policy_data import download_policy_archives
            result=download_policy_archives(args.output)
        elif args.command=="prepare-policies":
            from dt102.policy_data import prepare_policies
            result=prepare_policies(args.mapp,args.opp,args.output)
        elif args.command=="run-policies":
            import yaml
            from dt102.policy_experiments import run_policy_experiments
            result=run_policy_experiments(args.prepared,yaml.safe_load(args.config.read_text(encoding="utf-8")),args.output)
        elif args.command=="report-policies":
            from dt102.policy_report import build_policy_report
            result=build_policy_report(args.experiment)
        elif args.command=="policy-eda":
            from dt102.policy_report import build_policy_eda
            result=build_policy_eda(args.prepared,args.output)
        elif args.command=="audit-policy-followup":
            from dt102.policy_followup import audit_policy_followup
            result=audit_policy_followup(args.reference,args.followup,args.output)
        elif args.command=="collect-pia":
            from dt102.pia_evidence import collect_pia_evidence
            result=collect_pia_evidence(args.registry,args.raw_output,args.output)
            if not result["completed"]:
                print(json.dumps(result["failed_sources"]),file=sys.stderr)
                return 2
        elif args.command=="verify-pia":
            from dt102.pia_evidence import verify_pia_collection
            result=verify_pia_collection(args.collection,args.raw_directory)
        else:
            from dt102.catalog import CATALOG_SHA256
            from dt102.pia_case_study import build_pia_case_study
            result=build_pia_case_study(args.collection,args.raw_directory,args.proposals,args.analysis,
                                       Path("data/knowledge/oscal/catalog.json"),CATALOG_SHA256,args.output)
        print(json.dumps({"status":"ok","command":args.command,"scope":result.get("status","artifact")},ensure_ascii=False))
        return 0
    except (ValueError,FileNotFoundError,FileExistsError,KeyError) as exc:
        print(f"Cannot run {args.command}: {exc}. Check published source/config; never substitute fabricated labels.",file=sys.stderr)
        return 2


if __name__=="__main__":
    raise SystemExit(main())
