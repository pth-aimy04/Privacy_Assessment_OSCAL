"""Exploratory follow-up audit from frozen real-data predictions; no plots or tuning."""
from pathlib import Path
import numpy as np
import pandas as pd
from .io import read_json, write_json, digest_bytes, fingerprint
from .policy_report import _operating_metrics, _confusions, _pf1, paired_group_bootstrap


def _read_oof(run, corpus, variant, seed, splits, hashes):
    rows=[]
    for fold in splits[corpus]:
        root=run/corpus/f"fold-{fold['outer_fold']}"/variant/f'seed-{seed}'
        lock_path=root/'model/locked.json';test=root/'test/metrics.json'
        meta=read_json(test);lock=read_json(lock_path)
        if digest_bytes(lock_path.read_bytes())!=meta['lock_sha256']:
            raise ValueError('Threshold lock differs from evaluated lock')
        if digest_bytes((root/'model/model.joblib').read_bytes())!=lock['artifact_sha256']:
            raise ValueError('Model artifact checksum mismatch')
        p=root/'test/predictions.json'
        entries=read_json(p)
        if {r['id'] for r in entries}!=set(fold['test']):
            raise ValueError('Prediction IDs differ from locked test split')
        for label in lock['labels']:
            head=next(h for h in lock['heads'] if h['label']==label)
            for mode,key in [('raw','raw_operating_point'),('platt','calibrated_operating_point')]:
                expected=head[key]['threshold'] if head[key] else None
                subset=[r for r in entries if r['label']==label and r['mode']==mode]
                if len(subset)!=len(fold['test']) or any(r['threshold']!=expected for r in subset):
                    raise ValueError('Incomplete predictions or operating threshold drift')
                for r in subset:
                    if r['prediction'] is not None and r['prediction']!=int(r['probability']>=expected):
                        raise ValueError('Prediction does not use locked operating point')
        hashes[str(p)]=digest_bytes(p.read_bytes());hashes[str(lock_path)]=digest_bytes(lock_path.read_bytes())
        rows.extend(entries)
    d=pd.DataFrame(rows)
    if d.duplicated(['id','label','mode']).any():raise ValueError('Duplicated OOF predictions')
    return d


def audit_policy_followup(reference, followup, output):
    reference,followup,output=map(Path,(reference,followup,output))
    if output.exists():raise FileExistsError(output)
    manifests=[read_json(p/'manifest.json') for p in (reference,followup)]
    for m in manifests:
        if m.get('kind')!='real_policy_experiment' or m.get('synthetic_records')!=0 or not m.get('completed'):
            raise ValueError('Completed real experiments required')
    a,b=manifests
    if a['records_sha256']!=b['records_sha256'] or a['splits_sha256']!=b['splits_sha256']:
        raise ValueError('Follow-up and reference must have identical records/splits')
    for key in ('corpora','seeds','C_grid','costs','outer_folds','inner_folds','tuning_folds','split_seed','max_features'):
        if a['config'][key]!=b['config'][key]:raise ValueError(f'Unmatched comparison setting: {key}')
    splits=read_json(reference/'splits.json')
    if fingerprint(splits)!=a['splits_sha256'] or read_json(followup/'splits.json')!=splits:
        raise ValueError('Split checksum mismatch')
    hashes={};metrics=[];comparisons=[];costs=[];groups=[];errors=[];features=[]
    for corpus in a['config']['corpora']:
        primary='Third Party' if corpus=='mapp' else 'Third Party Sharing/Collection'
        for seed in a['config']['seeds']:
            primary_frames={}
            for run,m in zip((reference,followup),manifests):
                for variant in m['config']['variants']:
                    d=_read_oof(run,corpus,variant,seed,splits,hashes)
                    for mode in ('raw','platt'):
                        subset=d[d['mode']==mode]
                        frames=[]
                        for label,f in subset.groupby('label'):
                            valid=f.dropna(subset=['probability','prediction'])
                            if len(valid)!=len(f):
                                metrics.append({'corpus':corpus,'seed':seed,'variant':variant,'mode':mode,'label':label,
                                                'coverage':len(valid)/len(f),'status':'incomplete'})
                                continue
                            mm=_operating_metrics(valid,a['config']['costs'])
                            metrics.append({'corpus':corpus,'seed':seed,'variant':variant,'mode':mode,'label':label,
                                            'coverage':1.0,'status':'complete',**mm})
                            frames.append(valid)
                            if label==primary:
                                primary_frames[(variant,mode)]=valid.set_index('id').sort_index()
                                if seed==42 and mode=='platt':
                                    for gid,g in valid.groupby('group_id'):
                                        pos=int(g.truth.sum());neg=len(g)-pos
                                        if pos>=2 and neg>=2:
                                            measure=_operating_metrics(g,a['config']['costs'])
                                            groups.append({'corpus':corpus,'variant':variant,'group_id':gid,'n':len(g),
                                                'positive':pos,'positive_f1':measure['positive_f1'],'brier':measure['brier']})
                                    for category,mask in [('FP',(valid.truth==0)&(valid.prediction==1)),('FN',(valid.truth==1)&(valid.prediction==0))]:
                                        candidates=valid[mask].sort_values('id')
                                        selected=candidates.sample(n=min(10,len(candidates)),random_state=42)
                                        for row in selected.to_dict('records'):
                                            errors.append({'corpus':corpus,'variant':variant,'error_type':category,
                                                **{k:row[k] for k in ('id','document_id','group_id','label','truth','prediction','probability','threshold')},
                                                'cause_review':None})
                        if not frames:continue
                        joined=pd.concat(frames);counts=_confusions(joined).sum(axis=0)
                        metrics.append({'corpus':corpus,'seed':seed,'variant':variant,'mode':mode,'label':'__native_aggregate__',
                            'complete_labels':len(frames),'native_labels':int(subset.label.nunique()),
                            'macro_positive_f1':float(np.mean([_operating_metrics(f,a['config']['costs'])['positive_f1'] for f in frames])),
                            'micro_f1':float(_pf1(counts)), 'brier':float(np.mean([_operating_metrics(f,a['config']['costs'])['brier'] for f in frames]))})
                        for fncost in (1,2,5,10):
                            y=joined.truth.to_numpy();pred=joined.prediction.to_numpy()
                            fixed=joined.probability.to_numpy()>=.5
                            cost=lambda z:int(fncost*np.sum((y==1)&(z==0))+np.sum((y==0)&(z==1)))
                            costs.append({'corpus':corpus,'seed':seed,'variant':variant,'mode':mode,'fn_cost':fncost,'fp_cost':1,
                                'cost_locked_original_rstar':cost(pred),'cost_fixed_05':cost(fixed),'evaluated_label_decisions':len(y),
                                'threshold_policy':'Original FN5:FP1 validation rstar reused unchanged; no sensitivity retuning'})
                    for p in sorted((run/corpus).glob(f'fold-*/{variant}/seed-{seed}/model/locked.json')):
                        lock=read_json(p)
                        features.append({'corpus':corpus,'variant':variant,'seed':seed,'fold':p.parents[3].name,
                            'maximum_features':lock.get('feature_budget',1 if variant=='prior' else 12000*(2 if variant=='context' else 1)),
                            'actual_features':lock.get('actual_feature_count'),
                            'actual_features_status':'logged' if 'actual_feature_count' in lock else 'not_logged_in_v1_lock',
                            'training_seconds':lock['training_seconds'],'rss_after_training_bytes':lock['rss_after_training_bytes']})
            for left,right in [('segment_wide','segment'),('segment_wide','context')]:
                x,y=primary_frames[(left,'platt')],primary_frames[(right,'platt')]
                if not x.index.equals(y.index) or not np.array_equal(x.truth,y.truth):
                    raise ValueError('Non-aligned paired labels')
                order=sorted(set(x.group_id)|set(y.group_id))
                comparisons.append({'corpus':corpus,'seed':seed,'label':primary,'comparison':f'{left}_vs_{right}',
                    **paired_group_bootstrap(_confusions(x,order),_confusions(y,order)),
                    'brier_difference':float(np.mean((x.probability-x.truth)**2)-np.mean((y.probability-y.truth)**2))})
    result={'kind':'exploratory_real_policy_followup_audit','synthetic_records':0,
        'reference_run':reference.name,'followup_run':followup.name,'records_sha256':a['records_sha256'],
        'splits_sha256':a['splits_sha256'],'metrics':metrics,'primary_paired_comparisons':comparisons,
        'frozen_threshold_cost_sensitivity':costs,'source_group_diagnostics_seed42':groups,
        'feature_and_resource_audit':features,'error_review_queue':errors,'input_sha256':hashes,
        'limitations':['Follow-up designed after inspecting v1; exploratory, not confirmation on new data',
            'Equal maximum vocabulary budgets do not guarantee equal learned dimensions or equal semantic capacity',
            'Group diagnostics are source slices, not demographic fairness',
            'Costs are assumptions, not measured organizational losses',
            'RSS after fit is not peak RAM; source group bootstrap does not refit models',
            'Error causes are not inferred from FP/FN; independent text review is pending',
            'No encoder baseline, validated cross-corpus taxonomy transfer or corporate-parent ownership audit']}
    write_json(output,result)
    return {'status':'exploratory_followup_audited','metrics':len(metrics),'paired_comparisons':len(comparisons),'error_review_items':len(errors)}
