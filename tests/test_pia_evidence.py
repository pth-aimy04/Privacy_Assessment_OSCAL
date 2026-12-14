"""Parser/guard unit tests use tiny artificial strings, never scientific records."""
import pytest
from dt102.pia_evidence import extract_document, prepare_pia_review, evaluate_pia_reviews
from dt102.io import write_json


def test_learn_parser_excludes_shell_and_preserves_short_list_items():
    raw=b'<main>navigation and toolbar<div class="content"><h1>Device visibility</h1><p>Device inventory includes:</p><ul><li>Device owner</li><li>Device serial number</li></ul><script>secret tracking</script></div>Feedback footer</main>'
    units,_=extract_document(raw,{'format':'html','url':'https://learn.microsoft.com/test'})
    texts=[u['text'] for u in units]
    assert 'Device owner' in texts and 'Device serial number' in texts
    assert not any('toolbar' in t or 'secret tracking' in t or 'Feedback footer' in t for t in texts)


def test_reject_access_error_and_nonpdf_instead_of_making_evidence():
    with pytest.raises(ValueError,match='No main'):
        extract_document(b'<html>Access Denied</html>',{'format':'html','url':'https://example.org'})
    with pytest.raises(ValueError,match='signature'):
        extract_document(b'<html>Not PDF</html>',{'format':'pdf'})


def test_collection_guard_refuses_fabricated_manifest(tmp_path):
    write_json(tmp_path/'manifest.json',{'kind':'synthetic_smoke','synthetic_records':1})
    write_json(tmp_path/'records.json',[])
    with pytest.raises(ValueError,match='Real'):
        prepare_pia_review(tmp_path,tmp_path/'review')


def test_blank_reviews_cannot_be_scored_as_human_agreement(tmp_path):
    # Local published collection is optional; no fake research corpus fallback.
    from pathlib import Path
    collection=Path('data/processed/pia-20261214-v2')
    if not collection.exists():pytest.skip('Collect public sources separately')
    prepare_pia_review(collection,tmp_path/'reviews')
    with pytest.raises(ValueError,match='Blank'):
        evaluate_pia_reviews(collection,tmp_path/'reviews/reviewer-a.csv',tmp_path/'reviews/reviewer-b.csv',tmp_path/'agreement.json')
    assert not (tmp_path/'agreement.json').exists()


def test_real_snapshot_reextraction_and_proposal_links_when_available(tmp_path):
    from pathlib import Path
    from dt102.pia_evidence import verify_pia_collection, build_pia_candidates
    from dt102.catalog import CATALOG_SHA256
    collection=Path('data/processed/pia-20261214-v2')
    if not collection.exists():pytest.skip('Collect public documents separately')
    checked=verify_pia_collection(collection,Path('data/raw/external/pia-20261214-v2'))
    assert checked['raw_snapshots_reextracted'] is True
    build_pia_candidates(collection,'configs/pia_candidate_proposals.json','data/knowledge/oscal/catalog.json',CATALOG_SHA256,tmp_path/'candidates.json')
    from dt102.io import read_json
    candidates=read_json(tmp_path/'candidates.json')
    assert candidates['independently_validated_cases']==0
    assert all(r['residual_risk'] is None and r['validated_control_coverage'] is None for r in candidates['cases'])


def test_real_candidate_builder_rejects_unknown_control(tmp_path):
    from pathlib import Path
    from dt102.pia_evidence import build_pia_candidates
    from dt102.catalog import CATALOG_SHA256
    from dt102.io import read_json
    collection=Path('data/processed/pia-20261214-v2')
    if not collection.exists():pytest.skip('Collect public documents separately')
    proposals=read_json('configs/pia_candidate_proposals.json')
    proposals[0]['control_candidates']=['AC-DOES-NOT-EXIST']
    write_json(tmp_path/'bad.json',proposals)
    with pytest.raises(ValueError,match='Unknown OSCAL'):
        build_pia_candidates(collection,tmp_path/'bad.json','data/knowledge/oscal/catalog.json',CATALOG_SHA256,tmp_path/'out.json')
    assert not (tmp_path/'out.json').exists()


def test_verify_rejects_text_tampering_even_when_file_exists(tmp_path):
    from pathlib import Path
    from dt102.pia_evidence import verify_pia_collection
    from dt102.io import read_json
    collection=Path('data/processed/pia-20261214-v2')
    if not collection.exists():pytest.skip('Collect public documents separately')
    write_json(tmp_path/'manifest.json',read_json(collection/'manifest.json'))
    records=read_json(collection/'records.json')
    records[0]['text']+=' altered evidence'
    write_json(tmp_path/'records.json',records)
    with pytest.raises(ValueError,match='checksum'):
        verify_pia_collection(tmp_path)


def test_guided_review_is_blank_reproducible_and_separates_pilot(tmp_path):
    import csv
    from pathlib import Path
    from dt102.pia_evidence import prepare_guided_pia_review
    from dt102.io import read_json
    collection=Path('data/processed/pia-20261214-v2')
    if not collection.exists():pytest.skip('Collect public documents separately')
    first=prepare_guided_pia_review(collection,tmp_path/'first')
    prepare_guided_pia_review(collection,tmp_path/'second')
    a=read_json(tmp_path/'first/review_plan.json');b=read_json(tmp_path/'second/review_plan.json')
    assert first['completed_annotations']==0
    assert a['pilot_ids']==b['pilot_ids'] and a['main_ids']==b['main_ids']
    assert len(a['pilot_ids'])==20 and len(a['main_ids'])==257
    assert not set(a['pilot_ids']) & set(a['main_ids'])
    with (tmp_path/'first/reviewer-a-main.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==257 and all(r['text'] and r['locator'] for r in rows)
    assert all(not r['reviewer_id'] and not r['priority_review'] for r in rows)
    with pytest.raises(ValueError,match='Blank'):
        evaluate_pia_reviews(collection,tmp_path/'first/reviewer-a-main.csv',tmp_path/'first/reviewer-b-main.csv',tmp_path/'score.json',tmp_path/'first/review_plan.json','main')
    with pytest.raises(ValueError,match='frozen review plan'):
        evaluate_pia_reviews(collection,tmp_path/'first/reviewer-a-main.csv',tmp_path/'first/reviewer-b-main.csv',tmp_path/'score.json',phase='main')
    with pytest.raises(FileExistsError):prepare_guided_pia_review(collection,tmp_path/'first')


def test_phase_agreement_unknowns_are_not_counted_as_binary_labels(tmp_path):
    # QA-only stub judgments on real source rows, confined to pytest tmp_path.
    # These are not human annotations and never enter research artifacts.
    import csv
    from pathlib import Path
    from dt102.pia_evidence import prepare_guided_pia_review
    collection=Path('data/processed/pia-20261214-v2')
    if not collection.exists():pytest.skip('Collect public documents separately')
    prepare_guided_pia_review(collection,tmp_path/'forms')
    for person in ('a','b'):
        p=tmp_path/'forms'/f'reviewer-{person}-main.csv'
        with p.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
        for r in rows:r.update(reviewer_id=f'QA_STUB_{person}',source_supported='unknown',priority_review='unknown',locator_checked='yes',rationale='Unit-test stub, not human annotation',codebook_version='QA_ONLY')
        with p.open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    out=evaluate_pia_reviews(collection,tmp_path/'forms/reviewer-a-main.csv',tmp_path/'forms/reviewer-b-main.csv',tmp_path/'score.json',tmp_path/'forms/review_plan.json','main')
    assert out['units']==257 and out['phase']=='main'
    assert out['both_known']==0 and out['kappa'] is None and out['agreement_known'] is None
