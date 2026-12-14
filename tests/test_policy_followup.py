import pytest
from dt102.io import write_json
from dt102.policy_followup import audit_policy_followup


def test_followup_rejects_simulated_or_incomplete_runs(tmp_path):
    for name in ('a','b'):
        write_json(tmp_path/name/'manifest.json',{'kind':'real_policy_experiment','synthetic_records':1,'completed':True})
    with pytest.raises(ValueError,match='real'):
        audit_policy_followup(tmp_path/'a',tmp_path/'b',tmp_path/'output.json')
    assert not (tmp_path/'output.json').exists()


def test_followup_refuses_unmatched_splits_before_comparing_scores(tmp_path):
    base={'kind':'real_policy_experiment','synthetic_records':0,'completed':True,'records_sha256':'same'}
    write_json(tmp_path/'a/manifest.json',{**base,'splits_sha256':'first'})
    write_json(tmp_path/'b/manifest.json',{**base,'splits_sha256':'different'})
    with pytest.raises(ValueError,match='identical'):
        audit_policy_followup(tmp_path/'a',tmp_path/'b',tmp_path/'output.json')
    assert not (tmp_path/'output.json').exists()
