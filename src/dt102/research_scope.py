"""One explicit scope: published native labels plus descriptive PIA case studies."""
from pathlib import Path
from .io import read_json


def load_research_scope(path=None):
    path=Path(path) if path else Path(__file__).resolve().parents[2]/'configs/research_scope.json'
    scope=read_json(path)
    if scope.get('kind')!='dt102_research_scope':raise ValueError('Explicit DT102 research scope required')
    supervised,pia=scope['supervised'],scope['pia']
    if supervised['corpora']!=['mapp','opp115'] or supervised['targets']!='published_native_practice_categories':
        raise ValueError('Only published MAPP/OPP-115 native targets are in scope')
    if supervised['new_labels_allowed'] is not False or supervised['synthetic_experiments_allowed'] is not False:
        raise ValueError('New labels and simulated research experiments are out of scope')
    if pia['method']!='source_grounded_descriptive_case_study' or pia['training_data'] is not False or pia['new_labels_allowed'] is not False:
        raise ValueError('PIA is descriptive evidence, not supervised labels')
    return scope
