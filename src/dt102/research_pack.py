"""Publication assets from frozen real experiments and descriptive case evidence."""
import ast
import json
from pathlib import Path
import textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.path import Path as PlotPath
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve
from .io import read_json, write_json, digest_bytes, fingerprint
from .research_scope import load_research_scope
from .policy_followup import _read_oof

VARIANTS=['prior','segment','context','segment_wide']
COLORS=['#8294a5','#2765b0','#098473','#b66824']
PRIMARY={'mapp':'Third Party','opp115':'Third Party Sharing/Collection'}


def load_pack_inputs(prepared, reference, followup, audit, case_study):
    paths={k:Path(v) for k,v in locals().copy().items()}
    scope=load_research_scope()
    pm=read_json(paths['prepared']/'manifest.json')
    runs=[read_json(paths[k]/'manifest.json') for k in ('reference','followup')]
    if pm.get('kind')!='real_policy_corpora' or pm.get('synthetic_records')!=0:
        raise ValueError('Only real prepared policy corpora may enter research figures')
    for m in runs:
        if m.get('kind')!='real_policy_experiment' or m.get('synthetic_records')!=0 or not m.get('completed'):
            raise ValueError('Completed real experiment required')
        if m['records_sha256']!=pm['records_sha256']:
            raise ValueError('Prepared/experiment record hashes differ')
    if runs[0]['splits_sha256']!=runs[1]['splits_sha256']:
        raise ValueError('Comparison requires identical locked splits')
    records=read_json(paths['prepared']/'records.json')
    if fingerprint(records)!=pm['records_sha256']:raise ValueError('Prepared record checksum mismatch')
    a=read_json(paths['audit'])
    if a.get('kind')!='exploratory_real_policy_followup_audit' or a.get('synthetic_records')!=0:
        raise ValueError('Frozen real-data follow-up audit required')
    if a['records_sha256']!=pm['records_sha256'] or a['splits_sha256']!=runs[0]['splits_sha256']:
        raise ValueError('Audit does not match locked experiments')
    hashes={}
    def pin(p):
        hashes[str(p)]=digest_bytes(Path(p).read_bytes())
        return hashes[str(p)]
    for p,h in a['input_sha256'].items():
        if pin(p)!=h:raise ValueError(f'Frozen prediction/lock input changed: {p}')
    for k in ('reference','followup'):
        for name in ('manifest.json','splits.json','fold_metrics.csv'):pin(paths[k]/name)
    pin(paths['prepared']/'manifest.json');pin(paths['audit'])
    case=read_json(paths['case_study']/'case_study.json');cm=read_json(paths['case_study']/'manifest.json')
    if case.get('kind')!='evidence_based_pia_case_study' or case.get('training_data') is not False or case.get('new_supervised_labels')!=0:
        raise ValueError('PIA assets must be descriptive, without new labels')
    for name,h in cm['artifact_sha256'].items():
        if pin(paths['case_study']/name)!=h:raise ValueError('Case-study artifact checksum mismatch')
    pin(paths['case_study']/'manifest.json')
    resources=pd.DataFrame(a['feature_and_resource_audit'])
    if resources.duplicated(['corpus','variant','seed','fold']).any():raise ValueError('Repeated bundle resource rows')
    label_metrics=pd.DataFrame([r for r in a['metrics'] if r['label']!='__native_aggregate__'])
    if (label_metrics.coverage!=1).any():raise ValueError('Incomplete OOF coverage: adapt publication protocol explicitly')
    return paths,scope,pm,runs,records,a,case,hashes


def _markdown(frame):
    def cell(v):
        if v is None or (isinstance(v,float) and np.isnan(v)):return '—'
        if isinstance(v,float):return f'{v:.6g}'
        return str(v).replace('|','\\|').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(map(str,frame.columns))+' |',
                      '| '+' | '.join(['---']*len(frame.columns))+' |']+
                     ['| '+' | '.join(cell(v) for v in row)+' |' for row in frame.itertuples(index=False,name=None)])+'\n'


def draw_diagram(spec, output):
    fig,ax=plt.subplots(figsize=(12,7));ax.set(xlim=(0,12),ylim=(0,8));ax.axis('off')
    for zone in spec.get('zones',[]):
        x,y,w,h,label=zone
        ax.add_patch(Rectangle((x,y),w,h,facecolor='#f6f9fb',edgecolor='#7f91a0',linestyle='--',linewidth=1.1,zorder=0))
        ax.text(x+.12,y+h-.15,label,va='top',fontsize=9,color='#42586c')
    nodes={n[0]:n for n in spec['nodes']}
    for edge in spec['edges']:
        a,b,label=edge[:3];dashed=len(edge)>3 and edge[3]=='conditional'
        _,ta,x1,y1=nodes[a];_,tb,x2,y2=nodes[b]
        dx,dy=x2-x1,y2-y1
        scale=min(1.36/abs(dx) if dx else float('inf'),.51/abs(dy) if dy else float('inf'))
        start=(x1+dx*scale,y1+dy*scale);end=(x2-dx*scale,y2-dy*scale)
        options=dict(arrowstyle='-|>',mutation_scale=13,linewidth=1.2,color='#526a7b',
                     linestyle='--' if dashed else '-',zorder=3)
        if len(edge)>5:
            ax.add_patch(FancyArrowPatch(path=PlotPath(edge[5]),**options))
        else:
            ax.add_patch(FancyArrowPatch(start,end,shrinkA=1,shrinkB=1,connectionstyle='arc3,rad=0.0',**options))
        if label:
            lx,ly=edge[4] if len(edge)>4 else ((x1+x2)/2,(y1+y2)/2+.15)
            ax.text(lx,ly,textwrap.fill(label,27),ha='center',va='center',
                    fontsize=7.5,bbox=dict(facecolor='white',edgecolor='none',alpha=.96,pad=1.5),zorder=4)
    for _,label,x,y in spec['nodes']:
        ax.add_patch(FancyBboxPatch((x-1.28,y-.43),2.56,.86,boxstyle='round,pad=0.07',
                     facecolor='#e7f2f5',edgecolor='#267185',linewidth=1.25,zorder=2))
        ax.text(x,y,textwrap.fill(label,27),ha='center',va='center',fontsize=9,color='#173847',zorder=3)
    ax.set_title(spec['title'],fontsize=14,loc='left',pad=16,fontweight='bold')
    fig.text(.03,.025,textwrap.fill(spec['note'],155),fontsize=8,color='#42586c')
    fig.tight_layout(rect=(0,.075,1,1))
    for ext in ('png','svg'):fig.savefig(output.with_suffix('.'+ext),dpi=180)
    plt.close(fig)
    graph=['flowchart LR']
    for ident,label,_,_ in spec['nodes']:graph.append(f'  {ident}["{label.replace(chr(34), chr(39))}"]')
    for edge in spec['edges']:
        a,b,label=edge[:3];arrow='-.->' if len(edge)>3 and edge[3]=='conditional' else '-->'
        graph.append(f'  {a} {arrow}|"{label}"| {b}' if label else f'  {a} {arrow} {b}')
    output.with_suffix('.mmd').write_text('\n'.join(graph)+'\n',encoding='utf-8',newline='\n')
    write_json(output.with_suffix('.json'),spec)


def _diagram_specs(cases):
    def graph(ident,title,nodes,edges,note,zones=None):
        return {'id':ident,'title':title,'nodes':nodes,'edges':edges,'note':note,'zones':zones or []}
    specs=[
      graph('D01','Research design: two separate evidence tracks',
        [('a','MAPP EN / OPP-115 published labels',1.6,6),('b','Locked group CV + native models',5.8,6),('c','OOF metrics / uncertainty / cost',10,6),
         ('d','Collected public document snapshots',1.6,2.4),('e','Six descriptive PIA case studies',5.8,2.4),('f','Source / locator / catalog integrity',10,2.4)],
        [('a','b','Native labels only'),('b','c','Frozen test predictions'),('d','e','Source-grounded analysis'),('e','f','Structural checks only')],
        'Case studies are not training labels. No harm classifier, independent mapping correctness or usability measurement.'),
      graph('D02','Native model architecture and feature-budget control',
        [('a','Original target segment',1.6,6),('b','Observed previous + next segments',1.6,2.4),('c','TF-IDF segment: 12k / wide: 24k max',5.8,6),
         ('d','TF-IDF neighbors: 12k max (context)',5.8,2.4),('e','Independent L2 logistic heads',10,6),('f','Raw / Platt probability + locked r*',10,2.4)],
        [('a','c','Train-only vocabulary'),('b','d','Same-document context'),('c','e','Segment / wide / context'),('d','e','Context branch only'),('e','f','Calibration and threshold sets')],
        'Prior uses class priors. Targets are native categories, not risk. Equal maximum budget does not guarantee equal learned dimensions.'),
      graph('D03','Nested group validation and frozen operating points',
        [('a','Five outer source-group folds',1.6,6.2),('b','Outer development groups',5.8,6.2),('c','Fit: 3 inner folds; tune C inside fit',10,6.2),
         ('d','Calibration: 1 inner fold',10,3.5),('e','Threshold validation: 1 inner fold',5.8,3.5),('f','Lock model / Platt / model-specific r*',5.8,1),
         ('g','Untouched outer test groups',1.6,3.5),('h','OOF evaluation only',10,1)],
        [('a','b','Development'),('b','c','Inner group partition'),('c','d','Fit Platt separately'),('d','e','Select r* on validation'),('e','f','Freeze before test'),('a','g','Outer held-out groups'),('f','h','Locked bundle'),('g','h','Test input: no fitting / threshold search','',[3.5,.45],[[1.6,2.99],[1.6,.15],[10,.15],[10,.49]])],
        '3/1/1 refers to inner group folds, not exact segment percentages. Each model/label/raw-or-Platt mode has its own development r*.'),
      graph('D04','Provenance and artifact traceability',
        [('a','Archive SHA + annotation locator',1.6,6),('b','Record / document / group IDs',5.8,6),('c','Split + model / threshold lock',10,6),
         ('d','Public snapshot SHA + source locator',1.6,2.4),('e','Evidence ID + text SHA + case analysis',5.8,2.4),('f','Tables / figures / manifest hashes',10,2.4)],
        [('a','b','Pinned import'),('b','c','Group-disjoint development/test'),('c','f','Frozen predictions and metrics'),('d','e','Re-extract snapshot'),('e','f','Descriptive evidence only')],
        'Artifact hashes preserve provenance; they do not independently establish semantic correctness or deployment effectiveness.'),
      graph('D05','PIA analytical chain and explicit unknowns',
        [('a','Documented source assertion',1.6,6),('b','Analytical flow + trust boundary',5.8,6),('c','Conditional threat hypothesis',10,6),
         ('d','Missing deployment evidence / unknowns',1.6,2.4),('e','Candidate user guidance',5.8,2.4),('f','OSCAL candidate controls + conditions',10,2.4)],
        [('a','b','Evidence anchor'),('b','c','Analyst reasoning','conditional'),('c','f','Applicability hypothesis','conditional'),('f','e','Suggested action','conditional'),('e','d','Unmeasured usability'),('f','d','Effectiveness / residual risk unknown')],
        'Dashed arrows denote analyst inference, not observed harm or validated mappings. No new supervised labels are created.')]
    for i,domain in enumerate(('byod','video_meeting','cloud_storage'),6):
        selected=[c for c in cases if c['domain']==domain]
        nodes=[];edges=[]
        for row,c in enumerate(selected):
            y=5.8-row*3.1;flow=c['analytical_flow']
            nodes.extend([(f'a{row}',flow['from'],2,y),(f'b{row}',flow['to'],10,y)])
            edges.append((f'a{row}',f'b{row}',c['id']+': '+flow['data'],'conditional'))
        specs.append(graph(f'D{i:02d}',f'{domain}: source-grounded analytical data flows',nodes,edges,
            'Conditional analytical DFD, not runtime traffic. Source cases: '+', '.join(c['id']+' / '+c['evidence']['evidence_id'] for c in selected)+'. Detailed conditions and unknowns are in T12 and the case report.',
            [[.4,1.5,3.2,5.4,'Actor / source environment'],[8.4,1.5,3.2,5.4,'Recipient / administrative scope']]))
    return specs


def build_research_pack(prepared, reference, followup, audit, case_study, output):
    output=Path(output)
    if output.exists():raise FileExistsError('Research pack is immutable; use a new output version')
    paths,scope,pm,runs,records,a,case,hashes=load_pack_inputs(prepared,reference,followup,audit,case_study)
    output.mkdir(parents=True)
    for name in ('figures','tables','diagrams'):(output/name).mkdir()
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
                         'axes.spines.right':False,'axes.titleweight':'bold','svg.fonttype':'none'})
    figures=[];tables=[];diagrams=[]
    def table(ident,name,frame,caption):
        stem=f'{ident}-{name}';frame.to_csv(output/'tables'/f'{stem}.csv',index=False)
        (output/'tables'/f'{stem}.md').write_text(f'# {ident}: {caption}\n\n'+_markdown(frame),encoding='utf-8',newline='\n')
        tables.append({'id':ident,'name':name,'caption':caption,'rows':len(frame)})
    def save(ident,name,fig,caption,source):
        fig.tight_layout()
        stem=f'{ident}-{name}'
        for ext in ('png','svg'):fig.savefig(output/'figures'/f'{stem}.{ext}',dpi=180,bbox_inches='tight')
        plt.close(fig);figures.append({'id':ident,'name':name,'caption':caption,'source':source})
    metrics=pd.DataFrame(a['metrics'])
    per_label=metrics[metrics.label!='__native_aggregate__'].copy()
    agg=metrics[metrics.label=='__native_aggregate__'].copy()
    summary=agg.groupby(['corpus','variant','mode']).agg(
        macro_f1_mean=('macro_positive_f1','mean'),macro_f1_seed_std=('macro_positive_f1','std'),
        micro_f1_mean=('micro_f1','mean'),micro_f1_seed_std=('micro_f1','std'),brier_mean=('brier','mean'),
        complete_labels=('complete_labels','min'),native_labels=('native_labels','max')).reset_index()
    primary=per_label[((per_label.corpus=='mapp')&(per_label.label==PRIMARY['mapp']))|((per_label.corpus=='opp115')&(per_label.label==PRIMARY['opp115']))]
    resources=pd.DataFrame(a['feature_and_resource_audit'])
    folds=pd.concat([pd.read_csv(paths[k]/'fold_metrics.csv') for k in ('reference','followup')],ignore_index=True)
    if folds.duplicated(['corpus','fold','variant','seed','label','mode']).any():raise ValueError('Duplicate fold metric rows')
    distribution=[];dataset=[]
    for source in pm['sources']:
        corpus=source['corpus'];rows=[r for r in records if r['corpus']==corpus]
        dataset.append({'corpus':corpus,'version':source['version'],'documents':len({r['document_id'] for r in rows}),
            'groups':len({r['group_id'] for r in rows}),'segments_before_dedup':source['records'],
            'segments_retained':len(rows),'native_labels':len(source['labels']),'archive_sha256':source['archive_sha256']})
        for label in source['labels']:
            positive=sum(label in r['labels'] for r in rows)
            distribution.append({'corpus':corpus,'label':label,'positive':positive,'negative':len(rows)-positive,'prevalence':positive/len(rows)})
    table('T01','datasets',pd.DataFrame(dataset),'Pinned native datasets; original taxonomy and retained source groups')
    table('T02','label-distribution',pd.DataFrame(distribution),'Native positive/negative segment counts after deduplication')
    metric_columns=['corpus','variant','seed','label','mode','status','coverage','n','tp','fp','fn','tn','precision','recall',
                    'positive_f1','binary_macro_f1','micro_f1','pr_auc','brier','log_loss','ece_10_equal_width','decision_cost','alert_fraction']
    table('T03','label-metrics',per_label[metric_columns],'All native label metrics, all three seeds, raw/Platt; no seed selection')
    table('T04','native-aggregate',agg[['corpus','variant','seed','mode','complete_labels','native_labels','macro_positive_f1','micro_f1','brier']],'OOF native multilabel aggregates; full supported-label coverage disclosed')
    table('T05','model-comparison',summary,'Mean and training-seed standard deviation; no population CI implied')
    table('T06','primary-label',primary[metric_columns],'Native Third Party primary endpoints; categories differ between corpora')
    ci=pd.read_csv(paths['reference']/'report/paired_primary_comparisons.csv')
    hashes[str(paths['reference']/'report/paired_primary_comparisons.csv')]=digest_bytes((paths['reference']/'report/paired_primary_comparisons.csv').read_bytes())
    ci=pd.concat([ci,pd.DataFrame(a['primary_paired_comparisons'])],ignore_index=True)
    intervals=[ast.literal_eval(v) if isinstance(v,str) else v for v in ci.positive_f1_difference_95ci]
    ci['ci_low']=[v[0] for v in intervals];ci['ci_high']=[v[1] for v in intervals]
    table('T07','paired-comparisons',ci,'Exploratory unadjusted paired source-group bootstrap, 500 resamples; no refitting')
    costs=pd.DataFrame(a['frozen_threshold_cost_sensitivity'])
    table('T08','cost-sensitivity',costs,'FN/FP evaluation cost sensitivity; original FN5:FP1 validation r* stays fixed')
    table('T09','fold-metrics',folds,'All 1,440 label/fold/model/seed/mode rows from the 120 actual bundles')
    table('T10','runtime-and-features',resources,'One resource row per bundle; RSS after fit, not peak memory; v1 actual dimensions unlogged')
    table('T11','source-group-diagnostics',pd.DataFrame(a['source_group_diagnostics_seed42']),'Primary label, seed42, groups with >=2 positives and negatives; not demographic fairness')
    case_rows=[];control_rows=[]
    for c in case['cases']:
        case_rows.append({'case_id':c['id'],'domain':c['domain'],'source_id':c['source_id'],
            'evidence_id':c['evidence']['evidence_id'],'source_url':c['evidence']['source_url'],'locator':c['evidence']['locator'],
            'source_sha256':c['evidence']['source_sha256'],'text_sha256':c['evidence']['evidence_text_sha256'],
            'condition':c['analytical_flow']['condition'],'trust_boundary':c['analytical_flow']['trust_boundary'],
            'open_questions':' ; '.join(c['open_questions']),'residual_risk':'unknown','status':'descriptive; not independently validated'})
        for ctrl in c['candidate_controls']:control_rows.append({'case_id':c['id'],**ctrl})
    table('T12','case-traceability',pd.DataFrame(case_rows),'Selected case evidence/conditions; integrity links, not validated mapping correctness')
    table('T13','candidate-controls',pd.DataFrame(control_rows),'OSCAL reference controls; no implementation/effectiveness verified')
    registry=read_json('data/evidence/pia-v1/collection_manifest.json')
    hashes['data/evidence/pia-v1/collection_manifest.json']=digest_bytes(Path('data/evidence/pia-v1/collection_manifest.json').read_bytes())
    source_rows=[{'source_id':s['corpus'],'role':'native training/evaluation','version':s['version'],'url':s['url'],
                  'sha256':s['archive_sha256'],'status':'downloaded/pinned','rights':s['rights']} for s in pm['sources']]
    source_rows.extend({'source_id':s['id'],'role':'descriptive source evidence','version':s['document_version'],
                        'url':s['resolved_url'],'sha256':s['sha256'],'status':'downloaded snapshot','rights':s['rights']} for s in registry['sources'])
    source_rows.extend({'source_id':s['source_id'],'role':'excluded: no downloaded snapshot','status':s['error']} for s in registry['failed_sources'])
    oscal=read_json('data/knowledge/oscal/manifest.json')
    hashes['data/knowledge/oscal/manifest.json']=digest_bytes(Path('data/knowledge/oscal/manifest.json').read_bytes())
    source_rows.append({'source_id':'nist-oscal','role':'control knowledge, not training labels','version':oscal['version'],
                        'url':oscal['source'],'sha256':oscal['sha256'],'status':'pinned catalog','rights':oscal['license']})
    table('T14','source-inventory',pd.DataFrame(source_rows),'Snapshot versions/rights/status; no claim that historical sources are continuously current')
    methods=pd.DataFrame([{'variant':v,'input':{'prior':'class priors','segment':'target segment','context':'target plus observed neighbors','segment_wide':'target segment'}[v],
        'maximum_features':1 if v=='prior' else 12000 if v=='segment' else 24000,
        'calibration':'Platt on calibration only','threshold':'Own r*, FN5:FP1 threshold-validation only',
        'comparison_status':'exploratory follow-up after v1' if v=='segment_wide' else 'v1 locked protocol'} for v in VARIANTS])
    table('T15','method-comparison',methods,'Matched source splits/C grid/seeds; maximum budget is not identical semantic capacity')
    table('T16','paper-scope-alignment',pd.DataFrame([
        {'component':'WFH paper','task':'Worker survey experience/privacy challenges','project_role':'Problem foundation; participant data not reproduced','comparable_F1':'not applicable'},
        {'component':'MAPP / OPP-115','task':'Published policy annotation categories','project_role':'Native ML benchmark with new group CV','comparable_F1':'Not direct published leaderboard: splits differ'},
        {'component':'PIA case studies','task':'Descriptive evidence-flow-threat/control analysis','project_role':'Six selected cases, no new labels','comparable_F1':'not applicable'},
        {'component':'OSCAL','task':'Control reference catalog','project_role':'Identifier/title/provenance checks','comparable_F1':'not a labeled dataset'}]),'Task alignment prevents comparing classifier F1 with survey rates or structural checks')
    table('T17','analysis-status',pd.DataFrame([
        {'item':'Native annotation','status':'published corpus labels; no new labels'},
        {'item':'Follow-up capacity comparison','status':'exploratory after inspecting v1'},
        {'item':'Source group slices','status':'diagnostic only, not demographic fairness'},
        {'item':'PIA source/locator/control identifiers','status':'structural integrity checked'},
        {'item':'Expert mapping/control effectiveness','status':'not evaluated'},
        {'item':'Residual risk / usability','status':'unknown / not evaluated'}]),'Measured scope and unmeasured criteria; no proxy substitution')
    calibration_rows=[]
    for corpus in ('mapp','opp115'):
        rows=[r for r in records if r['corpus']==corpus];labels=next(s['labels'] for s in pm['sources'] if s['corpus']==corpus)
        y=np.array([[int(label in r['labels']) for label in labels] for r in rows])
        counts=y.sum(axis=0)
        fig,ax=plt.subplots(figsize=(9,max(3,len(labels)*.5)));ax.barh(labels,counts,color=COLORS[1]);ax.invert_yaxis()
        ax.set(xlabel='Positive native-label segments',title=f'{corpus}: retained label distribution')
        save(f'F{len(figures)+1:02d}',f'{corpus}-labels',fig,'Native labels after global label-blind deduplication','prepared records / T02')
        lengths=np.array([len(r['text'].split()) for r in rows])
        fig,ax=plt.subplots(figsize=(7,4));ax.hist(lengths,bins=45,color=COLORS[1]);ax.set(xlabel='Whitespace-separated words',ylabel='Segments',title=f'{corpus}: observed segment lengths')
        save(f'F{len(figures)+1:02d}',f'{corpus}-lengths',fig,'Observed source text lengths, without truncating the reported distribution','prepared records')
        co=y.T@y;short=['\n'.join(textwrap.wrap(l,20)) for l in labels]
        fig,ax=plt.subplots(figsize=(max(5,len(labels)*1.05),max(4,len(labels)*.9)));im=ax.imshow(co,cmap='Blues')
        ax.set_xticks(range(len(labels)),short,rotation=55,ha='right',fontsize=8);ax.set_yticks(range(len(labels)),short,fontsize=8)
        for i in range(len(labels)):
            for j in range(len(labels)):ax.text(j,i,str(co[i,j]),ha='center',va='center',fontsize=8,color='white' if co[i,j]>co.max()*.55 else '#173847')
        ax.set_title(f'{corpus}: native label co-occurrence counts');fig.colorbar(im,ax=ax,shrink=.7)
        save(f'F{len(figures)+1:02d}',f'{corpus}-cooccurrence',fig,'Diagonal = support; segments may have multiple native labels','prepared records')
        table('T18' if corpus=='mapp' else 'T19',f'{corpus}-cooccurrence',pd.DataFrame(co,index=labels,columns=labels).rename_axis('label').reset_index(),'Native label co-occurrence matrix')
        sub=summary[(summary.corpus==corpus)&(summary['mode']=='platt')].set_index('variant').loc[VARIANTS]
        fig,axes=plt.subplots(1,2,figsize=(10,4))
        for ax,key,title in zip(axes,['macro_f1','micro_f1'],['Native macro positive F1','Native micro F1']):
            ax.bar(VARIANTS,sub[key+'_mean'],yerr=sub[key+'_seed_std'].fillna(0),color=COLORS,capsize=4)
            ax.set(ylim=(0,1),title=title,ylabel='OOF mean ± training-seed std');ax.tick_params(axis='x',rotation=25)
        fig.suptitle(corpus+' | calibrated, own validation r*')
        save(f'F{len(figures)+1:02d}',f'{corpus}-native-comparison',fig,'Pooled OOF per seed; seed std is not population uncertainty','T05')
        sub=per_label[(per_label.corpus==corpus)&(per_label['mode']=='platt')]
        fig,axes=plt.subplots(1,2,figsize=(13,max(4,len(labels)*.5)))
        for ax,key,title in zip(axes,['positive_f1','pr_auc'],['Positive F1','Average precision (PR-AUC)']):
            mat=sub.groupby(['label','variant'])[key].mean().unstack().reindex(index=labels,columns=VARIANTS)
            im=ax.imshow(mat,vmin=0,vmax=1,cmap='YlGnBu',aspect='auto');ax.set_xticks(range(4),VARIANTS,rotation=30,ha='right')
            ax.set_yticks(range(len(labels)),labels,fontsize=8);ax.set_title(title)
            for i in range(len(labels)):
                for j in range(4):ax.text(j,i,f'{mat.iloc[i,j]:.3f}',ha='center',va='center',fontsize=8,color='white' if mat.iloc[i,j]>.6 else '#173847')
        fig.suptitle(corpus+' | mean across seeds 42/43/44')
        save(f'F{len(figures)+1:02d}',f'{corpus}-class-metrics',fig,'Class-wise differences; no taxonomy pooling across corpora','T03')
        splits=read_json(paths['reference']/'splits.json');frames={}
        for variant in VARIANTS:
            run=paths['followup'] if variant=='segment_wide' else paths['reference']
            d=_read_oof(run,corpus,variant,42,splits,hashes)
            frames[variant]=d[d.label==PRIMARY[corpus]]
        fig,ax=plt.subplots(figsize=(7,4.5))
        for v,color in zip(VARIANTS,COLORS):
            d=frames[v];d=d[d['mode']=='platt'];p,r,_=precision_recall_curve(d.truth,d.probability);ax.plot(r,p,label=v,color=color)
        ax.set(xlim=(0,1),ylim=(0,1.03),xlabel='Recall',ylabel='Precision',title=f'{corpus}: primary native label, OOF seed42');ax.legend(fontsize=9)
        save(f'F{len(figures)+1:02d}',f'{corpus}-primary-pr',fig,'Primary label only, seed42, calibrated probabilities; frozen OOF','locked predictions')
        fig,axes=plt.subplots(1,2,figsize=(10,4))
        for ax,v in zip(axes,['context','segment_wide']):
            ax.plot([0,1],[0,1],'--',color='gray',linewidth=1)
            for mode,color in [('raw',COLORS[1]),('platt',COLORS[2])]:
                d=frames[v];d=d[d['mode']==mode].copy();d['bin']=np.minimum(9,(d.probability*10).astype(int))
                bins=d.groupby('bin').agg(n=('truth','size'),mean_probability=('probability','mean'),observed_rate=('truth','mean')).reset_index()
                ax.plot(bins.mean_probability,bins.observed_rate,'o-',label=mode,color=color)
                calibration_rows.extend({'corpus':corpus,'variant':v,'mode':mode,'seed':42,**r} for r in bins.to_dict('records'))
            ax.set(xlim=(0,1),ylim=(0,1),xlabel='Mean predicted probability',ylabel='Observed label rate',title=v);ax.legend()
        fig.suptitle(corpus+': primary label reliability, 10 equal-width bins')
        save(f'F{len(figures)+1:02d}',f'{corpus}-raw-platt-calibration',fig,'Occupied bins only; no refitting or probability recalibration during plotting','locked predictions / T20')
        fig,axes=plt.subplots(1,4,figsize=(12,3.5))
        for ax,v in zip(axes,VARIANTS):
            d=primary[(primary.corpus==corpus)&(primary.variant==v)&(primary.seed==42)&(primary['mode']=='platt')].iloc[0]
            cm=np.array([[d.tn,d.fp],[d.fn,d.tp]],dtype=int);ax.imshow(cm,cmap='Blues')
            for i in range(2):
                for j in range(2):ax.text(j,i,str(cm[i,j]),ha='center',va='center',color='white' if cm[i,j]>cm.max()*.6 else '#173847')
            ax.set_xticks([0,1],['Pred 0','Pred 1']);ax.set_yticks([0,1],['True 0','True 1']);ax.set_title(v)
        fig.suptitle(corpus+': primary confusion matrices, OOF seed42, Platt r*')
        save(f'F{len(figures)+1:02d}',f'{corpus}-confusion',fig,'Counts use the already locked model-specific operating points','T06')
        fig,axes=plt.subplots(1,2,figsize=(10,4))
        f=folds[(folds.corpus==corpus)&(folds.label==PRIMARY[corpus])]
        for ax,mode in zip(axes,['raw','platt']):
            for j,(v,color) in enumerate(zip(VARIANTS,COLORS)):
                values=f[(f.variant==v)&(f['mode']==mode)].threshold.to_numpy()
                ax.scatter(np.full(len(values),j)+np.linspace(-.12,.12,len(values)),values,color=color,s=20,alpha=.8)
            ax.axhline(.5,linestyle='--',color='gray');ax.set_xticks(range(4),VARIANTS,rotation=25);ax.set(title=mode,ylabel='Locked validation r*')
        fig.suptitle(corpus+': thresholds across 5 folds × 3 seeds')
        save(f'F{len(figures)+1:02d}',f'{corpus}-locked-thresholds',fig,'Prior may have r*>1 to produce no alerts; thresholds were never selected on test','T09')
        fig,ax=plt.subplots(figsize=(7,4))
        f=f[f['mode']=='platt']
        for j,(v,color) in enumerate(zip(VARIANTS,COLORS)):
            scores=f[f.variant==v].groupby('fold').positive_f1.mean().sort_index()
            ax.scatter(np.full(len(scores),j)+np.linspace(-.12,.12,len(scores)),scores,color=color,s=45,label=v)
        ax.set_xticks(range(4),VARIANTS,rotation=20);ax.set(ylim=(0,1),ylabel='Primary positive F1, seed-mean within fold',title=corpus+': outer-fold heterogeneity')
        save(f'F{len(figures)+1:02d}',f'{corpus}-fold-stability',fig,'Five heterogeneous held-out folds; dot spread is not a confidence interval','T09')
        fig,axes=plt.subplots(1,2,figsize=(12,max(4,len(labels)*.45)))
        for ax,key in zip(axes,['fp','fn']):
            mat=sub.groupby(['label','variant'])[key].mean().unstack().reindex(index=labels,columns=VARIANTS)
            im=ax.imshow(np.log1p(mat),cmap='Oranges',aspect='auto');ax.set_xticks(range(4),VARIANTS,rotation=30,ha='right');ax.set_yticks(range(len(labels)),labels,fontsize=8);ax.set_title(key.upper()+' counts (color = log1p)')
            for i in range(len(labels)):
                for j in range(4):
                    rgba=im.cmap(im.norm(np.log1p(mat.iloc[i,j])))
                    luminance=float(np.dot(rgba[:3],[.2126,.7152,.0722]))
                    ax.text(j,i,f'{mat.iloc[i,j]:.0f}',ha='center',va='center',fontsize=8,color='white' if luminance<.5 else '#173847')
        fig.suptitle(corpus+': native-label errors at frozen Platt r*')
        save(f'F{len(figures)+1:02d}',f'{corpus}-class-errors',fig,'Mean counts across all three seeds; no inferred causal error labels','T03')
        fig,ax=plt.subplots(figsize=(8,4.5))
        for v,color in zip(VARIANTS,COLORS):
            c=costs[(costs.corpus==corpus)&(costs.variant==v)&(costs['mode']=='platt')].groupby('fn_cost').mean(numeric_only=True)
            ax.plot(c.index,c.cost_locked_original_rstar,'o-',color=color,label=v+' r*')
            ax.plot(c.index,c.cost_fixed_05,'--',color=color,alpha=.6,label=v+' 0.5')
        ax.set(xlabel='Assumed FN cost (FP=1)',ylabel='Summed native-label decision cost',title=corpus+': fixed operating-point sensitivity');ax.legend(ncol=2,fontsize=8)
        save(f'F{len(figures)+1:02d}',f'{corpus}-cost-sensitivity',fig,'r* remains the original FN5:FP1 validation choice at every evaluation cost','T08')
    table('T20','reliability-bins',pd.DataFrame(calibration_rows),'Primary seed42 reliability: empirical occupied equal-width bins, no population CI')
    fig,axes=plt.subplots(1,2,figsize=(11,4))
    r=resources.copy();r['rss_mib']=r.rss_after_training_bytes/1024**2
    for ax,key,title in zip(axes,['training_seconds','rss_mib'],['Training wall time per bundle (s)','RSS after training (MiB), not peak']):
        for i,corpus in enumerate(('mapp','opp115')):
            d=r[r.corpus==corpus].groupby('variant')[key].mean().reindex(VARIANTS)
            ax.bar(np.arange(4)+i*.36,d,width=.34,label=corpus)
        ax.set_xticks(np.arange(4)+.18,VARIANTS,rotation=25);ax.set_title(title);ax.legend(fontsize=8)
    save(f'F{len(figures)+1:02d}','resources',fig,'Exactly one row per bundle; wall-time conditions differ between v1 and follow-up, no speed superiority claim','T10')
    fig,ax=plt.subplots(figsize=(9,5));selected=ci[(ci.seed==42)&(ci.comparison.isin(['context_vs_segment','segment_wide_vs_context','segment_wide_vs_segment']))].copy()
    for i,r in enumerate(selected.itertuples()):
        ax.errorbar(r.positive_f1_difference,i,xerr=[[r.positive_f1_difference-r.ci_low],[r.ci_high-r.positive_f1_difference]],fmt='o',color=COLORS[1],capsize=3)
    ax.axvline(0,color='gray',linestyle='--');ax.set_yticks(range(len(selected)),[r.corpus+' | '+r.comparison for r in selected.itertuples()],fontsize=9)
    ax.set(xlabel='Primary positive F1 difference with exploratory 95% interval',title='Paired source-group bootstrap | seed42 | 500 resamples')
    save(f'F{len(figures)+1:02d}','paired-effects',fig,'Frozen-prediction bootstrap, conditional positive support, unadjusted exploratory intervals; not confirmation on new data','T07')
    fig,axes=plt.subplots(1,2,figsize=(12,5))
    for ax,corpus in zip(axes,['mapp','opp115']):
        d=per_label[per_label.corpus==corpus].groupby(['label','variant','mode']).brier.mean().unstack('mode')
        delta=(d['raw']-d['platt']).unstack('variant').reindex(columns=VARIANTS)
        limit=max(float(np.abs(delta.to_numpy()).max()),1e-5);im=ax.imshow(delta,cmap='RdBu',vmin=-limit,vmax=limit,aspect='auto')
        ax.set_xticks(range(4),VARIANTS,rotation=30,ha='right');ax.set_yticks(range(len(delta)),delta.index,fontsize=8);ax.set_title(corpus+' | Brier(raw) − Brier(Platt)');fig.colorbar(im,ax=ax,shrink=.7)
    save(f'F{len(figures)+1:02d}','calibration-brier-difference',fig,'Positive values favor Platt on Brier; no claim of uniform improvement','T03')
    for spec in _diagram_specs(case['cases']):
        name=spec['id']+'-research-diagram';draw_diagram(spec,output/'diagrams'/name)
        diagrams.append({'id':spec['id'],'name':name,'caption':spec['title'],'note':spec['note']})
    readme=['# Bộ hình, sơ đồ và bảng — dữ liệu thật\n',
        'Hai tuyến: native MAPP/OPP-115 có nhãn xuất bản và PIA case study mô tả. Không có dữ liệu giả lập, nhãn PIA mới hoặc điều chỉnh model/ngưỡng để vẽ hình. Các giá trị được lấy từ frozen artifacts, kiểm tra hashes và khóa model.\n',
        'Tổng: '+str(len(figures))+' biểu đồ khoa học, '+str(len(diagrams))+' sơ đồ, '+str(len(tables))+' bảng. Hình có PNG/SVG; bảng có CSV/Markdown; sơ đồ có PNG/SVG, Mermaid và graph/layout JSON. Đơn vị đếm theo nội dung, không đếm mỗi định dạng thành một hình khác.\n',
        '## Đọc kết quả đúng phạm vi\n',
        '- Taxonomy từng corpus tách riêng; macro = mean positive-class F1, không phải accuracy.\n- Ba seeds là training repeatability; fold spread/seed std không là population CI.\n- segment_wide là exploratory follow-up sau khi xem v1. Context không thắng nhất quán; equal maximum budget chưa là identical capacity.\n- Brier, decision cost và F1 trả lời những câu hỏi khác nhau; sensitivity giữ r* cố định.\n- Runtime là wall time, RSS sau fit không phải peak RAM; follow-up và v1 không là benchmark tốc độ chuẩn hóa.\n- PIA DFD là mô hình phân tích có điều kiện, không phải traffic quan sát. Candidate controls không được chuyên gia xác nhận; residual risk/usability chưa đo.\n',
        '## Tái lập\n',
        '```powershell\n.venv/Scripts/python.exe scripts/dt102.py build-research-pack --prepared data/processed/policies-v1 --reference results/real-policies-20261214-v1 --followup results/real-policies-capacity-20261214-v1 --audit docs/implementation/followup-20261214/followup-audit.json --case-study reports/pia-case-study-v1 --output reports/research-pack-NEW\n```\n',
        'Cần raw-derived records và frozen model/prediction artifacts local như README gốc; không thay chúng bằng dữ liệu dựng. Output phải mới. CLI không huấn luyện, hiệu chuẩn hoặc chọn lại ngưỡng.\n',
        '## Biểu đồ\n']
    for f in figures:
        stem=f['id']+'-'+f['name'];readme.append(f"- [{f['id']} — {f['name']}](figures/{stem}.png): {f['caption']}. Nguồn: {f['source']}. [SVG](figures/{stem}.svg).\n")
    readme.append('## Sơ đồ\n')
    for d in diagrams:readme.append(f"- [{d['id']} — {d['caption']}](diagrams/{d['name']}.png). {d['note']} [Mermaid](diagrams/{d['name']}.mmd).\n")
    readme.append('## Bảng tổng hợp và so sánh\n')
    for t in tables:
        stem=t['id']+'-'+t['name'];readme.append(f"- [{t['id']} — {t['caption']}](tables/{stem}.md) ({t['rows']} rows). [CSV](tables/{stem}.csv).\n")
    readme.append('\nTham chiếu nội dung: [phạm vi](../../docs/research_scope.md), [case study](../pia-case-study-v1/README.md), [protocol native](../../docs/native_policy_protocol.md).\n')
    (output/'README.md').write_text('\n'.join(readme),encoding='utf-8',newline='\n')
    manifest={'kind':'real_research_presentation_pack','new_supervised_labels':0,'synthetic_experimental_records':0,
        'scope_version':scope['version'],'figures':figures,'diagrams':diagrams,'tables':tables,
        'input_sha256':hashes,'builder_sha256':digest_bytes(Path(__file__).read_bytes()),
        'artifact_sha256':{p.relative_to(output).as_posix():digest_bytes(p.read_bytes()) for p in sorted(output.rglob('*')) if p.is_file()},
        'claim_scope':'Native practice detection plus descriptive PIA integrity; no independent risk/control/usability outcomes'}
    write_json(output/'manifest.json',manifest)
    return {'status':'real_research_pack_completed','figures':len(figures),'diagrams':len(diagrams),'tables':len(tables)}
