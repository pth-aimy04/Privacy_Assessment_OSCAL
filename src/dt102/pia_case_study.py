"""Reproducible descriptive PIA case studies; never create training labels."""
from collections import Counter
from pathlib import Path
from .io import read_json, write_json, digest_bytes, fingerprint
from .pia_evidence import verify_pia_collection, resolve_pia_candidates
from .research_scope import load_research_scope


def build_pia_case_study(collection, raw_directory, proposals, analysis, catalog, catalog_sha256, output):
    collection,output=Path(collection),Path(output)
    if output.exists():raise FileExistsError(output)
    scope=load_research_scope()
    integrity=verify_pia_collection(collection,raw_directory)
    sources=read_json(collection/'manifest.json')
    source_index={s['id']:s for s in sources['sources']}
    links=resolve_pia_candidates(collection,proposals,catalog,catalog_sha256)
    interpretations=read_json(analysis)
    if interpretations.get('kind')!='descriptive_pia_case_analysis':raise ValueError('Descriptive case analysis required')
    entries=interpretations['cases'];by_id={v['id']:v for v in entries}
    if len(by_id)!=len(entries) or set(by_id)!={v['id'] for v in links['cases']}:
        raise ValueError('Case analysis must match source-grounded cases exactly')
    cases=[]
    for link in links['cases']:
        notes=by_id[link['id']]
        if set(notes['threat_conditions'])!=set(link['candidate_threats']) or any(not str(v).strip() for v in notes['threat_conditions'].values()):
            raise ValueError('Every threat hypothesis needs explicit conditional reasoning')
        if not notes['source_statement'].strip() or not notes['open_questions']:
            raise ValueError('Documented statement and unknowns required')
        control_notes=[]
        for cid in link['control_candidates']:
            note=interpretations['control_analysis'].get(cid)
            if not note or not note.get('reason') or not note.get('evidence_needed'):
                raise ValueError('Every candidate control needs rationale and missing implementation evidence')
            control_notes.append({'id':cid,'catalog_title':link['control_titles'][cid],
                'analyst_rationale':note['reason'],'evidence_needed':note['evidence_needed'],
                'relevance_independently_evaluated':False,'implementation_verified':False,'effectiveness_verified':False})
        source=source_index[link['source_id']]
        cases.append({'id':link['id'],'title':notes['title'],'domain':link['domain'],
            'documented_statement':notes['source_statement'],
            'evidence':{k:link[k] for k in ('evidence_id','evidence_text_sha256','source_url','source_sha256','locator','heading','evidence_kind')},
            'publisher':source['publisher'],'system_provider':source['system_provider'],
            'source_id':link['source_id'],'source_metadata_version':source['document_version'],
            'source_collected_utc':source['collected_utc'],
            'analytical_flow':link['flow'],'data_subject':link['data_subject'],
            'threat_hypotheses':[{'type':name,'conditional_reasoning':reason,'status':'analyst_hypothesis_not_training_label'}
                                 for name,reason in notes['threat_conditions'].items()],
            'candidate_controls':control_notes,'open_questions':notes['open_questions'],
            'candidate_user_guidance':link['user_guidance'],'guidance_evaluation':'not_assessed',
            'residual_risk':{'status':'unknown','reason':'No deployment/mitigation-effectiveness observations'},
            'case_status':'descriptive_case_study_not_labeled_benchmark'})
    domain_counts=dict(Counter(c['domain'] for c in cases))
    if set(domain_counts)!=set(scope['pia']['domains']):raise ValueError('Case study must cover all three DT102 domains')
    result={'kind':'evidence_based_pia_case_study','research_scope_version':scope['version'],
        'training_data':False,'new_supervised_labels':0,'selection':interpretations['selection'],
        'cases':cases,'structural_integrity':{'raw_snapshot_reextraction':'passed','source_locator_and_text_hash':'passed',
            'oscal_identifier_and_title':'passed','case_count':len(cases),'cases_by_domain':domain_counts,
            'available_source_documents':len(sources['sources']),'source_documents_used':len({c['source_id'] for c in cases}),
            'registered_sources_not_downloaded':sources['failed_sources'],
            'interpretation':'Integrity counts describe the selected material, not validated threat/control coverage'},
        'not_evaluated':scope['pia']['not_evaluated'],
        'limitations':['Purposive vendor-document selection, no incidence or population estimates',
            'Published statements are not runtime observations','Analytical flows/threats/control relevance are not independently validated',
            'No new labels, harm classifier, human agreement or usability study',
            'OneDrive is available supporting material but not used by the six selected case chains',
            'Institutional PIA sources that could not be downloaded are excluded rather than reconstructed']}
    output.mkdir(parents=True)
    write_json(output/'case_study.json',result)
    lines=['# Case study PIA có bằng chứng\n',
        'Phạm vi: video meeting, BYOD và cloud storage. Đây là phân tích mô tả các tuyên bố trong tài liệu công khai, không tạo nhãn huấn luyện hoặc dự đoán rủi ro.\n',
        'Sáu case được chọn có chủ đích, hai case mỗi miền. Bốn tài liệu đã tải; ba tài liệu được dùng trong các chuỗi case. Hai nguồn agency chưa tải được không được thay bằng dữ liệu dựng. Không suy tỷ lệ sự cố hoặc mức an toàn của toàn bộ nhà cung cấp.\n',
        'Kiểm tra được: byte snapshot, trích xuất lại, locator/text hash và control ID/title trong catalog OSCAL. Chưa đo: độ đúng mapping độc lập, threat/control recall, hiệu lực controls, residual risk và usability.\n',
        '## Liên hệ với thực nghiệm native\n',
        'MAPP/OPP-115 cung cấp nhãn gốc cho nhận diện category. Case study này là tuyến phân tích riêng: không chuyển category hoặc output mô hình thành threat/risk gold labels, không dùng case để tune mô hình hoặc ngưỡng.\n']
    for c in cases:
        e=c['evidence'];flow=c['analytical_flow']
        lines.extend([f"## {c['id']} — {c['title']}\n",f"Nguồn: [{c['publisher']}]({e['source_url']}); {e['locator']}; evidence `{e['evidence_id']}`.\n",
            f"Source SHA256: `{e['source_sha256']}`. Text SHA256: `{e['evidence_text_sha256']}`.\n",
            '**Tuyên bố được tài liệu mô tả:** '+c['documented_statement']+'\n',
            '**Luồng phân tích và điều kiện:**\n',
            f"- Actor/recipient: {flow['from']} → {flow['to']}.\n- Dữ liệu: {flow['data']}.\n- Mục đích/phạm vi: {flow['purpose']}.\n- Trust boundary: {flow['trust_boundary']}.\n- Điều kiện: {flow['condition']}.\n",
            '**Threat hypotheses — suy luận có điều kiện, chưa là ground truth:**\n'])
        lines.extend(f"- {v['type']}: {v['conditional_reasoning']}\n" for v in c['threat_hypotheses'])
        lines.append('**Control tham chiếu — ID hợp lệ chưa chứng minh relevance hoặc hiệu lực:**\n')
        lines.extend(f"- {v['id']} — {v['catalog_title']}: {v['analyst_rationale']} Cần thêm: {v['evidence_needed']}\n" for v in c['candidate_controls'])
        lines.append('**Thông tin chưa biết:**\n');lines.extend('- '+v+'\n' for v in c['open_questions'])
        lines.extend(['**Hướng dẫn ứng viên:** '+c['candidate_user_guidance']+' Chưa đánh giá với người dùng.\n',
                      '**Residual risk:** unknown; chưa có bằng chứng triển khai và hiệu lực giảm thiểu.\n'])
    (output/'README.md').write_text('\n'.join(lines),encoding='utf-8',newline='\n')
    inputs={'collection_manifest':digest_bytes((collection/'manifest.json').read_bytes()),
            'proposals':digest_bytes(Path(proposals).read_bytes()),'analysis':digest_bytes(Path(analysis).read_bytes()),
            'catalog':catalog_sha256,'scope':fingerprint(scope)}
    manifest={'kind':'pia_case_study_manifest','training_data':False,'new_supervised_labels':0,'input_sha256':inputs,
        'code_sha256':{Path(p).name:digest_bytes(Path(p).read_bytes()) for p in
                       (__file__,Path(__file__).with_name('pia_evidence.py'),Path(__file__).with_name('research_scope.py'))},
        'artifact_sha256':{name:digest_bytes((output/name).read_bytes()) for name in ('case_study.json','README.md')},
        'case_count':len(cases),'raw_snapshot_reextraction':integrity['raw_snapshots_reextracted']}
    write_json(output/'manifest.json',manifest)
    return {'status':'descriptive_case_study_completed','cases':len(cases),'new_supervised_labels':0}
