"""Independently reconcile presentation numbers with frozen real predictions.

This computes metrics from existing predictions. It never fits a model, chooses
an operating threshold, changes labels, or creates scientific observations.
"""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss
from dt102.io import read_json,digest_bytes,fingerprint,write_json


def verify_pack(pack, prepared, reference, followup):
    pack,prepared,reference,followup=map(Path,(pack,prepared,reference,followup))
    manifest=read_json(pack/'manifest.json')
    if manifest.get('kind')!='real_research_presentation_pack' or manifest.get('synthetic_experimental_records')!=0:
        raise ValueError('Only real scientific packs may be verified')
    for relative,h in manifest['artifact_sha256'].items():
        if digest_bytes((pack/relative).read_bytes())!=h:raise ValueError('Presentation artifact checksum mismatch: '+relative)
    for filename,h in manifest['input_sha256'].items():
        if digest_bytes(Path(filename).read_bytes())!=h:raise ValueError('Frozen input changed: '+filename)
    pm=read_json(prepared/'manifest.json');records=read_json(prepared/'records.json')
    if fingerprint(records)!=pm['records_sha256']:raise ValueError('Prepared source checksum mismatch')
    lookup={r['id']:r for r in records}
    label_rows=pd.read_csv(pack/'tables/T03-label-metrics.csv')
    aggregates=pd.read_csv(pack/'tables/T04-native-aggregate.csv')
    resources=pd.read_csv(pack/'tables/T10-runtime-and-features.csv')
    costs=pd.read_csv(pack/'tables/T08-cost-sensitivity.csv')
    checked_rows=0;prediction_decisions=0;bundles=0
    def same(a,b,name):
        if a is None or b is None:
            if a is not None or b is not None:raise ValueError('Missing metric mismatch: '+name)
        elif not np.isclose(float(a),float(b),rtol=1e-10,atol=1e-10):raise ValueError('Numeric mismatch: '+name)
    for corpus in ('mapp','opp115'):
        for variant in ('prior','segment','context','segment_wide'):
            run=followup if variant=='segment_wide' else reference
            for seed in (42,43,44):
                rows=[]
                for p in sorted(run.glob(f'{corpus}/fold-*/{variant}/seed-{seed}/test/predictions.json')):
                    lock=read_json(p.parents[1]/'model/locked.json')
                    if digest_bytes((p.parents[1]/'model/model.joblib').read_bytes())!=lock['artifact_sha256']:
                        raise ValueError('Locked model changed')
                    r=resources[(resources.corpus==corpus)&(resources.variant==variant)&(resources.seed==seed)&(resources['fold']==p.parents[3].name)]
                    if len(r)!=1:raise ValueError('Resource row missing or duplicated')
                    same(r.iloc[0].training_seconds,lock['training_seconds'],'training seconds')
                    same(r.iloc[0].rss_after_training_bytes,lock['rss_after_training_bytes'],'RSS after training')
                    rows.extend(read_json(p));bundles+=1
                d=pd.DataFrame(rows)
                if d.duplicated(['id','label','mode']).any():raise ValueError('OOF prediction duplication')
                for mode in ('raw','platt'):
                    f=d[d['mode']==mode];total_tp=total_fp=total_fn=0;f1s=[];briers=[]
                    for label,g in f.groupby('label'):
                        if set(g.id)!={r['id'] for r in records if r['corpus']==corpus}:raise ValueError('Incomplete OOF coverage')
                        expected=np.array([int(label in lookup[rid]['labels']) for rid in g.id])
                        if not np.array_equal(expected,g.truth.to_numpy()):raise ValueError('Prediction truth differs from published native label')
                        y=g.truth.to_numpy();z=g.prediction.to_numpy();prob=g.probability.to_numpy()
                        if not np.array_equal(z,(prob>=g.threshold.to_numpy()).astype(int)):raise ValueError('Frozen threshold not used')
                        tp=int(np.sum((y==1)&(z==1)));fp=int(np.sum((y==0)&(z==1)))
                        fn=int(np.sum((y==1)&(z==0)));tn=int(np.sum((y==0)&(z==0)))
                        f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.
                        brier=brier_score_loss(y,prob)
                        result=label_rows[(label_rows.corpus==corpus)&(label_rows.variant==variant)&(label_rows.seed==seed)&(label_rows['mode']==mode)&(label_rows.label==label)]
                        if len(result)!=1:raise ValueError('Per-label metric row missing or duplicated')
                        r=result.iloc[0]
                        for name,value in {'tp':tp,'fp':fp,'fn':fn,'tn':tn,'positive_f1':f1,
                                            'pr_auc':average_precision_score(y,prob),'brier':brier,'decision_cost':5*fn+fp}.items():same(r[name],value,name)
                        total_tp+=tp;total_fp+=fp;total_fn+=fn;f1s.append(f1);briers.append(brier)
                        checked_rows+=1;prediction_decisions+=len(g)
                    r=aggregates[(aggregates.corpus==corpus)&(aggregates.variant==variant)&(aggregates.seed==seed)&(aggregates['mode']==mode)]
                    if len(r)!=1:raise ValueError('Aggregate row missing or duplicated')
                    r=r.iloc[0]
                    same(r.macro_positive_f1,np.mean(f1s),'native macro F1')
                    same(r.micro_f1,2*total_tp/(2*total_tp+total_fp+total_fn),'native micro F1')
                    same(r.brier,np.mean(briers),'mean native Brier')
                    y=f.truth.to_numpy();z=f.prediction.to_numpy();fixed=f.probability.to_numpy()>=.5
                    for fncost in (1,2,5,10):
                        r=costs[(costs.corpus==corpus)&(costs.variant==variant)&(costs.seed==seed)&(costs['mode']==mode)&(costs.fn_cost==fncost)]
                        if len(r)!=1:raise ValueError('Sensitivity row missing or duplicated')
                        for key,pred in [('cost_locked_original_rstar',z),('cost_fixed_05',fixed)]:
                            value=fncost*np.sum((y==1)&(pred==0))+np.sum((y==0)&(pred==1))
                            same(r.iloc[0][key],value,key)
    distribution=pd.read_csv(pack/'tables/T02-label-distribution.csv')
    for r in distribution.itertuples():
        actual=sum(v['corpus']==r.corpus and r.label in v['labels'] for v in records)
        same(r.positive,actual,'class support')
    if checked_rows!=len(label_rows) or bundles!=len(resources):raise ValueError('Extra/missing metric or resource rows')
    return {'kind':'real_research_pack_numeric_verification','per_label_metric_rows':checked_rows,
        'frozen_label_decisions_checked':prediction_decisions,'bundles_checked':bundles,
        'aggregate_rows':len(aggregates),'cost_sensitivity_rows':len(costs),
        'figures':len(manifest['figures']),'diagrams':len(manifest['diagrams']),'tables':len(manifest['tables']),
        'new_supervised_labels':0,'synthetic_experimental_records':0,
        'verification':'Artifact/input pins, native labels, frozen decisions, confusion/F1/AP/Brier/cost, native aggregates and resource rows reconciled',
        'pack_manifest_sha256':digest_bytes((pack/'manifest.json').read_bytes()),
        'verifier_sha256':digest_bytes(Path(__file__).read_bytes())}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pack',type=Path,required=True);p.add_argument('--prepared',type=Path,required=True)
    p.add_argument('--reference',type=Path,required=True);p.add_argument('--followup',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    if args.output.exists():raise FileExistsError(args.output)
    result=verify_pack(args.pack,args.prepared,args.reference,args.followup)
    write_json(args.output,result)
    print(json.dumps(result,ensure_ascii=False))
