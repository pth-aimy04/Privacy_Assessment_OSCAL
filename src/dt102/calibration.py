"""Fit calibration and operational threshold strictly on development data."""
from pathlib import Path
import joblib
import numpy as np
from scipy.special import logit
from sklearn.linear_model import LogisticRegression
from .dataset import ensure_disjoint, require_ready
from .io import digest_bytes, fingerprint, write_json
from .models import load_model, predict_probability


def checked_probabilities(probabilities):
    p = np.asarray(probabilities, dtype=float)
    if p.ndim != 1 or not np.all(np.isfinite(p)) or np.any((p < 0) | (p > 1)):
        raise ValueError("Probabilities must be finite values in [0, 1]")
    return p


def fit_calibrator(y_true, scores, method):
    p = checked_probabilities(scores)
    if len(y_true) != len(p) or set(y_true) != {0, 1}:
        raise ValueError("Calibration requires aligned labels and both classes")
    if method == "none":
        return None
    if method != "platt":
        raise ValueError("Supported calibration methods: none, platt")
    return LogisticRegression(C=1e6, random_state=0, max_iter=1000).fit(logit(np.clip(p, 1e-6, 1-1e-6)).reshape(-1, 1), y_true)


def apply_calibrator(calibrator, probabilities):
    p = checked_probabilities(probabilities)
    return p if calibrator is None else calibrator.predict_proba(logit(np.clip(p, 1e-6, 1-1e-6)).reshape(-1, 1))[:, 1]


def select_threshold(y_true, probabilities, costs):
    y = np.asarray(y_true)
    p = checked_probabilities(probabilities)
    if len(y) != len(p) or set(y) != {0, 1}:
        raise ValueError("Threshold selection requires aligned labels and both classes")
    if not all(np.isfinite(costs[k]) and costs[k] > 0 for k in ("fn", "fp")):
        raise ValueError("Positive finite FN/FP costs required")
    candidates = np.unique(np.r_[0., p, np.nextafter(1., 2.)])
    best = None
    for threshold in candidates:
        pred = p >= threshold
        fn = int(np.sum((y == 1) & ~pred))
        fp = int(np.sum((y == 0) & pred))
        recall = float(np.sum((y == 1) & pred) / np.sum(y == 1))
        cost = float(costs["fn"] * fn + costs["fp"] * fp)
        key = cost, -recall, float(threshold)
        if best is None or key < best[0]:
            best = key, {"threshold": float(threshold), "cost": cost, "recall": recall, "costs": costs}
    return best[1]


def lock_bundle(model_bundle, calibration_records, threshold_records, config):
    path = Path(model_bundle)
    if (path / "locked.json").exists():
        raise FileExistsError("Threshold already locked; create a new experiment")
    model, meta = load_model(path)
    for records in (calibration_records, threshold_records):
        require_ready(records, smoke=meta["config"]["smoke"])
    partitions = {**meta["development_records"], "calibration": calibration_records, "threshold": threshold_records}
    ensure_disjoint(partitions)
    calibrator = fit_calibrator([r["priority_review"] for r in calibration_records], predict_probability(model, calibration_records), config["method"])
    probabilities = apply_calibrator(calibrator, predict_probability(model, threshold_records))
    selected = select_threshold([r["priority_review"] for r in threshold_records], probabilities, config["costs"])
    joblib.dump(calibrator, path / "calibrator.joblib")
    lock = {**selected, "calibration_method": config["method"], "development_records": partitions,
            "calibration_hash": fingerprint(calibration_records), "threshold_hash": fingerprint(threshold_records),
            "model_sha256": meta["model_sha256"], "training_sha256": digest_bytes((path / "training.json").read_bytes()),
            "calibrator_sha256": digest_bytes((path / "calibrator.joblib").read_bytes())}
    write_json(path / "locked.json", lock)
    return lock
