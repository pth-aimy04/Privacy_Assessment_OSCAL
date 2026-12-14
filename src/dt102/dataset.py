"""Record validation, conservative provenance grouping and fixed splits."""
from collections import Counter
from copy import deepcopy
from difflib import SequenceMatcher
import re
import unicodedata
import math
import numpy as np
from sklearn.model_selection import StratifiedGroupKFold
from .io import fingerprint

DOMAINS = {"video_meeting", "byod", "cloud_storage"}
REQUIRED = ("id", "source_id", "document_id", "provider_id", "scenario_family_id", "language", "domain", "text", "context",
            "synthetic", "priority_review", "threat_labels", "evidence", "annotation_status")
PARTITIONS = ("train", "valid", "calibration", "threshold", "test")
BOOL_FIELDS = {"notice_given", "recording_shared", "external_collaborator", "unmanaged_app", "personal_work_telemetry",
               "autonomy_restricted", "purpose_disclosed", "deletion_available"}
ENUM_FIELDS = {"permission_type": {"user", "group", "domain", "anyone"},
               "sensitivity": {"public", "internal", "personal", "sensitive"}}


def context_errors(context):
    if not isinstance(context, dict):
        return ["context must be an object"]
    errors = []
    for key, value in context.items():
        if value is None:
            continue
        if key in BOOL_FIELDS and type(value) is not bool:
            errors.append(f"context.{key}: boolean or null required")
        if key in ENUM_FIELDS and (not isinstance(value, str) or value not in ENUM_FIELDS[key]):
            errors.append(f"context.{key}: unsupported enum; use null for unknown")
        if key in ("retention_days", "policy_retention_days"):
            if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
                errors.append(f"context.{key}: nonnegative finite number or null required")
    return errors


def normalize(text):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip().casefold()


def validate_records(records):
    errors, seen = [], set()
    if not isinstance(records, list):
        return [{"id": "<dataset>", "field": "records", "message": "JSON array required"}]
    for r in records:
        if not isinstance(r, dict):
            errors.append({"id": "<invalid>", "field": "record", "message": "object required"})
            continue
        rid = r.get("id", "<missing>")
        def err(field, message):
            errors.append({"id": rid, "field": field, "message": message})
        for key in REQUIRED:
            if key not in r:
                err(key, "missing field")
        if not isinstance(rid, str) or not rid.strip():
            err("id", "invalid ID")
        elif rid in seen:
            err("id", "duplicate or invalid ID")
        else:
            seen.add(rid)
        for key in ("source_id", "document_id", "provider_id", "scenario_family_id", "language", "text"):
            if not isinstance(r.get(key), str) or not r[key].strip():
                err(key, "nonempty string required")
        if not isinstance(r.get("domain"), str) or r["domain"] not in DOMAINS:
            err("domain", "unsupported domain")
        if type(r.get("priority_review")) is not int or r["priority_review"] not in (0, 1):
            err("priority_review", "adjudicated binary label required; unknown remains null")
        if type(r.get("synthetic")) is not bool:
            err("synthetic", "boolean required")
        for message in context_errors(r.get("context")):
            err("context", message)
        if not isinstance(r.get("threat_labels"), list):
            err("threat_labels", "list required")
        if not isinstance(r.get("evidence"), list) or not r["evidence"]:
            err("evidence", "source evidence and rationale required")
        elif any(not isinstance(e, dict) or not all(e.get(k) for k in ("source_id", "locator", "rationale")) for e in r["evidence"]):
            err("evidence", "source_id, locator, rationale required")
        if r.get("annotation_status") != "adjudicated":
            err("annotation_status", "independent annotation/adjudication required")
    return errors


def require_ready(records, smoke=False):
    if not records:
        raise ValueError("No annotated records; complete the pilot before research runs")
    errors = validate_records(records)
    if errors:
        raise ValueError(f"Dataset not research-ready: {errors[:5]}")
    if not smoke and any(r.get("synthetic") is not False for r in records):
        raise ValueError("synthetic records are restricted to --smoke runs")
    if not smoke:
        for r in records:
            trace = r.get("annotation_provenance", {})
            ids = trace.get("annotator_ids", []) if isinstance(trace, dict) else []
            valid_ids = isinstance(ids, list) and len(ids) >= 2 and all(isinstance(i, str) and i.strip() for i in ids)
            fields = ("adjudicator_id", "codebook_version", "independent_labels_ref", "adjudication_ref")
            if (not valid_ids or len(set(ids)) != len(ids) or
                not all(isinstance(trace.get(k), str) and trace[k].strip() for k in fields)):
                raise ValueError(f"annotation_provenance required for {r['id']}: distinct annotators, codebook and independent/adjudication references")


def assign_groups(records):
    records = deepcopy(records)
    parent = list(range(len(records)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    def union(a, b):
        parent[root(b)] = root(a)
    seen = {}
    for i, r in enumerate(records):
        for key in ("document_id", "provider_id", "scenario_family_id"):
            value = (key, r.get(key))
            if value[1]:
                if value in seen:
                    union(i, seen[value])
                seen[value] = i
        textkey = ("text", normalize(r["text"]))
        if textkey in seen:
            union(i, seen[textkey])
        seen[textkey] = i
    # Conservative automatic near-duplicate grouping. Short descriptions require manual review.
    texts = [normalize(r["text"]) for r in records]
    for i, a in enumerate(texts):
        for j in range(i):
            b = texts[j]
            if min(len(a), len(b)) >= 100 and SequenceMatcher(None, a, b).ratio() >= .95:
                union(i, j)
    components = {}
    for i, r in enumerate(records):
        components.setdefault(root(i), []).append(r["id"])
    for i, r in enumerate(records):
        r["group_id"] = fingerprint(sorted(components[root(i)]))[:20]
    return records


def build_splits(records, config):
    errors = validate_records(records)
    if errors:
        raise ValueError(f"Invalid dataset: {errors[:3]}")
    grouped = assign_groups(records)
    folds = config.get("n_folds", 10)
    if folds != 10:
        raise ValueError("This protocol uses 10 folds: 60/10/10/10/10; use a reviewed protocol for alternatives")
    groups = [r["group_id"] for r in grouped]
    if len(set(groups)) < folds:
        raise ValueError("Too few independent groups for five-way split; collect data or review CV protocol")
    y = [r["priority_review"] for r in grouped]
    splitter = StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=config.get("seed", 42))
    result = {k: [] for k in PARTITIONS}
    for fold, (_, indices) in enumerate(splitter.split(np.zeros(len(y)), y, groups)):
        name = "train" if fold < 6 else PARTITIONS[fold - 5]
        result[name].extend(grouped[i]["id"] for i in indices)
    lookup = {r["id"]: r for r in grouped}
    for name, ids in result.items():
        if {lookup[i]["priority_review"] for i in ids} != {0, 1}:
            raise ValueError(f"Partition {name} lacks both classes; insufficient groups/class balance")
        result[name].sort()
    return result


def quality_summary(records):
    errors = validate_records(records)
    items = [r for r in records if isinstance(r, dict)] if isinstance(records, list) else []
    texts = [normalize(r["text"]) for r in items if isinstance(r.get("text"), str)]
    return {"records": len(records) if isinstance(records, list) else 0, "errors": errors,
            "domains": dict(Counter(str(r.get("domain")) for r in items)),
            "labels": dict(Counter(str(r.get("priority_review")) for r in items)),
            "sources": dict(Counter(str(r.get("source_id")) for r in items)),
            "synthetic_count": sum(r.get("synthetic") is True for r in items),
            "exact_duplicate_count": len(texts) - len(set(texts)),
            "independent_groups": None if errors else len({r["group_id"] for r in assign_groups(items)})}


def ensure_disjoint(partitions):
    """Check transitive provenance and text overlap across all supplied partitions."""
    items, owners = [], []
    for name, records in partitions.items():
        items.extend(records)
        owners.extend([name] * len(records))
    ids = [r["id"] for r in items]
    if len(ids) != len(set(ids)):
        raise ValueError("Record ID overlap between partitions")
    group_owners = {}
    for r, owner in zip(assign_groups(items), owners):
        group_owners.setdefault(r["group_id"], set()).add(owner)
    if any(len(v) > 1 for v in group_owners.values()):
        raise ValueError("Provenance/text group overlap between partitions")
