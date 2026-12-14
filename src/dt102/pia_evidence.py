"""Public-document evidence collection, without fabricated risk/training labels.

Snapshots and complete extracted text remain local. An evidence unit is a source
paragraph (HTML) or physical PDF page, not an independent person or risk event.
"""
import csv
from datetime import datetime, timezone
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
import time
from urllib.request import Request, urlopen

from pypdf import PdfReader
from .io import digest_bytes, fingerprint, read_json, write_json


class EvidenceHTML(HTMLParser):
    """Use main/article content; retain headings and stable paragraph ordinals."""
    def __init__(self, content_only=False):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.depth = 0
        self.buffer = []
        self.blocks = []
        self.heading = ''
        self.heading_tag = None
        self.has_main = False
        self.meta = {}
        self.content_only = content_only
        self.content_depth = 0

    def flush(self):
        text = ' '.join(''.join(self.buffer).split())
        self.buffer = []
        if text:
            if self.heading_tag:
                self.heading = text
            self.blocks.append({'heading':self.heading, 'text':text})

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if self.content_only and tag == 'div':
            if self.content_depth:
                self.content_depth += 1
            elif 'content' in attributes.get('class','').split():
                self.content_depth = 1
                self.has_main = True
        if tag == 'meta' and attributes.get('name') in ('ms.date','description'):
            self.meta[attributes['name']] = attributes.get('content')
        if tag in ('script','style','noscript','nav','footer','header'):
            self.skip += 1
        if tag in ('main','article'):
            self.flush()
            self.depth += 1
            self.has_main = True
        if tag in ('p','li','h1','h2','h3','h4'):
            self.flush()
            if tag.startswith('h'):
                self.heading_tag = tag

    def handle_endtag(self, tag):
        if self.content_only and tag=='div' and self.content_depth:
            if self.content_depth == 1:self.flush()
            self.content_depth -= 1
        if tag in ('p','li','h1','h2','h3','h4'):
            self.flush()
            if tag.startswith('h'):
                self.heading_tag = None
        if tag in ('main','article'):
            self.flush()
            self.depth = max(0,self.depth-1)
        if tag in ('script','style','noscript','nav','footer','header'):
            self.skip = max(0,self.skip-1)

    def handle_data(self, data):
        active = self.content_depth if self.content_only else self.depth
        if not self.skip and active:
            self.buffer.append(data)


def extract_document(raw, source):
    if source['format'] == 'pdf':
        if not raw.startswith(b'%PDF-'):
            raise ValueError('Expected PDF signature')
        reader = PdfReader(BytesIO(raw))
        units = [{'locator':f'PDF physical page {i+1}', 'heading':'', 'text':page.extract_text() or ''}
                 for i,page in enumerate(reader.pages)]
        metadata = {'physical_pages':len(reader.pages)}
    else:
        try:
            text = raw.decode('utf-8')
            encoding = 'utf-8'
        except UnicodeDecodeError:
            text = raw.decode('windows-1252')
            encoding = 'windows-1252'
        parser = EvidenceHTML(content_only='learn.microsoft.com' in source['url'])
        parser.feed(text); parser.flush()
        if not parser.has_main:
            raise ValueError('No main/article content; review extraction rather than treating navigation as evidence')
        units = [{**block, 'locator':f'main/article block {i+1}'} for i,block in enumerate(parser.blocks)]
        metadata = {**parser.meta,'decoded_encoding':encoding}
    units = [{**u,'text':' '.join(u['text'].split())} for u in units]
    units = [u for u in units if len(u['text'].split()) >= 2]
    if not units:
        raise ValueError('No usable source text; possible access block or parser mismatch')
    return units, metadata


def _download(url, limit=20_000_000):
    started = time.monotonic()
    request = Request(url, headers={'User-Agent':'DT102-academic-source-audit/1.0'})
    with urlopen(request, timeout=20) as response:
        chunks, size = [], 0
        while True:
            part = response.read(65536)
            if not part:
                break
            chunks.append(part); size += len(part)
            if size > limit or time.monotonic()-started > 90:
                raise ValueError('Public document exceeded collection bounds')
        return b''.join(chunks), response.url, response.headers.get('Content-Type','')


def collect_pia_evidence(registry_path, raw_output, output):
    registry_path, raw_output, output = map(Path,(registry_path,raw_output,output))
    registry = read_json(registry_path)
    if registry.get('kind') != 'public_pia_source_registry':
        raise ValueError('Explicit public-source registry required')
    if output.exists() or raw_output.exists():
        raise FileExistsError('Use a new versioned collection; snapshots are immutable')
    output.mkdir(parents=True);raw_output.mkdir(parents=True)
    sources, records, failed = [], [], []
    for source in registry['sources']:
        try:
            raw, final_url, content_type = _download(source['url'])
            units, extracted_meta = extract_document(raw, source)
            extension = '.pdf' if source['format']=='pdf' else '.html'
            filename = source['id']+extension
            (raw_output/filename).write_bytes(raw)
            sha = digest_bytes(raw)
            sources.append({**source, 'resolved_url':final_url, 'snapshot_file':filename,
                            'sha256':sha, 'bytes':len(raw), 'content_type':content_type,
                            'collected_utc':datetime.now(timezone.utc).isoformat(),
                            'extracted_metadata':extracted_meta, 'units':len(units)})
            for i,unit in enumerate(units):
                records.append({'id':f"{source['id']}:{i+1:04d}", 'kind':'public_document_evidence',
                    'synthetic':False, 'source_id':source['id'], 'source_sha256':sha,
                    'source_url':final_url, 'system_provider':source['system_provider'],
                    'deployment_entity':source['deployment_entity'], 'domains':source['domains'],
                    'document_type':source['document_type'], **unit,
                    'text_sha256':digest_bytes(unit['text'].encode('utf-8')),
                    'review_status':'unreviewed', 'priority_review':None, 'threat_labels':None})
        except (ValueError, OSError) as exc:
            failed.append({'source_id':source['id'], 'error':str(exc)})
    counts = {}
    for r in records:
        counts[r['text_sha256']] = counts.get(r['text_sha256'],0)+1
    for r in records:
        r['exact_duplicate_count'] = counts[r['text_sha256']]
        # Equal text is a single review group even when copied across providers.
        r['evidence_group'] = r['text_sha256']
    write_json(output/'records.json', records)
    manifest = {'kind':'public_pia_evidence_collection', 'completed':not failed,
        'synthetic_records':0, 'sources':sources, 'failed_sources':failed,
        'registry_sha256':digest_bytes(registry_path.read_bytes()),
        'records_sha256':fingerprint(records), 'records':len(records),
        'unique_text_units':len(counts), 'providers':sorted({r['system_provider'] for r in records}),
        'independently_reviewed':0, 'supervised_risk_labels':0,
        'limitations':['Non-random convenience source selection', 'Vendor assertions are not runtime observations',
                      'PDF pages and HTML paragraphs have different granularity',
                      'No claim of complete semantic deduplication or clean/noiseless annotations',
                      'No train/test split: this is a descriptive evidence collection, not a labeled benchmark']}
    write_json(output/'manifest.json',manifest)
    return manifest


REVIEW_FIELDS = ['evidence_id','text_sha256','reviewer_id','source_supported','priority_review',
                 'threat_labels','control_ids','locator_checked','rationale','codebook_version']


def verify_pia_collection(collection, raw_directory=None):
    collection=Path(collection)
    manifest=read_json(collection/'manifest.json');records=read_json(collection/'records.json')
    if manifest.get('kind')!='public_pia_evidence_collection' or manifest.get('synthetic_records')!=0:
        raise ValueError('Real public evidence required')
    if fingerprint(records)!=manifest['records_sha256']:
        raise ValueError('Evidence checksum mismatch')
    sources={s['id']:s for s in manifest['sources']}
    if len({r['id'] for r in records})!=len(records):raise ValueError('Duplicate evidence IDs')
    for r in records:
        if r.get('synthetic') is not False or r.get('kind')!='public_document_evidence':
            raise ValueError('Only real source evidence allowed')
        source=sources.get(r['source_id'])
        if source is None or r['source_sha256']!=source['sha256'] or r['source_url']!=source['resolved_url']:
            raise ValueError('Broken source provenance')
        if digest_bytes(r['text'].encode('utf-8'))!=r['text_sha256']:
            raise ValueError('Evidence text checksum mismatch')
        if r.get('priority_review') is not None or r.get('threat_labels') is not None:
            raise ValueError('Collected source text must not contain generated risk/threat labels')
    if raw_directory is not None:
        raw_directory=Path(raw_directory)
        for sid,source in sources.items():
            filename=source['snapshot_file']
            if Path(filename).name!=filename:raise ValueError('Snapshot path must be a filename')
            raw=(raw_directory/filename).read_bytes()
            if digest_bytes(raw)!=source['sha256']:raise ValueError('Raw snapshot checksum mismatch')
            units,_=extract_document(raw,source)
            expected=[(u['locator'],digest_bytes(u['text'].encode('utf-8'))) for u in units]
            actual=[(r['locator'],r['text_sha256']) for r in records if r['source_id']==sid]
            if expected!=actual:raise ValueError('Extracted evidence differs from original snapshot')
    return {'status':'verified_real_evidence','records':len(records),'sources':len(sources),
            'raw_snapshots_reextracted':raw_directory is not None,'unavailable_sources':manifest['failed_sources']}


def prepare_pia_review(collection, output):
    collection, output = Path(collection), Path(output)
    verify_pia_collection(collection)
    manifest = read_json(collection/'manifest.json');records=read_json(collection/'records.json')
    if manifest.get('kind')!='public_pia_evidence_collection' or manifest.get('synthetic_records')!=0:
        raise ValueError('Real public evidence required')
    if fingerprint(records)!=manifest['records_sha256']:
        raise ValueError('Evidence checksum mismatch')
    if not records:
        raise ValueError('No collected evidence to review')
    if output.exists():raise FileExistsError(output)
    output.mkdir(parents=True)
    # Review each exact text once; original source appearances remain in records.
    unique = {r['text_sha256']:r for r in reversed(records)}
    for slot in ('reviewer-a','reviewer-b'):
        with (output/f'{slot}.csv').open('w',encoding='utf-8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=REVIEW_FIELDS);writer.writeheader()
            for r in sorted(unique.values(),key=lambda v:v['id']):
                writer.writerow({'evidence_id':r['id'],'text_sha256':r['text_sha256']})
    write_json(output/'review_manifest.json',{'kind':'blank_independent_review_workpack',
        'collection_sha256':digest_bytes((collection/'manifest.json').read_bytes()),
        'units':len(unique),'completed_reviews':0,
        'collection_complete':manifest['completed'], 'unavailable_sources':manifest['failed_sources'],
        'note':'Blank worksheets are not annotations. Human identities, judgments and rationales must be supplied independently.'})
    return {'status':'awaiting_independent_human_review','units':len(unique)}


def evaluate_pia_reviews(collection, reviewer_a, reviewer_b, output, review_plan=None, phase='all'):
    """Agreement only after complete, distinct human reviews; never fill blank labels."""
    from sklearn.metrics import cohen_kappa_score
    collection, output=Path(collection),Path(output)
    verify_pia_collection(collection)
    records=read_json(collection/'records.json');manifest=read_json(collection/'manifest.json')
    if manifest.get('kind')!='public_pia_evidence_collection' or manifest.get('synthetic_records')!=0:
        raise ValueError('Real public evidence required')
    if fingerprint(records)!=manifest['records_sha256']:raise ValueError('Evidence checksum mismatch')
    expected={r['id']:r for r in records}
    expected_ids=set(expected)
    plan_hash=None
    if review_plan is not None:
        plan=read_json(review_plan)
        if plan.get('kind')!='pia_blind_review_plan' or plan.get('records_sha256')!=manifest['records_sha256']:
            raise ValueError('Review plan must match this real collection')
        if plan.get('collection_sha256')!=digest_bytes((collection/'manifest.json').read_bytes()):
            raise ValueError('Review plan collection manifest checksum mismatch')
        unique={r['text_sha256']:r for r in reversed(records)}
        all_ids={r['id'] for r in unique.values()}
        pilot,main=set(plan['pilot_ids']),set(plan['main_ids'])
        if pilot & main or pilot | main != all_ids:
            raise ValueError('Pilot and main must partition the deduplicated collection')
        if phase not in ('pilot','main','all'):raise ValueError('Unknown review phase')
        expected_ids=pilot if phase=='pilot' else main if phase=='main' else all_ids
        plan_hash=digest_bytes(Path(review_plan).read_bytes())
    elif phase!='all':
        raise ValueError('A frozen review plan is required for a review phase')
    reviews=[];identities=[]
    for path in (reviewer_a,reviewer_b):
        with Path(path).open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
        lookup={}
        for row in rows:
            rid=row['evidence_id']
            if rid not in expected or rid in lookup or row['text_sha256']!=expected[rid]['text_sha256']:
                raise ValueError('Unknown, repeated or modified evidence in reviews')
            if any(not row.get(k,'').strip() for k in ('reviewer_id','rationale','codebook_version')):
                raise ValueError('Blank worksheet is not an independent review')
            if row['priority_review'] not in ('0','1','unknown') or row['source_supported'] not in ('yes','no','unknown') or row['locator_checked']!='yes':
                raise ValueError('Explicit labels and verified locators required')
            if row['source_supported']!='yes' and row['priority_review']!='unknown':
                raise ValueError('Unsupported/uncertain source units cannot supply known priority labels')
            lookup[rid]=row
        if not lookup:raise ValueError('No reviews supplied')
        if review_plan is not None and set(lookup)!=expected_ids:
            raise ValueError('Worksheet must cover exactly the locked review phase')
        if len(lookup)!=len({expected[i]['text_sha256'] for i in lookup}):
            raise ValueError('Review each exact text group once; duplicate appearances must not inflate agreement')
        people={r['reviewer_id'] for r in rows}
        if len(people)!=1:raise ValueError('One reviewer identity per independent worksheet')
        identities.append(next(iter(people)));reviews.append(lookup)
    if identities[0]==identities[1]:raise ValueError('Distinct independent reviewers required')
    a,b=reviews
    if set(a)!=set(b):raise ValueError('Review worksheets must cover the same evidence IDs')
    versions={r['codebook_version'] for rows in reviews for r in rows.values()}
    if len(versions)!=1:raise ValueError('Reviewers must use the same codebook version')
    # Require one review per unique text; do not score a cherry-picked matching subset.
    if {expected[i]['text_sha256'] for i in a}!={expected[i]['text_sha256'] for i in expected_ids}:
        raise ValueError('Incomplete evidence coverage')
    known=[i for i in sorted(a) if a[i]['priority_review']!='unknown' and b[i]['priority_review']!='unknown']
    ya=[int(a[i]['priority_review']) for i in known];yb=[int(b[i]['priority_review']) for i in known]
    import math
    kappa=float(cohen_kappa_score(ya,yb,labels=[0,1])) if known and len(set(ya+yb))>1 else None
    if kappa is not None and not math.isfinite(kappa):kappa=None
    result={'kind':'independent_pia_priority_agreement','units':len(a),'both_known':len(known),
        'phase':phase,'review_plan_sha256':plan_hash,
        'unknown_in_either':len(a)-len(known),'kappa':kappa,
        'agreement_known':sum(x==y for x,y in zip(ya,yb))/len(known) if known else None,
        'disagreement_ids':[i for i in sorted(a) if a[i]['priority_review']!=b[i]['priority_review']],
        'review_sha256':[digest_bytes(Path(p).read_bytes()) for p in (reviewer_a,reviewer_b)],
        'claim':'Agreement on priority only; no adjudication, control correctness or usability inferred'}
    if output.exists():raise FileExistsError(output)
    write_json(output,result);return result


def prepare_guided_pia_review(collection, output, seed=42, pilot_per_source=5):
    """Readable blank forms, with label-blind pilot/main partition fixed up front."""
    import random
    collection,output=Path(collection),Path(output)
    verify_pia_collection(collection)
    records=read_json(collection/'records.json');manifest=read_json(collection/'manifest.json')
    if output.exists():raise FileExistsError(output)
    if pilot_per_source<1:raise ValueError('Positive pilot size required')
    unique={r['text_sha256']:r for r in reversed(records)}
    units=sorted(unique.values(),key=lambda r:r['id'])
    rng=random.Random(seed);pilot=[]
    for sid in sorted({r['source_id'] for r in units}):
        rows=[r for r in units if r['source_id']==sid]
        if len(rows)<=pilot_per_source:raise ValueError('Pilot must leave main units for every source')
        pilot.extend(rng.sample([r['id'] for r in rows],pilot_per_source))
    pilot=set(pilot);all_ids={r['id'] for r in units};main=all_ids-pilot
    output.mkdir(parents=True)
    plan={'kind':'pia_blind_review_plan','created_utc':datetime.now(timezone.utc).isoformat(),
        'records_sha256':manifest['records_sha256'],'collection_sha256':digest_bytes((collection/'manifest.json').read_bytes()),
        'seed':seed,'selection':'Label-blind sampling within source, before annotation; no model outputs used',
        'pilot_per_source':pilot_per_source,'pilot_ids':sorted(pilot),'main_ids':sorted(main),
        'completed_annotations':0,'note':'Discuss pilot only; freeze codebook before independent main review. Exclude pilot from primary agreement.'}
    write_json(output/'review_plan.json',plan)
    context_fields=['phase','source_id','source_url','document_type','domains','heading','locator','text','previous_text','next_text','all_source_appearances']
    by_source={sid:[r for r in records if r['source_id']==sid] for sid in {r['source_id'] for r in records}}
    readable={}
    for r in units:
        neighbors=by_source[r['source_id']];idx=next(i for i,v in enumerate(neighbors) if v['id']==r['id'])
        readable[r['id']]={**{k:r[k] for k in ('source_id','source_url','document_type','heading','locator','text')},
            'domains':';'.join(r['domains']),'previous_text':neighbors[idx-1]['text'] if idx else '',
            'next_text':neighbors[idx+1]['text'] if idx+1<len(neighbors) else '',
            'all_source_appearances':';'.join(v['id']+' @ '+v['locator'] for v in records if v['text_sha256']==r['text_sha256'])}
    for phase,ids in [('pilot',pilot),('main',main)]:
        for reviewer in ('a','b'):
            with (output/f'reviewer-{reviewer}-{phase}.csv').open('w',encoding='utf-8-sig',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=REVIEW_FIELDS+context_fields);writer.writeheader()
                for r in units:
                    if r['id'] in ids:
                        writer.writerow({'evidence_id':r['id'],'text_sha256':r['text_sha256'],
                                         'phase':phase,**readable[r['id']]})
    with (output/'adjudication-blank.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['evidence_id','phase','final_source_supported','final_priority_review','final_threat_labels',
                'final_control_ids','adjudicator_id','reason','codebook_version','reviewer_a_file_sha256','reviewer_b_file_sha256']
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader()
        for r in units:writer.writerow({'evidence_id':r['id'],'phase':'pilot' if r['id'] in pilot else 'main'})
    write_guided_evidence_reader(collection,output)
    return {'status':'blank_guided_workpack_ready','pilot_units':len(pilot),'main_units':len(main),'completed_annotations':0}


def write_guided_evidence_reader(collection, workpack):
    """Readable local document only; no predictions, proposed labels or mappings."""
    from html import escape
    collection,workpack=Path(collection),Path(workpack)
    verify_pia_collection(collection)
    path=workpack/'evidence-reader.md'
    if path.exists():raise FileExistsError(path)
    plan=read_json(workpack/'review_plan.json');records=read_json(collection/'records.json')
    index={r['id']:r for r in records}
    chunks=['# Local source reader for independent PIA annotation\n',
            'Original collected text and observed context only. No suggested labels. Full text stays local. Discuss only pilot IDs during pilot.\n']
    for phase in ('pilot','main'):
        chunks.append(f'## {phase.upper()}\n')
        for rid in plan[f'{phase}_ids']:
            r=index[rid];neighbors=[v for v in records if v['source_id']==r['source_id']]
            i=next(i for i,v in enumerate(neighbors) if v['id']==rid)
            chunks.extend([f'### {rid}\n',f"Source: {r['source_url']}\n",f"Locator: {r['locator']} | Heading: {escape(r['heading'])}\n",
                           '**Target text**\n','> '+escape(r['text'])+'\n','**Previous context**\n',
                           '> '+escape(neighbors[i-1]['text'] if i else '[Document start]')+'\n',
                           '**Next context**\n','> '+escape(neighbors[i+1]['text'] if i+1<len(neighbors) else '[Document end]')+'\n'])
    path.write_text('\n'.join(chunks),encoding='utf-8')
    return path


def build_pia_candidates(collection, proposals, catalog, catalog_sha256, output):
    """Validate proposed evidence-flow-control links, without validating their meaning."""
    from .catalog import load_controls
    collection,output=Path(collection),Path(output)
    verify_pia_collection(collection)
    manifest=read_json(collection/'manifest.json');records=read_json(collection/'records.json')
    if manifest.get('kind')!='public_pia_evidence_collection' or manifest.get('synthetic_records')!=0:
        raise ValueError('Real public evidence required')
    if fingerprint(records)!=manifest['records_sha256']:raise ValueError('Evidence checksum mismatch')
    controls=load_controls(Path(catalog),catalog_sha256)
    result=[]
    for proposal in read_json(proposals):
        matches=[r for r in records if r['source_id']==proposal['source_id'] and proposal['anchor'] in r['text']]
        if len(matches)!=1:raise ValueError(f"Evidence anchor must resolve uniquely: {proposal['id']}")
        r=matches[0]
        if proposal['domain'] not in r['domains']:raise ValueError('Domain not supported by source registry')
        if any(cid not in controls for cid in proposal['control_candidates']):raise ValueError('Unknown OSCAL control ID')
        result.append({**proposal,'evidence_id':r['id'],'evidence_text_sha256':r['text_sha256'],
            'source_url':r['source_url'],'source_sha256':r['source_sha256'],'locator':r['locator'],
            'heading':r['heading'], 'evidence_kind':r['document_type'],
            'control_titles':{cid:controls[cid]['title'] for cid in proposal['control_candidates']},
            'mapping_status':'analyst_proposal_unreviewed','source_claim_status':'documented_claim_not_runtime_observation',
            'independent_review':None,'validated_threat_coverage':None,'validated_control_coverage':None,
            'implementation_evidence':None,'residual_risk':None,'usability':None})
    if output.exists():raise FileExistsError(output)
    write_json(output,{'kind':'source_grounded_pia_candidates','collection_sha256':digest_bytes((collection/'manifest.json').read_bytes()),
        'proposal_sha256':digest_bytes(Path(proposals).read_bytes()),'oscal_sha256':catalog_sha256,
        'cases':result,'structural_links_checked':len(result),'independently_validated_cases':0,
        'limitation':'Anchor/hash/control-ID checks establish structural traceability only; source accuracy, threat/control relevance and guidance require independent review.'})
    return {'status':'source_grounded_candidates_awaiting_review','cases':len(result)}
