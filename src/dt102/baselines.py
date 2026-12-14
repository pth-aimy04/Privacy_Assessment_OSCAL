"""Legacy illustrative rules; unknown context is never labelled safe."""
from .dataset import context_errors

DOMAIN_FIELDS = {
    "cloud_storage": ("permission_type", "sensitivity", "retention_days", "policy_retention_days", "external_collaborator"),
    "video_meeting": ("recording_shared", "permission_type", "notice_given"),
    "byod": ("unmanaged_app", "personal_work_telemetry"),
}


def detect_rules(record):
    c = record["context"]
    errors = context_errors(c)
    if errors:
        raise ValueError("Invalid context: " + "; ".join(errors))
    domain = record["domain"]
    out = []
    personal = c.get("sensitivity") in ("personal", "sensitive")
    if domain == "cloud_storage":
        if c.get("permission_type") == "anyone" and c.get("sensitivity") in ("personal", "sensitive", "internal"):
            out.append("CL01")
        if personal and c.get("retention_days") is not None and c.get("policy_retention_days") is not None:
            if c["retention_days"] > c["policy_retention_days"]:
                out.append("CL02")
        if c.get("external_collaborator") is True and personal:
            out.append("CL03")
    elif domain == "video_meeting":
        if c.get("recording_shared") is True and c.get("permission_type") == "anyone":
            out.append("VM01")
        if c.get("recording_shared") is True and c.get("notice_given") is False:
            out.append("VM02")
    elif domain == "byod":
        if c.get("unmanaged_app") is True:
            out.append("BY01")
        if c.get("personal_work_telemetry") is True:
            out.append("BY02")
    else:
        raise ValueError(f"Unsupported domain: {domain}")
    return out


def rule_prediction(record):
    threats = detect_rules(record)
    missing = [k for k in DOMAIN_FIELDS[record["domain"]] if record["context"].get(k) is None]
    return {"threat_labels": threats, "priority_review": 1 if threats else (None if missing else 0),
            "missing_context": missing, "basis": "rule proxy, not calibrated probability"}
