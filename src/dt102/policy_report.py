"""Immutable reports of real-corpus out-of-fold predictions and paired group CIs."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.metrics import f1_score, precision_recall_curve
from .evaluation import binary_metrics
from .io import digest_bytes, fingerprint, read_json, write_json


def build_policy_eda(prepared, output):
    prepared,output=Path(prepared),Path(output)
    manifest=read_json(prepared/'manifest.json')
    if manifest.get('kind')!='real_policy_corpora' or manifest.get('synthetic_records')!=0:
        raise ValueError('EDA requires real policy corpora')
    records=read_json(prepared/'records.json')
    if fingerprint(records)!=manifest['records_sha256']:
        raise ValueError('Real record checksum mismatch')
    if output.exists():raise FileExistsError(output)
    output.mkdir(parents=True)
    statistics=[]
    for corpus in ('mapp','opp115'):
        subset=[r for r in records if r['corpus']==corpus]
        labels=next(s['labels'] for s in manifest['sources'] if s['corpus']==corpus)
        counts={label:sum(label in r['labels'] for r in subset) for label in labels}
        for label,count in counts.items():
            statistics.append({'corpus':corpus,'label':label,'positive':count,'negative':len(subset)-count,
                               'prevalence':count/len(subset),'records':len(subset),
                               'documents':len({r['document_id'] for r in subset}),'groups':len({r['group_id'] for r in subset})})
        fig,ax=plt.subplots(figsize=(9, max(3,len(labels)*.4)))
        ax.barh(labels,[counts[k] for k in labels]);ax.set(xlabel='Positive native-label segments',title=f'{corpus}: retained real-data label distribution')
        plt.tight_layout();plt.savefig(output/f'{corpus}-label-distribution.png',dpi=160);plt.close()
        y=np.array([[int(label in r['labels']) for label in labels] for r in subset])
        pd.DataFrame(y.T@y,index=labels,columns=labels).to_csv(output/f'{corpus}-label-cooccurrence.csv')
        lengths=[len(r['text'].split()) for r in subset]
        fig,ax=plt.subplots(figsize=(6,4));ax.hist(lengths,bins=40);ax.set(xlabel='Whitespace-separated words per segment',ylabel='Segments',title=f'{corpus}: original segment length')
        plt.tight_layout();plt.savefig(output/f'{corpus}-lengths.png',dpi=160);plt.close()
    pd.DataFrame(statistics).to_csv(output/'label_distribution.csv',index=False)
    write_json(output/'data_quality.json',{'sources':manifest['sources'],'group_audit':manifest['group_audit'],
               'records_sha256':manifest['records_sha256'],'synthetic_records':0,
               'remaining_uncertainty':['Corpus annotation disagreement/noise','Unreviewed corporate parent ownership','Semantic duplicates outside audit scope']})
    return {'kind':'real_policy_eda','figures':4,'records':len(records),'synthetic_records':0}


def _pf1(counts):
    tp, fp, fn = counts[...,0], counts[...,1], counts[...,2]
    denominator = 2*tp + fp + fn
    return np.divide(2*tp, denominator, out=np.zeros_like(tp,dtype=float), where=denominator>0)


def paired_group_bootstrap(a, b, samples=500, seed=42):
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape or a.ndim != 2 or a.shape[1] != 4:
        raise ValueError('Aligned group confusion matrices with tp,fp,fn,tn required')
    if len(a) < 2:
        return {'positive_f1_difference_95ci': None, 'reason': 'fewer than two independent groups'}
    weights = np.random.default_rng(seed).multinomial(len(a), np.repeat(1/len(a),len(a)), size=samples)
    ca, cb = weights @ a, weights @ b
    valid = (ca[:,0]+ca[:,2]>0) & (cb[:,0]+cb[:,2]>0)
    differences = _pf1(ca[valid]) - _pf1(cb[valid])
    return {'positive_f1_difference': float(_pf1(a.sum(axis=0))-_pf1(b.sum(axis=0))),
            'positive_f1_difference_95ci': [float(v) for v in np.percentile(differences,[2.5,97.5])] if len(differences)>1 else None,
            'samples': samples, 'valid_samples': int(valid.sum()), 'skipped_no_positive': int((~valid).sum()),
            'method': 'paired percentile group bootstrap, conditional on positive reference support; unadjusted exploratory CI',
            'refitting': False, 'bootstrap_seed': seed}


def _confusions(frame, group_order=None):
    d = frame.copy()
    d['tp'] = ((d.truth==1) & (d.prediction==1)).astype(int)
    d['fp'] = ((d.truth==0) & (d.prediction==1)).astype(int)
    d['fn'] = ((d.truth==1) & (d.prediction==0)).astype(int)
    d['tn'] = ((d.truth==0) & (d.prediction==0)).astype(int)
    sums = d.groupby('group_id',sort=True)[['tp','fp','fn','tn']].sum()
    return sums.reindex(group_order,fill_value=0).to_numpy() if group_order is not None else sums.to_numpy()


def _operating_metrics(frame, costs):
    y, p, pred = frame.truth.to_numpy(), frame.probability.to_numpy(), frame.prediction.to_numpy(dtype=int)
    result = binary_metrics(y, p, .5, costs)
    tp,fp,fn,tn = _confusions(frame).sum(axis=0)
    result.update(tp=int(tp),fp=int(fp),fn=int(fn),tn=int(tn),
                  precision=float(tp/(tp+fp)) if tp+fp else None,
                  recall=float(tp/(tp+fn)) if tp+fn else None,
                  positive_f1=float(_pf1(np.array([tp,fp,fn,tn]))) if tp+fn else None,
                  binary_macro_f1=float(f1_score(y,pred,labels=[0,1],average='macro',zero_division=0)) if len(set(y))==2 else None,
                  micro_f1=float(f1_score(y,pred,labels=[0,1],average='micro',zero_division=0)),
                  decision_cost=float(costs['fn']*fn+costs['fp']*fp),alert_fraction=float(np.mean(pred)))
    del result['macro_f1']
    return result


def build_policy_report(experiment):
    experiment = Path(experiment)
    manifest = read_json(experiment / 'manifest.json')
    if manifest.get('kind') != 'real_policy_experiment' or manifest.get('synthetic_records') != 0:
        raise ValueError('Only real policy experiments may produce a scientific report')
    if not manifest.get('completed'):
        raise ValueError('Experiment must be complete before reporting')
    output = experiment / 'report'
    if output.exists():
        raise FileExistsError('Immutable report exists; do not overwrite')
    output.mkdir()
    config = manifest['config']; splits = read_json(experiment / 'splits.json')
    input_hashes = {'manifest.json':digest_bytes((experiment/'manifest.json').read_bytes()),
                    'splits.json':digest_bytes((experiment/'splits.json').read_bytes())}
    label_results, comparisons, aggregates = [], [], []
    figures = 0
    def save(name):
        nonlocal figures
        plt.tight_layout();plt.savefig(output/name,dpi=160);plt.close();figures+=1
    with (output/'errors.csv').open('w',encoding='utf-8',newline='') as error_file:
        error_writer=csv.DictWriter(error_file,fieldnames=['corpus','variant','seed','mode','id','document_id','group_id','label','truth','probability','prediction','threshold'])
        error_writer.writeheader()
        for corpus in config['corpora']:
            primary = 'Third Party' if corpus=='mapp' else 'Third Party Sharing/Collection'
            expected_ids={rid for fold in splits[corpus] for rid in fold['test']}
            curves={}
            for seed in config['seeds']:
                primary_frames={}
                for variant in config['variants']:
                    rows=[]
                    for p in sorted(experiment.glob(f'{corpus}/fold-*/{variant}/seed-{seed}/test/predictions.json')):
                        rows.extend(read_json(p))
                        input_hashes[str(p.relative_to(experiment))]=digest_bytes(p.read_bytes())
                        metrics_path=p.with_name('metrics.json')
                        locked=p.parents[1]/'model/locked.json'
                        meta=read_json(metrics_path)
                        if digest_bytes(locked.read_bytes())!=meta['lock_sha256']:
                            raise ValueError('Model threshold lock changed after evaluation')
                        input_hashes[str(metrics_path.relative_to(experiment))]=digest_bytes(metrics_path.read_bytes())
                    d=pd.DataFrame(rows)
                    if d.empty or d.duplicated(['id','label','mode']).any():
                        raise ValueError('Incomplete/duplicate out-of-fold predictions')
                    complete_by_mode={'raw':[], 'platt':[]}
                    for (label,mode), subset in d.groupby(['label','mode'],sort=True):
                        if set(subset.id)!=expected_ids:
                            raise ValueError('OOF records differ from locked outer test IDs')
                        valid=subset.dropna(subset=['probability','prediction'])
                        coverage=len(valid)/len(subset)
                        m=_operating_metrics(valid,config['costs']) if len(valid) else {}
                        label_results.append({'corpus':corpus,'variant':variant,'seed':seed,'label':label,'mode':mode,
                                              'total_n':len(subset),'evaluated_n':len(valid),'coverage':coverage,
                                              'status':'complete' if coverage==1 else 'partial_development_support',
                                              **{k:v for k,v in m.items() if k!='undefined'}})
                        if coverage==1:
                            complete_by_mode[mode].append(valid)
                        if label==primary:
                            primary_frames[(variant,mode)]=valid
                            if seed==config['seeds'][0]:
                                curves[(variant,mode)]=valid
                        wrong=valid[valid.truth!=valid.prediction]
                        for r in wrong.to_dict('records'):
                            error_writer.writerow({key:value for key,value in {'corpus':corpus,'variant':variant,'seed':seed,**r}.items() if key in error_writer.fieldnames})
                    for mode, frames in complete_by_mode.items():
                        if not frames:
                            continue
                        f=pd.concat(frames)
                        counts=_confusions(f).sum(axis=0)
                        per_label=[_operating_metrics(v,config['costs']) for v in frames]
                        aggregates.append({'corpus':corpus,'variant':variant,'seed':seed,'mode':mode,
                                           'complete_labels':len(frames),'native_labels':len(d.label.unique()),
                                           'native_macro_f1_on_complete_labels':float(np.mean([r['positive_f1'] for r in per_label if r['positive_f1'] is not None])),
                                           'native_micro_f1_on_complete_labels':float(_pf1(counts)),
                                           'mean_brier_complete_labels':float(np.mean([r['brier'] for r in per_label]))})
                for a,b,am,bm,name in [('context','segment','platt','platt','context_vs_segment'),
                                       ('segment','prior','platt','platt','segment_vs_prior'),
                                       ('context','context','platt','raw','calibration_context')]:
                    if (a,am) not in primary_frames or (b,bm) not in primary_frames:
                        continue
                    left=primary_frames[(a,am)].set_index('id');right=primary_frames[(b,bm)].set_index('id')
                    common=left.index.intersection(right.index)
                    left,right=left.loc[common],right.loc[common]
                    if not len(common):
                        continue
                    if not np.array_equal(left.truth.to_numpy(),right.truth.to_numpy()):
                        raise ValueError('Paired comparisons have inconsistent reference labels')
                    groups=sorted(set(left.group_id)|set(right.group_id))
                    ci=paired_group_bootstrap(_confusions(left,groups),_confusions(right,groups),seed=42)
                    comparisons.append({'corpus':corpus,'seed':seed,'label':primary,'comparison':name,'matched_n':len(common),
                                        'coverage':len(common)/len(expected_ids),**ci,
                                        'brier_difference':float(np.mean((left.probability-left.truth)**2)-np.mean((right.probability-right.truth)**2))})
            fig,ax=plt.subplots(figsize=(6,4))
            for (variant,mode),f in curves.items():
                if mode!='platt' or f.empty:continue
                precision,recall,_=precision_recall_curve(f.truth,f.probability)
                ax.plot(recall,precision,label=variant)
            ax.set(xlabel='Recall',ylabel='Precision',title=f'{corpus}: native {primary}\nReal data, out-of-fold, seed {config["seeds"][0]}');ax.legend()
            save(f'{corpus}-pr.png')
            fig,ax=plt.subplots(figsize=(6,4));ax.plot([0,1],[0,1],'k--',label='ideal')
            for (variant,mode),f in curves.items():
                if mode!='platt' or f.empty:continue
                truth,prob=calibration_curve(f.truth,f.probability,n_bins=8,strategy='quantile')
                ax.plot(prob,truth,'o-',label=variant)
            ax.set(xlabel='Predicted probability',ylabel='Observed native-label rate',title=f'{corpus}: OOF calibration, real policy text');ax.legend()
            save(f'{corpus}-calibration.png')
    labels=pd.DataFrame(label_results);labels.to_csv(output/'oof_by_label.csv',index=False)
    aggregate=pd.DataFrame(aggregates);aggregate.to_csv(output/'oof_native_aggregate.csv',index=False)
    pd.DataFrame(comparisons).to_csv(output/'paired_primary_comparisons.csv',index=False)
    stats=aggregate.groupby(['corpus','variant','mode']).agg(
        macro_f1_mean=('native_macro_f1_on_complete_labels','mean'), macro_f1_seed_std=('native_macro_f1_on_complete_labels','std'),
        micro_f1_mean=('native_micro_f1_on_complete_labels','mean'),brier_mean=('mean_brier_complete_labels','mean'),
        min_complete_labels=('complete_labels','min'),native_labels=('native_labels','max'))
    stats.to_csv(output/'aggregate_mean_std.csv')
    primary_rows=labels[((labels.corpus=='mapp')&(labels.label=='Third Party'))|((labels.corpus=='opp115')&(labels.label=='Third Party Sharing/Collection'))]
    primary_rows.to_csv(output/'primary_label_all_seeds.csv',index=False)
    resources=pd.read_csv(experiment/'fold_metrics.csv')
    resources[['corpus','fold','variant','seed','training_seconds','rss_bytes']].drop_duplicates(
        ['corpus','fold','variant','seed']).to_csv(output/'run_resources.csv',index=False)
    for corpus in config['corpora']:
        subset=primary_rows[(primary_rows.corpus==corpus)&(primary_rows['mode']=='platt')]
        values=subset.groupby('variant').positive_f1.agg(['mean','std'])
        fig,ax=plt.subplots(figsize=(6,4));ax.bar(values.index,values['mean'],yerr=values['std'].fillna(0),capsize=5)
        ax.set(ylabel='Positive-class F1 (mean ± seed std)',title=f'{corpus}: real-data primary label')
        save(f'{corpus}-ablation.png')
    note='''# Real policy experiment report

Only published MAPP English and OPP-115 annotations are used. No generated scenario, translated augmentation or smoke fixture is included. These historical corpora measure practice-label detection, not harm, breach incidence, deployment effectiveness or WFH worker sentiment.

Protocol: 5 outer source-group folds; within each outer-train, five development folds allocate 3 to model fitting/tuning, 1 to Platt fitting, 1 to cost-threshold selection. C tuning uses separate group CV inside the fit partition. Seeds are repeated training settings, not independent samples or datasets. All variants use the same outer/development groups. Original corpus splits are preserved as metadata but this protocol differs from published benchmark splits, so scores cannot be directly compared with paper leaderboard numbers.

Each model/label has separate raw and calibrated operating points locked before outer test. Rare labels without both classes in development are explicitly unavailable; oof_by_label.csv reports coverage. Aggregate metrics include only fully covered labels and disclose the number versus native label count. They are not an all-label paper benchmark when coverage is incomplete. Binary macro-F1 by label differs from multilabel macro positive-class F1 in the native aggregate table.

Neighbor context is original text from the same held-out policy, not another policy's annotation or inferred device configuration. Grouping uses source host/URL and document similarity; corporate parent ownership and all semantic paraphrases are not independently verified. Documents sharing source groups stay together. Exact repeated segment targets across groups were excluded without looking at labels. Future cross-corpus transfer needs a separately validated taxonomy crosswalk and overlap audit.

OOF predictions give one held-out prediction per segment/model/seed. Paired CIs resample source groups with frozen predictions; no test refitting, calibration or threshold search. Primary-label comparisons are exploratory, unadjusted percentile intervals conditional on positive support; no confirmatory p-value or population harm claim is made. Bootstrap does not capture full training/data-collection uncertainty.

errors.csv includes all evaluated errors with IDs and provenance, not selected examples. Runtime and RSS after training are in fold_metrics.csv; RSS is not peak memory. Full-text raw/processed data and model artifacts stay local under the original corpus terms. PIA is a separate descriptive evidence case study, not a new labeled benchmark. Expert mapping/control effectiveness, residual risk and usability are not evaluated. Corporate-parent generalization and encoder comparisons are outside the demonstrated results.
'''
    (output/'README.md').write_text(note,encoding='utf-8')
    result={'kind':'real_policy_report','synthetic_records':0,'figures':figures,'label_metric_rows':len(labels),
            'report_source_sha256':digest_bytes(Path(__file__).read_bytes()),
            'experiment_manifest_sha256':input_hashes['manifest.json'],'input_artifact_hashes':input_hashes,
            'complete_label_aggregate_rows':len(aggregate),'paired_primary_comparisons':len(comparisons)}
    write_json(output/'report_manifest.json',result)
    return result
