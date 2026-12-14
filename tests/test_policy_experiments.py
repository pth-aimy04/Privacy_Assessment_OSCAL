"""Experiment integration uses only actual published MAPP records when locally available."""
from pathlib import Path
import copy
import pytest


@pytest.fixture
def real_records():
    from dt102.policy_data import import_mapp, group_policy_records
    p = Path('data/raw/external/2026-12-14/MAPP_Corpus.zip')
    if not p.exists():
        pytest.skip('Download real MAPP separately; never substitute synthetic experiments')
    records, _ = import_mapp(p)
    records, _ = group_policy_records(records)
    return records


def test_group_cv_role_ids_disjoint_and_fixed(real_records):
    from dt102.policy_experiments import make_policy_folds
    folds = make_policy_folds(real_records, outer_folds=3, inner_folds=5, seed=42)
    assert folds == make_policy_folds(real_records, outer_folds=3, inner_folds=5, seed=42)
    lookup = {r['id']: r for r in real_records}
    tests = []
    for fold in folds:
        seen = set()
        for name in ['fit', 'calibration', 'threshold', 'test']:
            groups = {lookup[i]['group_id'] for i in fold[name]}
            assert not groups & seen
            seen |= groups
        tests.extend(fold['test'])
    assert len(tests) == len(set(tests)) == len(real_records)


def test_real_bundle_locks_before_test_and_rejects_overlap(real_records, tmp_path, monkeypatch):
    from dt102.policy_experiments import make_policy_folds, fit_policy_bundle, evaluate_policy_bundle
    from dt102.io import read_json
    fold = make_policy_folds(real_records, outer_folds=3, inner_folds=5, seed=42)[0]
    parts = {k: [r for r in real_records if r['id'] in ids] for k, ids in fold.items() if isinstance(ids, list)}
    config = {'corpus': 'mapp', 'labels': ['Third Party'], 'variant': 'segment', 'seed': 42,
              'C_grid': [1.0], 'tuning_folds': 2, 'costs': {'fn': 5, 'fp': 1}, 'split_seed': 42}
    fit_policy_bundle(parts['fit'], parts['calibration'], parts['threshold'], config, tmp_path / 'model')
    lock = (tmp_path / 'model/locked.json').read_bytes()
    import dt102.policy_experiments as experiments
    monkeypatch.setattr(experiments, 'fit_calibrator', lambda *a, **k: pytest.fail('evaluation must never calibrate'))
    monkeypatch.setattr(experiments, 'select_threshold', lambda *a, **k: pytest.fail('evaluation must never choose threshold'))
    first = evaluate_policy_bundle(tmp_path / 'model', parts['test'], tmp_path / 'test-a')
    changed = copy.deepcopy(parts['test'])
    for r in changed:
        r['labels'] = [] if 'Third Party' in r['labels'] else ['Third Party']
    second = evaluate_policy_bundle(tmp_path / 'model', changed, tmp_path / 'test-b')
    assert first['thresholds'] == second['thresholds']
    assert lock == (tmp_path / 'model/locked.json').read_bytes()
    with pytest.raises(ValueError, match='overlap'):
        evaluate_policy_bundle(tmp_path / 'model', parts['fit'], tmp_path / 'bad')
    with pytest.raises(FileExistsError):
        fit_policy_bundle(parts['fit'], parts['calibration'], parts['threshold'], config, tmp_path / 'model')
    with pytest.raises(FileExistsError):
        evaluate_policy_bundle(tmp_path / 'model', parts['test'], tmp_path / 'test-a')


def test_synthetic_or_scenario_cannot_enter_policy_run(tmp_path):
    from dt102.policy_experiments import run_policy_experiments
    from dt102.io import write_json
    p = tmp_path / 'data';p.mkdir()
    write_json(p / 'manifest.json', {'kind': 'synthetic smoke only'})
    write_json(p / 'records.json', [{'synthetic': True, 'priority_review': 1}])
    with pytest.raises(ValueError, match='real'):
        run_policy_experiments(p, {}, tmp_path / 'result')


def test_capacity_control_respects_budget_and_uses_only_segment(real_records):
    from dt102.policy_experiments import _features, _frame
    from sklearn.feature_extraction.text import TfidfVectorizer
    rows = _frame(real_records[:80])
    control = _features({'variant':'segment_wide', 'max_features':75})
    x = control.fit_transform(rows)
    assert x.shape[1] <= 150
    assert len(control.transformers_) == 2  # segment + automatic remainder
    changed = rows.copy()
    changed['surrounding'] = 'THIS CONTEXT MUST NOT BECOME A FEATURE'
    assert (control.transform(rows) != control.transform(changed)).nnz == 0
    assert isinstance(control.named_transformers_['segment'], TfidfVectorizer)
