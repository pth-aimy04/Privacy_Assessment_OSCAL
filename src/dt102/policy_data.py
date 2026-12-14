"""Published policy corpora, native labels and label-blind provenance grouping.

No scenario generator, relabelling as risk, or synthetic experiment fallback.
"""
import ast
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from html.parser import HTMLParser
import io
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
import zipfile
import tempfile
import time
from urllib.request import Request, urlopen
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from .dataset import normalize
from .io import digest_bytes, fingerprint, write_json

MAPP_LABELS = ['First Party', 'Third Party']
OPP_LABELS = ['First Party Collection/Use', 'Third Party Sharing/Collection', 'User Choice/Control',
              'User Access, Edit and Deletion', 'Data Retention', 'Data Security', 'Policy Change',
              'Do Not Track', 'International and Specific Audiences', 'Other']
SOURCES = {
    'mapp': {'url': 'https://www.usableprivacy.org/static/data/MAPP_Corpus.zip', 'version': 'v1.0 / 2022-08-31',
             'sha256': '0b512e200a04dc26b234e2dbc612c05b8d53558f2e00cbf29385dc0f41b8a0fa',
             'citation': 'Arora et al., LREC 2022, A Tale of Two Regulatory Regimes'},
    'opp115': {'url': 'https://www.usableprivacy.org/static/data/OPP-115_v1_0.zip', 'version': 'v1.0 / 2016-07-10',
               'sha256': '305ccb1dddaaab5e12f49decf8b132844eb7fd31fce284650d77213e5d3e37e2',
               'citation': 'Wilson et al., ACL 2016, The Creation and Analysis of a Website Privacy Policy Corpus'},
}


def download_policy_archives(output):
    """Pinned public corpus download, bounded streaming, checked cache, no third-party scripts."""
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    items=[]
    for corpus, name in (('mapp','MAPP_Corpus.zip'),('opp115','OPP-115_v1_0.zip')):
        source=SOURCES[corpus];target=output/name;cached=target.exists()
        if cached:
            if digest_bytes(target.read_bytes())!=source['sha256']:
                raise ValueError(f'{corpus} cached archive checksum mismatch; preserve it and choose a new cache directory')
        else:
            temp_path=None
            try:
                started=time.monotonic()
                request=Request(source['url'],headers={'User-Agent':'DT102 academic corpus reproducibility'})
                with urlopen(request,timeout=20) as response, tempfile.NamedTemporaryFile(dir=output,prefix=name+'.',suffix='.part',delete=False) as stream:
                    temp_path=Path(stream.name)
                    while True:
                        if time.monotonic()-started>240:
                            raise TimeoutError('Corpus download exceeded 240 seconds')
                        chunk=response.read(1024*1024)
                        if not chunk:break
                        stream.write(chunk)
                if digest_bytes(temp_path.read_bytes())!=source['sha256']:
                    raise ValueError(f'{corpus} downloaded archive checksum mismatch')
                temp_path.rename(target)
            finally:
                if temp_path is not None and temp_path.exists():
                    temp_path.unlink()
        with zipfile.ZipFile(target) as archive:
            if archive.testzip() is not None:raise ValueError('Archive CRC mismatch')
        items.append({'corpus':corpus,'url':source['url'],'sha256':source['sha256'],'bytes':target.stat().st_size,
                      'cache_used':cached,'zip_crc_valid':True,'path':str(target),'verified_utc':datetime.now(timezone.utc).isoformat()})
    result={'kind':'pinned_real_policy_archives','sources':items,'terms':'Original readme governs research/teaching/scholarship and attribution/noncommercial use; no raw Git redistribution'}
    write_json(output/'policy-download-manifest.json',result)
    return result


class _PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)
    def handle_starttag(self, tag, attrs):
        if tag in ('br', 'p', 'li', 'div', 'h1', 'h2', 'h3'):
            self.parts.append(' ')
    def handle_endtag(self, tag):
        if tag in ('p', 'li', 'div', 'h1', 'h2', 'h3'):
            self.parts.append(' ')


def plain_text(text):
    parser = _PlainText(); parser.feed(text); parser.close()
    return ' '.join(''.join(parser.parts).split())


def _record(corpus, doc, sid, text, labels, url, archive_hash, locator, previous, following, source_split):
    host = (urlsplit(url).hostname or '').lower().removeprefix('www.')
    if not host:
        raise ValueError(f'Missing source URL/host in {doc}')
    return {'id': f'{corpus}:{doc}:{sid}', 'kind': 'published_policy_segment', 'corpus': corpus,
            'document_id': f'{corpus}:{doc}', 'segment_id': sid, 'language': 'en', 'policy_url': url,
            'provider_host': host, 'text': text, 'previous_text': previous, 'next_text': following,
            'text_sha256': digest_bytes(text.encode('utf-8')), 'labels': sorted(labels),
            'synthetic': False, 'annotation_origin': 'published_corpus', 'source_split': source_split,
            'annotation_locator': locator, 'archive_sha256': archive_hash,
            'scope': 'native data-practice label presence, not privacy harm/risk'}


def _metadata(corpus, path, records, readme, details):
    return {**SOURCES[corpus], 'corpus': corpus, 'archive_path': str(path),
            'archive_sha256': digest_bytes(Path(path).read_bytes()), 'readme_sha256': digest_bytes(readme),
            'readme_member': 'MAPP_Corpus/readme.txt' if corpus == 'mapp' else 'OPP-115/readme.txt',
            'rights': 'Research/teaching/scholarship; attribution/noncommercial conditions in original readme; raw not redistributed',
            'documents': len({r['document_id'] for r in records}), 'records': len(records),
            'labels': MAPP_LABELS if corpus == 'mapp' else OPP_LABELS,
            'label_counts': dict(Counter(label for r in records for label in r['labels'])), **details}


def import_mapp(path):
    path = Path(path); sha = digest_bytes(path.read_bytes()); records = []
    with zipfile.ZipFile(path) as z:
        for member in sorted(z.namelist()):
            if not member.startswith('MAPP_Corpus/English_consolidation/') or not member.endswith('.csv'):
                continue
            rows = list(csv.DictReader(io.StringIO(z.read(member).decode('utf-8-sig'))))
            text_member = member.replace('_consolidation/', '_sanitized_policies/').removesuffix('.csv') + '.txt'
            # Archive uses blank lines between newline-delimited segments. Verified against every CSV ID.
            segments = [line.strip() for line in z.read(text_member).decode('utf-8-sig').splitlines() if line.strip()]
            if [int(r['segment_id']) for r in rows] != list(range(1, len(segments) + 1)):
                raise ValueError(f'MAPP alignment mismatch: {member}')
            doc = Path(member).stem
            for i, row in enumerate(rows):
                labels = ast.literal_eval(row['category name'])
                if not isinstance(labels, list) or not set(labels) <= set(MAPP_LABELS):
                    raise ValueError(f'Unknown MAPP native labels: {member}')
                records.append(_record('mapp', doc, i+1, segments[i], labels, row['privacy_policy_link'], sha,
                    f'{member}#segment_id={i+1}', segments[i-1] if i else '',
                    segments[i+1] if i+1 < len(segments) else '', row['policy_type']))
        meta = _metadata('mapp', path, records, z.read('MAPP_Corpus/readme.txt'),
                         {'annotation_scheme': 'Original English consolidation; exhaustive per-segment category lists, [] = no annotated practice in this two-label taxonomy',
                          'excluded_language': 'German; not translated or included in English experiment'})
    return records, meta


def import_opp(path):
    path = Path(path); sha = digest_bytes(path.read_bytes()); records = []
    prefix = 'OPP-115/consolidation/threshold-0.5-overlap-similarity/'
    with zipfile.ZipFile(path) as z:
        for member in sorted(z.namelist()):
            if not member.startswith(prefix) or not member.endswith('.csv'):
                continue
            doc = Path(member).stem
            raw_segments = z.read(f'OPP-115/sanitized_policies/{doc}.html').decode('utf-8-sig').split('|||')
            segments = [plain_text(t) for t in raw_segments]
            rows = [r for r in csv.reader(io.StringIO(z.read(member).decode('utf-8-sig'))) if r]
            native = defaultdict(set)
            urls = set()
            for row in rows:
                if len(row) != 9:
                    raise ValueError(f'Invalid OPP CSV row: {member}')
                sid = int(row[4]); label = row[5]
                if sid < 0 or sid >= len(segments) or not segments[sid]:
                    raise ValueError(f'OPP alignment mismatch: {member}, segment {sid}')
                if label not in OPP_LABELS:
                    raise ValueError(f'Unknown OPP native label: {label}')
                native[sid].add(label)
                # Actual release puts date/URL differently from one prose description; verify by content.
                urls.update(v for v in row[7:9] if v.startswith(('https://', 'http://')))
            if len(urls) != 1:
                raise ValueError(f'OPP policy URL ambiguity: {member}: {urls}')
            url = next(iter(urls))
            for i, text in enumerate(segments):
                if not text:
                    continue
                records.append(_record('opp115', doc, i, text, native[i], url, sha,
                    f'{member}#zero_based_segment={i}', segments[i-1] if i else '',
                    segments[i+1] if i+1 < len(segments) else '', 'not_defined_by_original_corpus'))
        meta = _metadata('opp115', path, records, z.read('OPP-115/readme.txt'),
                         {'annotation_scheme': 'Union of native categories in published threshold-0.5-overlap-similarity consolidation; includes singleton practices, not majority-vote labels',
                          'span_task': 'Not performed; known span-index errors do not become invented extraction labels'})
    return records, meta


def validate_policy_records(records):
    errors, seen = [], set()
    if not isinstance(records, list) or not records:
        return ['Nonempty policy record list required']
    for r in records:
        if not isinstance(r, dict) or r.get('kind') != 'published_policy_segment' or r.get('synthetic') is not False:
            errors.append('Only published real policy segments allowed, no scenario/fixture fallback'); continue
        corpus = r.get('corpus')
        if corpus not in SOURCES or r.get('annotation_origin') != 'published_corpus':
            errors.append('Unknown published annotation provenance'); continue
        required = ('id', 'document_id', 'provider_host', 'policy_url', 'annotation_locator', 'archive_sha256', 'text')
        if any(not isinstance(r.get(k), str) or not r[k].strip() for k in required):
            errors.append('Missing policy provenance/text'); continue
        if r['id'] in seen:
            errors.append('Duplicate policy record ID')
        seen.add(r['id'])
        if digest_bytes(r['text'].encode('utf-8')) != r.get('text_sha256'):
            errors.append('Policy text checksum mismatch')
        allowed = MAPP_LABELS if corpus == 'mapp' else OPP_LABELS
        if not isinstance(r.get('labels'), list) or any(label not in allowed for label in r['labels']):
            errors.append('Invalid native label')
        if 'priority_review' in r:
            errors.append('Native practice annotations must not be relabelled as risk')
    return errors


def group_policy_records(records):
    """Group source hosts, URLs, exact/near full documents; remove cross-group repeated target text.

    This is not a verified corporate-parent mapping. Do not claim unseen-company generalization.
    """
    documents = {}
    for r in records:
        documents.setdefault(r['document_id'], []).append(r)
    docs = sorted(documents); parent = list(range(len(docs)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    def union(i, j):
        parent[find(j)] = find(i)
    seen = {}; texts = []
    for i, doc in enumerate(docs):
        rows = sorted(documents[doc], key=lambda r: r['segment_id'])
        text = normalize(' '.join(r['text'] for r in rows)); texts.append(text)
        url = urlsplit(rows[0]['policy_url'])
        canonical = urlunsplit((url.scheme.lower(), url.netloc.lower().removeprefix('www.'), url.path.rstrip('/'), '', ''))
        for key in (('host', rows[0]['provider_host']), ('url', canonical), ('fulltext', fingerprint(text))):
            if key in seen:
                union(i, seen[key])
            seen[key] = i
    near_pairs = []
    if len(docs) > 1:
        features = TfidfVectorizer(analyzer='char_wb', ngram_range=(5, 5), max_features=20000).fit_transform(texts)
        cosine = (features @ features.T).toarray()
        for i, j in zip(*np.where(np.triu(cosine, k=1) >= .95)):
            union(int(i), int(j)); near_pairs.append([docs[i], docs[j], float(cosine[i,j])])
    components = defaultdict(list)
    for i, doc in enumerate(docs):
        components[find(i)].append(doc)
    doc_groups = {doc: fingerprint(sorted(components[find(i)]))[:20] for i, doc in enumerate(docs)}
    occurrences = defaultdict(set)
    for r in records:
        occurrences[normalize(r['text'])].add(doc_groups[r['document_id']])
    repeated = {text for text, groups in occurrences.items() if len(groups) > 1}
    kept = [dict(r, group_id=doc_groups[r['document_id']]) for r in records if normalize(r['text']) not in repeated]
    return kept, {'documents': len(docs), 'groups': len(components), 'grouping': 'source host + policy URL + exact/near full-document text; corporate parents not verified',
                  'near_document_threshold': .95, 'near_document_pairs': near_pairs,
                  'cross_group_duplicate_texts_removed': len(repeated),
                  'cross_group_duplicate_records_removed': len(records)-len(kept),
                  'remaining_records': len(kept)}


def prepare_policies(mapp_path, opp_path, output):
    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    all_records, sources = [], []
    for importer, corpus, path in ((import_mapp, 'mapp', mapp_path), (import_opp, 'opp115', opp_path)):
        if digest_bytes(Path(path).read_bytes()) != SOURCES[corpus]['sha256']:
            raise ValueError(f'Pinned {corpus} archive checksum mismatch')
        with zipfile.ZipFile(path) as z:
            if z.testzip() is not None:
                raise ValueError('Archive CRC check failed')
        records, meta = importer(path)
        errors = validate_policy_records(records)
        if errors:
            raise ValueError(errors[:5])
        all_records.extend(records); sources.append(meta)
    records, groups = group_policy_records(all_records)
    output.mkdir(parents=True)
    write_json(output / 'records.json', records)
    for corpus in ('mapp', 'opp115'):
        write_json(output / f'{corpus}.json', [r for r in records if r['corpus'] == corpus])
    manifest = {'kind': 'real_policy_corpora', 'prepared_utc': datetime.now(timezone.utc).isoformat(),
                'sources': sources, 'group_audit': groups, 'records_sha256': fingerprint(records),
                'synthetic_records': 0, 'label_mapping': 'native categories, no cross-corpus risk mapping',
                'exclusions': ['MAPP German', 'packaging metadata', 'empty OPP segments', 'repeated segment targets across provenance groups'],
                'claims': 'English policy practice detection, historical corpus snapshots; not a runtime WFH/harm dataset'}
    write_json(output / 'manifest.json', manifest)
    return manifest
