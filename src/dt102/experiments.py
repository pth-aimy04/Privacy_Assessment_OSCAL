"""Registered batch experiments; scientific and smoke runs are explicitly separated."""
from datetime import datetime, timezone
from pathlib import Path
import platform
import time
import pandas as pd
from .baselines import rule_prediction
from .calibration import lock_bundle
from .dataset import assign_groups, build_splits, quality_summary, require_ready
from .evaluation import binary_metrics, evaluate_locked
from .io import fingerprint, write_json
from .models import train_model

VARIANTS = {
    "majority": {"method": "majority", "calibration": "none"},
    "text": {"method": "text", "calibration": "platt"},
    "text_context": {"method": "text_context", "calibration": "platt"},
    "no_autonomy": {"method": "text_context", "calibration": "platt", "include_autonomy": False},
    "uncalibrated": {"method": "text_context", "calibration": "none"},
}


def run_experiments(records, config, output, smoke=False):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    if smoke and not output.name.startswith("smoke"):
        raise ValueError("Synthetic run directory must start with smoke")
    require_ready(records, smoke=smoke)
    grouped = assign_groups(records)
    split = build_splits(grouped, {"seed": config.get("split_seed", 42), "n_folds": config.get("n_folds", 10)})
    parts = {name: [r for r in grouped if r["id"] in ids] for name, ids in split.items()}
    variants = config.get("variants", list(VARIANTS))
    seeds = config.get("seeds", [42, 43, 44])
    if not variants or any(v not in VARIANTS for v in variants) or not seeds:
        raise ValueError("Nonempty registered variants and seeds required")
    output.mkdir(parents=True)
    manifest = {"status": "synthetic smoke only" if smoke else "research: annotated reference labels",
                "completed": False, "config": config, "data_sha256": fingerprint(records),
                "split_sha256": fingerprint(split), "split_ids": split,
                "created_utc": datetime.now(timezone.utc).isoformat(), "python": platform.python_version(),
                "pending": ["independent threat/control validation", "usability study", "leave-one-domain-out", "external PrivacyGLUE benchmark"]}
    write_json(output / "manifest.json", manifest)
    write_json(output / "quality.json", quality_summary(records))
    write_json(output / "records.json", grouped)
    costs = config.get("costs", {"fn": 5, "fp": 1})
    # Rules are an abstaining decision proxy; do not fabricate calibrated probabilities.
    rule_rows = [{"id": r["id"], "label": r["priority_review"], **rule_prediction(r)} for r in parts["test"]]
    known = [r for r in rule_rows if r["priority_review"] is not None]
    write_json(output / "rules.json", {"basis": "rule proxy; not an ML probability or reference label",
               "decision_coverage": len(known) / len(rule_rows), "rows": rule_rows,
               "confusion_on_covered": {"tp": sum(r["label"] == 1 and r["priority_review"] == 1 for r in known),
                                        "fp": sum(r["label"] == 0 and r["priority_review"] == 1 for r in known),
                                        "fn": sum(r["label"] == 1 and r["priority_review"] == 0 for r in known)}})
    rows = []
    with (output / "events.jsonl").open("w", encoding="utf-8") as log:
        import json
        for variant in variants:
            settings = VARIANTS[variant]
            for seed in seeds:
                started = time.perf_counter()
                run = output / variant / f"seed-{seed}"
                model_path = run / "model"
                meta = train_model(parts["train"], parts["valid"],
                    {**settings, "seed": seed, "C_grid": config.get("C_grid", [.1, 1., 10.]), "smoke": smoke}, model_path)
                lock_bundle(model_path, parts["calibration"], parts["threshold"], {"method": settings["calibration"], "costs": costs})
                result = evaluate_locked(model_path, parts["test"], run / "test")
                rows.append({"variant": variant, "seed": seed, "scope": manifest["status"], "threshold": result["threshold"],
                             **{k: v for k, v in result["metrics"].items() if not isinstance(v, list)},
                             "training_seconds": meta["training_seconds"], "inference_seconds": result["inference_seconds"],
                             "rss_after_training_bytes": meta["rss_after_training_bytes"],
                             "fixed_05_decision_cost": result["fixed_05_metrics"]["decision_cost"]})
                log.write(json.dumps({"variant": variant, "seed": seed, "event": "completed", "seconds": time.perf_counter()-started}) + "\n")
                log.flush()
    pd.DataFrame(rows).to_csv(output / "summary.csv", index=False)
    manifest["completed"] = True
    write_json(output / "manifest.json", manifest)
    return manifest
