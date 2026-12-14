"""Evidence-based records; candidate mappings never imply deployed mitigation."""


def build_traceability(record, prediction, controls):
    ids = [cid.upper() for cid in record.get("control_candidates", [])]
    missing = [cid for cid in ids if cid not in controls]
    if missing:
        raise ValueError(f"Unknown control IDs: {missing}")
    return {"record_id": record["id"], "prediction": prediction,
            "evidence": record["evidence"], "reference_threat_labels": record["threat_labels"],
            "control_candidates": [{"id": cid, "title": controls[cid].get("title", "")} for cid in ids],
            "mapping_status": "unreviewed", "validated_control_coverage": None,
            "conditions": record.get("control_conditions", []), "residual_risk": None,
            "limitation": "No independent control relevance/implementation validation; residual risk not measured"}
