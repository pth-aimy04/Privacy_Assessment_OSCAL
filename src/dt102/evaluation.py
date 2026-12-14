"""Read-only locked-model evaluation, undefined metrics explicit."""
from pathlib import Path
import time
import joblib
import numpy as np
from sklearn.metrics import average_precision_score, brier_score_loss, f1_score, log_loss
from .calibration import apply_calibrator, checked_probabilities
from .dataset import assign_groups, ensure_disjoint, require_ready
from .io import digest_bytes, fingerprint, read_json, write_json
from .models import load_model, predict_probability


def binary_metrics(y_true, probabilities, threshold, costs=None):
    y = np.asarray(y_true)
    p = checked_probabilities(probabilities)
    if len(y) != len(p) or len(y) == 0 or not set(y) <= {0, 1}:
        raise ValueError("Nonempty aligned binary labels required")
    costs = costs or {"fn": 5, "fp": 1}
    pred = p >= threshold
    tp, fp, fn, tn = [int(np.sum(mask)) for mask in (
        (y == 1) & pred, (y == 0) & pred, (y == 1) & ~pred, (y == 0) & ~pred)]
    undefined = []
    def ratio(a, b, name):
        if not b:
            undefined.append(name)
            return None
        return a / b
    pr_auc = float(average_precision_score(y, p)) if len(set(y)) == 2 else None
    if pr_auc is None:
        undefined.append("pr_auc: only one reference class")
        undefined.append("macro_f1: missing reference class")
    bins = np.minimum((p * 10).astype(int), 9)
    ece = sum(float(np.mean(bins == b) * abs(np.mean(p[bins == b]) - np.mean(y[bins == b]))) for b in range(10) if np.any(bins == b))
    return {"n": len(y), "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": ratio(tp, tp + fp, "precision"), "recall": ratio(tp, tp + fn, "recall"),
            "macro_f1": float(f1_score(y, pred, labels=[0, 1], average="macro", zero_division=0)) if len(set(y)) == 2 else None,
            "micro_f1": float(f1_score(y, pred, labels=[0, 1], average="micro", zero_division=0)),
            "pr_auc": pr_auc, "brier": float(brier_score_loss(y, p)),
            "log_loss": float(log_loss(y, np.c_[1-p, p], labels=[0, 1])),
            "ece_10_equal_width": ece, "decision_cost": float(costs["fn"] * fn + costs["fp"] * fp),
            "alert_fraction": float(np.mean(pred)), "undefined": undefined}


def group_bootstrap(rows, threshold, seed=42, samples=200):
    groups = sorted({r["group_id"] for r in rows})
    if len(groups) < 2:
        return {"macro_f1_95ci": None, "reason": "fewer than 2 independent groups"}
    rng = np.random.default_rng(seed)
    scores = []
    skipped = 0
    for _ in range(samples):
        selected = rng.choice(groups, size=len(groups), replace=True)
        sample = [r for g in selected for r in rows if r["group_id"] == g]
        if {r["label"] for r in sample} != {0, 1}:
            skipped += 1
            continue
        scores.append(float(f1_score([r["label"] for r in sample], [r["probability"] >= threshold for r in sample],
                                     labels=[0, 1], average="macro", zero_division=0)))
    return {"macro_f1_95ci": [float(v) for v in np.percentile(scores, [2.5, 97.5])] if len(scores) >= 2 else None,
            "method": "percentile bootstrap by provenance group, conditional on both classes present",
            "samples": samples, "valid_samples": len(scores), "skipped_single_class": skipped, "seed": seed}


def evaluate_locked(model_bundle, test_records, output):
    path, output = Path(model_bundle), Path(output)
    if output.exists():
        raise FileExistsError(output)
    lock = read_json(path / "locked.json")
    for name, key in (("model.joblib", "model_sha256"), ("training.json", "training_sha256"), ("calibrator.joblib", "calibrator_sha256")):
        if digest_bytes((path / name).read_bytes()) != lock[key]:
            raise ValueError(f"Locked artifact checksum mismatch: {name}")
    model, meta = load_model(path)
    require_ready(test_records, smoke=meta["config"]["smoke"])
    ensure_disjoint({**lock["development_records"], "test": test_records})
    test_records = assign_groups(test_records)
    started = time.perf_counter()
    raw = predict_probability(model, test_records)
    calibrator = joblib.load(path / "calibrator.joblib")
    probabilities = apply_calibrator(calibrator, raw)
    rows = [{"id": r["id"], "group_id": r["group_id"], "domain": r["domain"],
             "label": r["priority_review"], "raw_probability": float(p0), "probability": float(p),
             "prediction": int(p >= lock["threshold"])} for r, p0, p in zip(test_records, raw, probabilities)]
    result = {"threshold": lock["threshold"], "test_hash": fingerprint(test_records), "claim_scope": meta["claim_scope"],
              "model_bundle": str(path), "lock_sha256": digest_bytes((path / "locked.json").read_bytes()),
              "metrics": binary_metrics([r["label"] for r in rows], probabilities, lock["threshold"], lock["costs"]),
              "uncalibrated_metrics": binary_metrics([r["label"] for r in rows], raw, lock["threshold"], lock["costs"]),
              "fixed_05_metrics": binary_metrics([r["label"] for r in rows], probabilities, .5, lock["costs"]),
              "by_domain": {}, "inference_seconds": time.perf_counter() - started,
              "bootstrap": group_bootstrap(rows, lock["threshold"])}
    for domain in sorted({r["domain"] for r in rows}):
        subset = [r for r in rows if r["domain"] == domain]
        result["by_domain"][domain] = binary_metrics([r["label"] for r in subset], [r["probability"] for r in subset], lock["threshold"], lock["costs"])
    output.mkdir(parents=True)
    write_json(output / "predictions.json", rows)
    write_json(output / "metrics.json", result)
    return result
