from copy import deepcopy
import pytest


def make_record(i=0, **updates):
    r = {"id": f"r{i}", "source_id": "fixture", "document_id": f"d{i}",
         "provider_id": f"p{i}", "scenario_family_id": f"f{i}", "language": "en",
         "domain": ["video_meeting", "byod", "cloud_storage"][i % 3],
         "text": f"Distinct scenario {i}: " + ("private recording disclosure" if i % 2 else "restricted access notice"),
         "context": {"notice_given": bool(i % 2), "autonomy_restricted": bool(i % 2)},
         "synthetic": True, "priority_review": i % 2, "threat_labels": [],
         "evidence": [{"source_id": "fixture", "locator": str(i), "rationale": "test only"}],
         "annotation_status": "adjudicated"}
    r.update(updates)
    return r


def test_unknown_label_and_synthetic_are_not_research_ready():
    from dt102.dataset import validate_records, require_ready
    records = [make_record(priority_review=None)]
    assert any(e["field"] == "priority_review" for e in validate_records(records))
    with pytest.raises(ValueError, match="synthetic"):
        require_ready([make_record()], smoke=False)
    require_ready([make_record()], smoke=True)


def test_group_union_prevents_source_family_translation_and_duplicate_leakage():
    from dt102.dataset import assign_groups
    a = make_record(0)
    b = make_record(1, scenario_family_id=a["scenario_family_id"], language="vi")
    c = make_record(2, document_id=b["document_id"])
    d = make_record(3, text=a["text"])
    grouped = assign_groups([a, b, c, d])
    assert len({r["group_id"] for r in grouped}) == 1


def test_group_splits_reproducible_disjoint_and_both_classes():
    from dt102.dataset import build_splits, validate_records
    records = [make_record(i) for i in range(120)]
    assert validate_records(records) == []
    config = {"seed": 42, "n_folds": 10}
    a = build_splits(records, config)
    assert a == build_splits(records, config)
    all_ids = [i for ids in a.values() for i in ids]
    assert len(all_ids) == len(set(all_ids)) == 120
    for ids in a.values():
        assert {r["priority_review"] for r in records if r["id"] in ids} == {0, 1}


def test_too_few_groups_and_duplicate_ids_rejected():
    from dt102.dataset import build_splits, validate_records
    with pytest.raises(ValueError, match="groups"):
        build_splits([make_record()], {"seed": 42})
    assert any(e["field"] == "id" for e in validate_records([make_record(), make_record()]))


def test_schema_rejects_missing_evidence_invalid_domain_and_nonbinary_target():
    from dt102.dataset import validate_records
    r = make_record(priority_review=3, domain="unknown", evidence=[])
    errors = {e["field"] for e in validate_records([r])}
    assert {"priority_review", "domain", "evidence"} <= errors


def test_context_types_and_research_annotation_trace_required():
    from dt102.dataset import validate_records, require_ready
    r = make_record(synthetic=False)
    r["context"]["notice_given"] = "false"
    assert any(e["field"] == "context" for e in validate_records([r]))
    r["context"]["notice_given"] = None
    with pytest.raises(ValueError, match="annotation_provenance"):
        require_ready([r], smoke=False)
    r["annotation_provenance"] = {"annotator_ids": ["a", "b"], "adjudicator_id": "c", "codebook_version": "pilot-v1",
                                  "independent_labels_ref": "annotations/independent.csv", "adjudication_ref": "annotations/adjudication.csv"}
    require_ready([r], smoke=False)
    r["annotation_provenance"]["annotator_ids"] = ["a", "a"]
    with pytest.raises(ValueError, match="annotation_provenance"):
        require_ready([r], smoke=False)


@pytest.mark.parametrize("record", [None, [], {"id": []}])
def test_malformed_record_quality_is_actionable(record):
    from dt102.dataset import quality_summary
    assert quality_summary([record])["errors"]


@pytest.mark.parametrize("context", [{"permission_type": "unknown"}, {"retention_days": -1},
                                     {"retention_days": "90"}, {"sensitivity": "nonsense"}])
def test_invalid_context_enums_and_retention(context):
    from dt102.dataset import validate_records
    assert any(e["field"] == "context" for e in validate_records([make_record(context=context)]))
