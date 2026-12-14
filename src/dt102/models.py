"""Small supervised models; all transforms fit on train only."""
from pathlib import Path
import platform
import time
import joblib
import numpy as np
import pandas as pd
import psutil
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from .dataset import ensure_disjoint, require_ready
from .io import digest_bytes, fingerprint, read_json, write_json

CONTEXT_FIELDS = ("notice_given", "recording_shared", "permission_type", "sensitivity", "retention_days",
                  "policy_retention_days", "external_collaborator", "unmanaged_app", "personal_work_telemetry",
                  "autonomy_restricted", "purpose_disclosed", "deletion_available")


def feature_rows(records, use_context=True, include_autonomy=True):
    rows = []
    for r in records:
        item = {"text": r["text"]}
        if use_context:
            item["domain"] = r["domain"]
            for key in CONTEXT_FIELDS:
                if key == "autonomy_restricted" and not include_autonomy:
                    continue
                value = r["context"].get(key)
                item[key] = "__unknown__" if value is None else str(value)
        rows.append(item)
    return rows


def frame(records, config):
    return pd.DataFrame(feature_rows(records, use_context=config["method"] == "text_context",
                                    include_autonomy=config.get("include_autonomy", True)))


def predict_probability(model, records):
    return model.predict_proba(frame(records, model.dt102_config))[:, 1]


def train_model(train_records, valid_records, config, output):
    config = {"method": "text", "seed": 42, "C_grid": [.1, 1., 10.], "smoke": False, **config}
    for records in (train_records, valid_records):
        require_ready(records, smoke=config["smoke"])
    ensure_disjoint({"train": train_records, "valid": valid_records})
    if {r["priority_review"] for r in train_records} != {0, 1}:
        raise ValueError("Training requires both classes")
    if config["method"] not in ("majority", "text", "text_context"):
        raise ValueError("Unknown model method")
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    started = time.perf_counter()
    x_train, x_valid = frame(train_records, config), frame(valid_records, config)
    y_train = [r["priority_review"] for r in train_records]
    y_valid = [r["priority_review"] for r in valid_records]
    trials, best = [], None
    grid = [None] if config["method"] == "majority" else config["C_grid"]
    if not grid or len(grid) > 3:
        raise ValueError("Pre-registered C_grid must have 1–3 candidates")
    for c in grid:
        transforms = [("text", TfidfVectorizer(ngram_range=(1, 2), max_features=10000, sublinear_tf=True), "text")]
        if config["method"] == "text_context":
            transforms.append(("context", OneHotEncoder(handle_unknown="ignore"), [k for k in x_train if k != "text"]))
        classifier = DummyClassifier(strategy="prior") if c is None else LogisticRegression(
            C=c, random_state=config["seed"], max_iter=1000, class_weight=None)
        model = Pipeline([("features", ColumnTransformer(transforms)), ("classifier", classifier)])
        model.dt102_config = config
        model.fit(x_train, y_train)
        score = float(log_loss(y_valid, model.predict_proba(x_valid), labels=[0, 1]))
        trials.append({"C": c, "valid_log_loss": score})
        if best is None or score < best[0]:
            best = score, model, c
    output.mkdir(parents=True)
    joblib.dump(best[1], output / "model.joblib")
    metadata = {"config": config, "selected_C": best[2], "trials": trials,
                "train_hash": fingerprint(train_records), "valid_hash": fingerprint(valid_records),
                "development_records": {"train": train_records, "valid": valid_records},
                "model_sha256": digest_bytes((output / "model.joblib").read_bytes()),
                "training_seconds": time.perf_counter() - started,
                "rss_after_training_bytes": psutil.Process().memory_info().rss,
                "python": platform.python_version(), "sklearn": sklearn.__version__,
                "claim_scope": "synthetic smoke only" if config["smoke"] else "annotated reference labels, not observed harm"}
    write_json(output / "training.json", metadata)
    return metadata


def load_model(path):
    path = Path(path)
    meta = read_json(path / "training.json")
    if digest_bytes((path / "model.joblib").read_bytes()) != meta["model_sha256"]:
        raise ValueError("Model artifact checksum mismatch")
    return joblib.load(path / "model.joblib"), meta
