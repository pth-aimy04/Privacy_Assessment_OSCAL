"""Case-study integrity tests use collected public snapshots, never invented labels."""
from pathlib import Path
import subprocess
import sys
import pytest
from dt102.io import read_json,write_json
from dt102.research_scope import load_research_scope


def test_scope_refuses_new_supervised_pia_labels(tmp_path):
    scope=load_research_scope()
    scope['pia']['new_labels_allowed']=True
    write_json(tmp_path/'scope.json',scope)
    with pytest.raises(ValueError,match='PIA is descriptive'):
        load_research_scope(tmp_path/'scope.json')


def test_cli_exposes_case_study_and_refuses_annotation_commands():
    help_result=subprocess.run([sys.executable,'scripts/dt102.py','--help'],capture_output=True,text=True)
    assert help_result.returncode==0 and 'build-pia-case-study' in help_result.stdout
    assert 'prepare-guided-pia-review' not in help_result.stdout and 'evaluate-pia-reviews' not in help_result.stdout
    rejected=subprocess.run([sys.executable,'scripts/dt102.py','evaluate-pia-reviews'],capture_output=True,text=True)
    assert rejected.returncode==2 and 'invalid choice' in rejected.stderr


@pytest.fixture
def collection():
    p=Path('data/processed/pia-20261214-v2')
    if not p.exists():pytest.skip('Collect actual public snapshots first; never substitute mock case evidence')
    return p


def build(collection,output,analysis='configs/pia_case_analysis.json'):
    from dt102.catalog import CATALOG_SHA256
    from dt102.pia_case_study import build_pia_case_study
    return build_pia_case_study(collection,'data/raw/external/pia-20261214-v2',
        'configs/pia_candidate_proposals.json',analysis,'data/knowledge/oscal/catalog.json',CATALOG_SHA256,output)


def test_real_case_study_preserves_unknowns_and_cannot_be_native_training(collection,tmp_path):
    from dt102.policy_experiments import _require_real
    from dt102.io import digest_bytes
    result=build(collection,tmp_path/'case-study')
    assert result['cases']==6 and result['new_supervised_labels']==0
    data=read_json(tmp_path/'case-study/case_study.json')
    assert data['training_data'] is False
    assert data['structural_integrity']['cases_by_domain']=={'byod':2,'video_meeting':2,'cloud_storage':2}
    assert data['structural_integrity']['raw_snapshot_reextraction']=='passed'
    for c in data['cases']:
        assert 'priority_review' not in c and 'target' not in c and 'probability' not in c
        assert c['residual_risk']['status']=='unknown'
        assert all(v['effectiveness_verified'] is False for v in c['candidate_controls'])
    with pytest.raises(ValueError,match='Real policy'):_require_real(data['cases'])
    manifest=read_json(tmp_path/'case-study/manifest.json')
    for name,sha in manifest['artifact_sha256'].items():assert digest_bytes((tmp_path/'case-study'/name).read_bytes())==sha
    with pytest.raises(FileExistsError):build(collection,tmp_path/'case-study')


def test_case_study_rejects_unmatched_or_unreasoned_analysis(collection,tmp_path):
    notes=read_json('configs/pia_case_analysis.json');notes['cases'].pop()
    write_json(tmp_path/'analysis.json',notes)
    with pytest.raises(ValueError,match='match source-grounded cases'):
        build(collection,tmp_path/'out',tmp_path/'analysis.json')
    assert not (tmp_path/'out').exists()
    notes=read_json('configs/pia_case_analysis.json');notes['cases'][0]['threat_conditions']['Identifying']=''
    write_json(tmp_path/'analysis.json',notes)
    with pytest.raises(ValueError,match='conditional reasoning'):
        build(collection,tmp_path/'out',tmp_path/'analysis.json')
