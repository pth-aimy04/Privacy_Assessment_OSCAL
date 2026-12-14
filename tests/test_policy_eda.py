import pytest


def test_policy_eda_rejects_non_real_manifest(tmp_path):
    from dt102.policy_report import build_policy_eda
    from dt102.io import write_json
    write_json(tmp_path/'manifest.json',{'kind':'synthetic smoke only'})
    with pytest.raises(ValueError,match='real'):
        build_policy_eda(tmp_path,tmp_path/'eda')
