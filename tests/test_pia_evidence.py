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
