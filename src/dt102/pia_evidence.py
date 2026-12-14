"""Public-document evidence collection, without fabricated risk/training labels.

Snapshots and complete extracted text remain local. An evidence unit is a source
paragraph (HTML) or physical PDF page, not an independent person or risk event.
"""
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
                    'analysis_status':'source_evidence_only_not_training_labels'})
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


def resolve_pia_candidates(collection, proposals, catalog, catalog_sha256):
    """Validate proposed evidence-flow-control links, without validating their meaning."""
    from .catalog import load_controls
    collection=Path(collection)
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
    return {'kind':'source_grounded_pia_candidates','collection_sha256':digest_bytes((collection/'manifest.json').read_bytes()),
        'proposal_sha256':digest_bytes(Path(proposals).read_bytes()),'oscal_sha256':catalog_sha256,
        'cases':result,'structural_links_checked':len(result),'independently_validated_cases':0,
        'limitation':'Anchor/hash/control-ID checks establish structural traceability only; source accuracy, threat/control relevance and guidance are not independently evaluated.'}


def build_pia_candidates(collection, proposals, catalog, catalog_sha256, output):
    """Compatibility helper for source links; not a new annotation workflow."""
    output=Path(output)
    if output.exists():raise FileExistsError(output)
    result=resolve_pia_candidates(collection,proposals,catalog,catalog_sha256)
    write_json(output,result)
    return {'status':'source_grounded_candidates_awaiting_review','cases':len(result)}
