"""Nested group experiments on native, real policy labels only."""
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import shutil
import time
import joblib
import numpy as np
import pandas as pd
import psutil
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.model_selection import StratifiedGroupKFold
from .calibration import apply_calibrator, fit_calibrator, select_threshold
from .evaluation import binary_metrics
from .io import digest_bytes, fingerprint, read_json, write_json
from .policy_data import MAPP_LABELS, OPP_LABELS, SOURCES, validate_policy_records


def _require_real(records, corpus=None):
    errors = validate_policy_records(records)
    if errors:
        raise ValueError(f'Real policy data required: {errors[:3]}')
    for r in records:
        if r['archive_sha256'] != SOURCES[r['corpus']]['sha256']:
            raise ValueError('Unpinned published archive provenance')
        if corpus is not None and r['corpus'] != corpus:
            raise ValueError('Do not pool different native taxonomies')
        if not r.get('group_id'):
            raise ValueError('Prepared provenance group_id required')


def _disjoint(parts):
    seen = {key: set() for key in ('id', 'document_id', 'group_id', 'provider_host', 'text_sha256')}
    for name, rows in parts.items():
        for key, previous in seen.items():
            values = {r[key] for r in rows}
            if values & previous:
                raise ValueError(f'{key} overlap in {name}')
            previous.update(values)


def _splitter(records, n, seed):
    groups = [r['group_id'] for r in records]
    if len(set(groups)) < n:
        raise ValueError(f'Insufficient independent groups for {n} folds')
    corpus = records[0]['corpus']
    primary = 'Third Party' if corpus == 'mapp' else 'Third Party Sharing/Collection'
    y = np.array([int(primary in r['labels']) for r in records])
    return list(StratifiedGroupKFold(n_splits=n, shuffle=True, random_state=seed).split(np.zeros(len(y)), y, groups))


def make_policy_folds(records, outer_folds=5, inner_folds=5, seed=42):
    _require_real(records, records[0]['corpus'])
    if inner_folds != 5:
        raise ValueError('Reviewed inner protocol is five folds: 3 fit, 1 calibration, 1 threshold')
    folds = []
    for outer, (development_indices, test_indices) in enumerate(_splitter(records, outer_folds, seed)):
        development = [records[i] for i in development_indices]
        roles = {'fit': [], 'calibration': [], 'threshold': [], 'test': [records[i]['id'] for i in test_indices]}
        for inner, (_, indices) in enumerate(_splitter(development, inner_folds, seed)):
            role = 'fit' if inner < 3 else ('calibration' if inner == 3 else 'threshold')
            roles[role].extend(development[i]['id'] for i in indices)
        for role in roles:
            roles[role].sort()
        lookup = {r['id']: r for r in records}
        _disjoint({name: [lookup[i] for i in ids] for name, ids in roles.items()})
        folds.append({'outer_fold': outer, **roles})
    return folds


def _frame(records):
    # Exactly observed source text; labels, annotation rationale, source score and IDs are excluded.
    return pd.DataFrame({'segment': [r['text'] for r in records],
                         'surrounding': [r.get('previous_text', '') + ' ' + r.get('next_text', '') for r in records]})


def _features(config):
    opts = dict(ngram_range=(1, 2), sublinear_tf=True, max_features=config.get('max_features', 12000))
    if config['variant'] == 'segment_wide':
        opts['max_features'] *= 2
    transforms = [('segment', TfidfVectorizer(**opts), 'segment')]
    if config['variant'] == 'context':
        transforms.append(('surrounding', TfidfVectorizer(**opts), 'surrounding'))
    return ColumnTransformer(transforms)


def _fit_classifier(x, y, c, config):
    if config['variant'] == 'prior' or len(set(y)) < 2:
        return DummyClassifier(strategy='prior').fit(x, y)
    return LogisticRegression(C=c, max_iter=2000, solver='liblinear', random_state=config['seed']).fit(x, y)


def _probability(classifier, x):
    if 1 not in classifier.classes_:
        return np.zeros(x.shape[0])
    return classifier.predict_proba(x)[:, list(classifier.classes_).index(1)]


def _keys(records):
    return {key: sorted({r[key] for r in records}) for key in ('id', 'document_id', 'group_id', 'provider_host', 'text_sha256')}


def fit_policy_bundle(fit_records, calibration_records, threshold_records, config, output):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    config = {'max_features': 12000, 'split_seed': 42, 'tuning_folds': 3, **config}
    corpus = config['corpus']
    for part in (fit_records, calibration_records, threshold_records):
        _require_real(part, corpus)
    _disjoint({'fit': fit_records, 'calibration': calibration_records, 'threshold': threshold_records})
    if config['variant'] not in ('prior', 'segment', 'context', 'segment_wide'):
        raise ValueError('Unregistered native model variant')
    native = MAPP_LABELS if corpus == 'mapp' else OPP_LABELS
    if not config['labels'] or any(label not in native for label in config['labels']):
        raise ValueError('Only native labels allowed')
    candidates = config['C_grid']
    if not candidates or len(candidates) > 3 or any(c <= 0 for c in candidates):
        raise ValueError('C_grid must have 1–3 positive values')
    started = time.perf_counter()
    labels = config['labels']
    y = np.array([[int(label in r['labels']) for label in labels] for r in fit_records])
    tune_scores = {str(c): [[] for _ in labels] for c in candidates}
    if config['variant'] != 'prior' and len(candidates) > 1:
        # Fit a new vocabulary on each tuning-training fold, not the whole outer fit partition.
        for train_idx, valid_idx in _splitter(fit_records, config['tuning_folds'], config['split_seed']):
            tuning_train = [fit_records[i] for i in train_idx]
            tuning_valid = [fit_records[i] for i in valid_idx]
            transform = _features(config)
            x_t = transform.fit_transform(_frame(tuning_train))
            x_v = transform.transform(_frame(tuning_valid))
            for c in candidates:
                for j in range(len(labels)):
                    classifier = _fit_classifier(x_t, y[train_idx, j], c, config)
                    p = _probability(classifier, x_v)
                    tune_scores[str(c)][j].append(float(log_loss(y[valid_idx, j], np.c_[1-p, p], labels=[0,1])))
    chosen = [min(candidates, key=lambda c: np.mean(tune_scores[str(c)][j]) if tune_scores[str(c)][j] else 0.) for j in range(len(labels))]
    transform = None if config['variant'] == 'prior' else _features(config)
    x_fit = np.zeros((len(fit_records), 1)) if transform is None else transform.fit_transform(_frame(fit_records))
    x_cal = np.zeros((len(calibration_records), 1)) if transform is None else transform.transform(_frame(calibration_records))
    x_thr = np.zeros((len(threshold_records), 1)) if transform is None else transform.transform(_frame(threshold_records))
    classifiers, calibrators, heads = [], [], []
    for j, label in enumerate(labels):
        classifier = _fit_classifier(x_fit, y[:,j], chosen[j], config)
        classifiers.append(classifier)
        raw_cal, raw_thr = _probability(classifier, x_cal), _probability(classifier, x_thr)
        yc = [int(label in r['labels']) for r in calibration_records]
        yt = [int(label in r['labels']) for r in threshold_records]
        calibrator = fit_calibrator(yc, raw_cal, 'platt') if set(yc) == {0,1} else None
        calibrated_ok = set(yc) == {0,1} and set(yt) == {0,1}
        raw_threshold = select_threshold(yt, raw_thr, config['costs']) if set(yt) == {0,1} else None
        calibrated_threshold = select_threshold(yt, apply_calibrator(calibrator, raw_thr), config['costs']) if calibrated_ok else None
        calibrators.append(calibrator)
        heads.append({'label': label, 'selected_C': chosen[j], 'fit_support': int(np.sum(y[:,j])),
                      'calibration_support': {'positive': int(sum(yc)), 'negative': int(len(yc)-sum(yc))},
                      'threshold_support': {'positive': int(sum(yt)), 'negative': int(len(yt)-sum(yt))},
                      'calibration_status': 'available' if calibrated_ok else 'insufficient_development_class_support',
                      'raw_operating_point': raw_threshold, 'calibrated_operating_point': calibrated_threshold})
    output.mkdir(parents=True)
    joblib.dump({'transform': transform, 'classifiers': classifiers, 'calibrators': calibrators}, output / 'model.joblib')
    metadata = {'kind': 'locked_real_policy_bundle', 'config': config, 'labels': labels, 'heads': heads,
                'actual_feature_count': int(x_fit.shape[1]),
                'feature_budget': 1 if transform is None else config['max_features'] * (2 if config['variant'] in ('context', 'segment_wide') else 1),
                'development_hashes': {'fit': fingerprint(fit_records), 'calibration': fingerprint(calibration_records), 'threshold': fingerprint(threshold_records)},
                'development_keys': _keys(fit_records + calibration_records + threshold_records),
                'tuning_mean_log_loss': {c: [float(np.mean(v)) if v else None for v in values] for c, values in tune_scores.items()},
                'artifact_sha256': digest_bytes((output / 'model.joblib').read_bytes()),
                'training_seconds': time.perf_counter()-started, 'rss_after_training_bytes': psutil.Process().memory_info().rss,
                'python': platform.python_version(), 'interpretation': 'Native practice-label probability; not harm, risk or legal compliance'}
    # This lock is written before evaluation sees any test labels. It refuses relocking/overwrite.
    write_json(output / 'locked.json', metadata)
    return metadata


def evaluate_policy_bundle(bundle, test_records, output):
    bundle, output = Path(bundle), Path(output)
    if output.exists():
        raise FileExistsError(output)
    lock = read_json(bundle / 'locked.json')
    if lock.get('kind') != 'locked_real_policy_bundle':
        raise ValueError('Only locked real-policy bundles allowed')
    _require_real(test_records, lock['config']['corpus'])
    for key, previous in lock['development_keys'].items():
        if set(previous) & {r[key] for r in test_records}:
            raise ValueError(f'{key} test/development overlap')
    if digest_bytes((bundle / 'model.joblib').read_bytes()) != lock['artifact_sha256']:
        raise ValueError('Locked model checksum mismatch')
    artifact = joblib.load(bundle / 'model.joblib')
    started = time.perf_counter()
    x = np.zeros((len(test_records),1)) if artifact['transform'] is None else artifact['transform'].transform(_frame(test_records))
    predictions, metrics, thresholds = [], [], {}
    for j, label in enumerate(lock['labels']):
        head = lock['heads'][j]
        raw = _probability(artifact['classifiers'][j], x)
        calibrated = apply_calibrator(artifact['calibrators'][j], raw)
        y = [int(label in r['labels']) for r in test_records]
        thresholds[label] = {key: head[key] for key in ('raw_operating_point', 'calibrated_operating_point')}
        for mode, p, point in (('raw', raw, head['raw_operating_point']), ('platt', calibrated, head['calibrated_operating_point'])):
            available = point is not None
            measurement = binary_metrics(y, p, point['threshold'], lock['config']['costs']) if available else None
            metrics.append({'label': label, 'mode': mode, 'status': 'available' if available else 'insufficient_development_class_support',
                            'threshold': point['threshold'] if available else None,
                            'metrics': measurement, 'fixed_05': binary_metrics(y, p, .5, lock['config']['costs']) if available else None})
            for r, truth, probability in zip(test_records, y, p):
                predictions.append({'id': r['id'], 'document_id': r['document_id'], 'provider_host': r['provider_host'],
                                    'group_id': r['group_id'], 'label': label, 'truth': truth, 'mode': mode,
                                    'probability': float(probability) if available else None,
                                    'prediction': int(probability >= point['threshold']) if available else None,
                                    'threshold': point['threshold'] if available else None})
    result = {'kind': 'real_policy_test', 'thresholds': thresholds, 'heads': metrics,
              'lock_sha256': digest_bytes((bundle / 'locked.json').read_bytes()), 'test_sha256': fingerprint(test_records),
              'test_records': len(test_records), 'inference_seconds': time.perf_counter()-started,
              'claim': 'Held-out source-group native-label evaluation; no simulated data'}
    output.mkdir(parents=True)
    write_json(output / 'predictions.json', predictions)
    write_json(output / 'metrics.json', result)
    return result


def run_policy_experiments(prepared, config, output):
    from .research_scope import load_research_scope
    scope=load_research_scope()
    prepared, output = Path(prepared), Path(output)
    if output.exists():
        raise FileExistsError(output)
    source_manifest = read_json(prepared / 'manifest.json')
    if source_manifest.get('kind') != 'real_policy_corpora' or source_manifest.get('synthetic_records') != 0:
        raise ValueError('Prepared real policy corpora required; no smoke fallback')
    records = read_json(prepared / 'records.json')
    if fingerprint(records) != source_manifest['records_sha256']:
        raise ValueError('Prepared real data checksum mismatch')
    _require_real(records)
    corpora = config.get('corpora', ['mapp', 'opp115'])
    if not corpora or any(c not in ('mapp','opp115') for c in corpora):
        raise ValueError('Only registered native corpora allowed')
    if set(config['variants']) - {'prior', 'segment', 'context', 'segment_wide'}:
        raise ValueError('Unknown variant')
    # Complete all role planning and configuration locking before starting the test matrix.
    splits = {c: make_policy_folds([r for r in records if r['corpus']==c], config['outer_folds'], config['inner_folds'], config['split_seed']) for c in corpora}
    output.mkdir(parents=True)
    manifest = {'kind': 'real_policy_experiment', 'completed': False, 'synthetic_records': 0, 'config': config,
                'config_sha256': fingerprint(config), 'prepared_manifest_sha256': digest_bytes((prepared / 'manifest.json').read_bytes()),
                'records_sha256': source_manifest['records_sha256'], 'sources': source_manifest['sources'],
                'group_audit': source_manifest['group_audit'], 'splits_sha256': fingerprint(splits),
                'created_utc': datetime.now(timezone.utc).isoformat(), 'group_claim': 'source host/document, not audited corporate parent',
                'research_scope_version':scope['version'], 'research_scope_sha256':fingerprint(scope),
                'pia_role':'Descriptive case study only; no new labels or supervised PIA risk target',
                'not_evaluated':scope['pia']['not_evaluated'],
                'limitations':['Unseen corporate-parent ownership not audited','No encoder comparison']}
    write_json(output / 'manifest.json', manifest); write_json(output / 'splits.json', splits)
    # Capture the executing sources for every new run, rather than relying on a manual handoff.
    root = Path(__file__).resolve().parents[2]
    code_files = sorted((root/'src/dt102').glob('*.py')) + sorted((root/'scripts').glob('*.py'))
    hashes = {}
    scope_source=root/'configs/research_scope.json'
    scope_target=output/'code_snapshot/configs/research_scope.json'
    scope_target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(scope_source,scope_target)
    hashes['configs/research_scope.json']=digest_bytes(scope_source.read_bytes())
    for source in code_files:
        relative = source.relative_to(root)
        target = output/'code_snapshot'/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        hashes[relative.as_posix()] = digest_bytes(source.read_bytes())
    import importlib.metadata
    write_json(output/'environment.json', {'captured_utc': datetime.now(timezone.utc).isoformat(),
        'python': platform.python_version(), 'platform': platform.platform(), 'code_sha256': hashes,
        'dependency_lock_sha256': digest_bytes((root/'requirements.lock.txt').read_bytes()),
        'packages': {name: importlib.metadata.version(name) for name in
                     ('numpy','scipy','scikit-learn','pandas','joblib','psutil')},
        'cpu_logical': psutil.cpu_count(), 'physical_memory_bytes': psutil.virtual_memory().total})
    index = {r['id']: r for r in records}; rows = []
    with (output / 'events.jsonl').open('w', encoding='utf-8') as log:
        for corpus in corpora:
            labels = MAPP_LABELS if corpus=='mapp' else OPP_LABELS
            for fold in splits[corpus]:
                parts = {role: [index[i] for i in fold[role]] for role in ('fit','calibration','threshold','test')}
                for variant in config['variants']:
                    for seed in config['seeds']:
                        location = output / corpus / f"fold-{fold['outer_fold']}" / variant / f'seed-{seed}'
                        settings = {**config, 'corpus': corpus, 'labels': labels, 'variant': variant, 'seed': seed}
                        meta = fit_policy_bundle(parts['fit'], parts['calibration'], parts['threshold'], settings, location / 'model')
                        result = evaluate_policy_bundle(location / 'model', parts['test'], location / 'test')
                        for head in result['heads']:
                            m = head['metrics'] or {}
                            tp,fp,fn = m.get('tp',0),m.get('fp',0),m.get('fn',0)
                            rows.append({'corpus': corpus, 'fold': fold['outer_fold'], 'variant': variant, 'seed': seed,
                                         'label': head['label'], 'mode': head['mode'], 'status': head['status'], 'threshold': head['threshold'],
                                         **{k:v for k,v in m.items() if k!='undefined'},
                                         'positive_f1': 2*tp/(2*tp+fp+fn) if m and tp+fn>0 else None,
                                         'fixed_05_cost': (head['fixed_05'] or {}).get('decision_cost'),
                                         'training_seconds': meta['training_seconds'], 'rss_bytes': meta['rss_after_training_bytes']})
                        event={'corpus':corpus,'fold':fold['outer_fold'],'variant':variant,'seed':seed,'event':'locked_and_evaluated'}
                        log.write(json.dumps(event)+'\n');log.flush()
                        print(json.dumps(event), flush=True)
    pd.DataFrame(rows).to_csv(output / 'fold_metrics.csv', index=False)
    manifest['completed'] = True;write_json(output / 'manifest.json', manifest)
    return manifest
