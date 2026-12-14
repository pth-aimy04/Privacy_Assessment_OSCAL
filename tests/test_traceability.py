import pytest
from test_dataset import make_record


def test_unreviewed_mapping_and_residual_risk_are_not_validated():
    from dt102.traceability import build_traceability
    r = make_record()
    r["control_candidates"] = ["AC-3"]
    result = build_traceability(r, {"priority_review": 1, "probability": .8}, {"AC-3": {"title": "Access"}})
    assert result["mapping_status"] == "unreviewed"
    assert result["validated_control_coverage"] is None
    assert result["residual_risk"] is None
    assert result["evidence"] == r["evidence"]


def test_unknown_control_rejected():
    from dt102.traceability import build_traceability
    r = make_record(control_candidates=["NONEXISTENT"])
    with pytest.raises(ValueError, match="Unknown control"):
        build_traceability(r, {}, {})
