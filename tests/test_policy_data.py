"""Archive stubs below are unit-test inputs, never experimental data."""
import csv
import io
import zipfile
from pathlib import Path
import pytest


def write_mapp_stub(path, ids=(1, 2), categories=("[]", "['Third Party']")):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(['policy id', 'segment_id', 'category name', 'attribute name', 'value name', 'policy_type', 'privacy_policy_link', 'MAPP_59'])
    for i, cat in zip(ids, categories):
        writer.writerow([7, i, cat, '[]', '[]', 'TRAIN', 'https://example.org/privacy', 'False'])
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr('MAPP_Corpus/English_consolidation/7_app.csv', buf.getvalue())
        z.writestr('MAPP_Corpus/English_sanitized_policies/7_app.txt', 'First segment.\n\nSecond segment.\n')
        z.writestr('MAPP_Corpus/readme.txt', 'unit test only')


def test_mapp_one_based_alignment_and_published_labels(tmp_path):
    from dt102.policy_data import import_mapp
    p = tmp_path / 'mapp.zip'
    write_mapp_stub(p)
    records, meta = import_mapp(p)
    assert records[0]['text'] == 'First segment.'
    assert records[0]['labels'] == []
    assert records[1]['text'] == 'Second segment.'
    assert records[1]['labels'] == ['Third Party']
    assert records[0]['next_text'] == records[1]['text']
    assert all(r['annotation_origin'] == 'published_corpus' and r['synthetic'] is False for r in records)
    assert all('priority_review' not in r for r in records)


def test_mapp_misaligned_ids_refused(tmp_path):
    from dt102.policy_data import import_mapp
    p = tmp_path / 'bad.zip'
    write_mapp_stub(p, ids=(0, 1))
    with pytest.raises(ValueError, match='alignment'):
        import_mapp(p)


def test_opp_zero_based_html_segments_union_and_url_columns(tmp_path):
    from dt102.policy_data import import_opp
    p = tmp_path / 'opp.zip'
    s = io.StringIO();w = csv.writer(s)
    w.writerow(['C1', 'batch', 1, 999, 0, 'First Party Collection/Use', '{}', 'Not specified', 'https://example.org/privacy'])
    w.writerow(['2', 'batch', 2, 999, 0, 'Data Security', '{}', 'Not specified', 'https://example.org/privacy'])
    with zipfile.ZipFile(p, 'w') as z:
        z.writestr('OPP-115/consolidation/threshold-0.5-overlap-similarity/42_example.org.csv', s.getvalue())
        z.writestr('OPP-115/sanitized_policies/42_example.org.html', '<b>Notice</b><br>Text &amp; text|||Second text')
        z.writestr('OPP-115/readme.txt', 'unit test only')
    records, meta = import_opp(p)
    assert records[0]['text'] == 'Notice Text & text'
    assert set(records[0]['labels']) == {'First Party Collection/Use', 'Data Security'}
    assert records[0]['policy_url'] == 'https://example.org/privacy'
    assert records[1]['labels'] == []


def test_real_guard_rejects_old_scenario_and_modified_text(tmp_path):
    from dt102.policy_data import import_mapp, validate_policy_records
    p = tmp_path / 'mapp.zip';write_mapp_stub(p)
    records, _ = import_mapp(p)
    assert validate_policy_records(records) == []
    records[0]['text'] += ' altered'
    assert validate_policy_records(records)
    assert validate_policy_records([{'synthetic': True, 'priority_review': 1}])


def test_grouping_removes_repeated_segments_without_merging_every_policy(tmp_path):
    from dt102.policy_data import import_mapp, group_policy_records
    from dt102.io import digest_bytes
    p = tmp_path / 'mapp.zip';write_mapp_stub(p)
    records, _ = import_mapp(p)
    other = [dict(r, id=r['id']+'-other', document_id='other', provider_host='other.org', policy_url='https://other.org/p') for r in records]
    other[1]['text'] = 'Completely distinct statement in this other policy.'
    other[1]['text_sha256'] = digest_bytes(other[1]['text'].encode())
    grouped, report = group_policy_records(records + other)
    assert len(grouped) == 2
    assert report['cross_group_duplicate_records_removed'] == 2


def test_available_real_archives_align():
    from dt102.policy_data import import_mapp, import_opp
    root = Path('data/raw/external/2026-12-14')
    if not (root / 'OPP-115_v1_0.zip').exists():
        pytest.skip('Third-party archives are downloaded separately, not distributed in Git')
    mapp, mm = import_mapp(root / 'MAPP_Corpus.zip')
    opp, om = import_opp(root / 'OPP-115_v1_0.zip')
    assert len({r['document_id'] for r in mapp}) == 64
    assert len(mapp) == 3976
    assert len({r['document_id'] for r in opp}) == 115
    assert om['archive_sha256'] == '305ccb1dddaaab5e12f49decf8b132844eb7fd31fce284650d77213e5d3e37e2'
