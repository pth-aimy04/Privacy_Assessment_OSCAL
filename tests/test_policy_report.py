import numpy as np
import pytest


def test_paired_group_bootstrap_identical_models_zero_difference():
    from dt102.policy_report import paired_group_bootstrap
    # Hand-written confusion counts test the statistic only; never training/experiment records.
    a = np.array([[3,1,2,4], [2,2,1,5], [1,0,1,3]])
    result = paired_group_bootstrap(a, a, samples=100, seed=42)
    assert result['positive_f1_difference_95ci'] == [0.0, 0.0]
    assert result['valid_samples'] == 100
    assert result['bootstrap_seed'] == 42
    assert 'seed' not in result  # Must not overwrite the outer model seed in report rows.


def test_report_refuses_smoke_or_incomplete_run(tmp_path):
    from dt102.policy_report import build_policy_report
    from dt102.io import write_json
    write_json(tmp_path / 'manifest.json', {'kind':'synthetic smoke only','completed':True})
    with pytest.raises(ValueError, match='real'):
        build_policy_report(tmp_path)
    write_json(tmp_path / 'manifest.json', {'kind':'real_policy_experiment','completed':False,'synthetic_records':0})
    with pytest.raises(ValueError, match='complete'):
        build_policy_report(tmp_path)
