import pytest


def row(domain, **kw):
    return {"domain": domain, "context": kw}


@pytest.mark.parametrize("record,expected", [
    (row("video_meeting", recording_shared=False, notice_given=False), []),
    (row("video_meeting", recording_shared=True, notice_given=False), ["VM02"]),
    (row("video_meeting", recording_shared=True, notice_given=True), []),
    (row("cloud_storage", permission_type="anyone", sensitivity="personal"), ["CL01"]),
    (row("cloud_storage", retention_days=120, policy_retention_days=90, sensitivity="personal"), ["CL02"]),
    (row("cloud_storage", external_collaborator=True, sensitivity="personal"), ["CL03"]),
    (row("video_meeting", recording_shared=True, notice_given=True, permission_type="anyone"), ["VM01"]),
    (row("byod", unmanaged_app=True), ["BY01"]),
    (row("byod", personal_work_telemetry=True), ["BY02"]),
    (row("cloud_storage", permission_type="user", sensitivity="public"), []),
])
def test_rules(record, expected):
    from dt102.baselines import detect_rules
    assert detect_rules(record) == expected


def test_unknown_context_is_not_assumed_safe():
    from dt102.baselines import rule_prediction
    assert rule_prediction(row("byod"))["priority_review"] is None


def test_invalid_context_string_cannot_become_safe():
    from dt102.baselines import rule_prediction
    with pytest.raises(ValueError, match="context"):
        rule_prediction(row("byod", unmanaged_app="unknown", personal_work_telemetry="unknown"))
