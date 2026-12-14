from pathlib import Path
import pytest
from dt102.io import write_json,read_json
from dt102.research_pack import build_research_pack,load_pack_inputs


def test_presentation_refuses_mock_research_data_before_writing_figures(tmp_path):
    p=tmp_path/'prepared'
    write_json(p/'manifest.json',{'kind':'synthetic_fixture','synthetic_records':10})
    # Run files exist only to reach the real-data guard; never used as observations.
    for name in ('a','b'):write_json(tmp_path/name/'manifest.json',{})
    with pytest.raises(ValueError,match='Only real'):
        build_research_pack(p,tmp_path/'a',tmp_path/'b',tmp_path/'audit.json',tmp_path/'cases',tmp_path/'output')
    assert not (tmp_path/'output').exists()


def test_publication_output_cannot_overwrite_previous_assets(tmp_path):
    with pytest.raises(FileExistsError):
        build_research_pack('unused','unused','unused','unused','unused',tmp_path)


def test_real_pack_inputs_have_exact_bundle_count_and_no_pia_training_labels():
    prepared=Path('data/processed/policies-v1')
    if not prepared.exists():pytest.skip('Download/prepare actual corpora; never replace with synthetic observations')
    _,scope,_,_,records,a,case,_=load_pack_inputs(prepared,'results/real-policies-20261214-v1',
        'results/real-policies-capacity-20261214-v1','docs/implementation/followup-20261214/followup-audit.json','reports/pia-case-study-v1')
    assert len(records)==7736 and len(a['feature_and_resource_audit'])==120
    assert scope['pia']['training_data'] is False and case['new_supervised_labels']==0
    assert len(a['metrics'])==336
