"""Trusted WitnessBench configuration; no native engine imports."""
from config_schema import validate_engine_versions

SCHEMA_VERSION = '1.0.0'
BENCHMARK = 'witnessbench'
FIELDS = {'game_id', 'engine_versions'}
METRICS = {'levels_completed', 'win_levels', 'won', 'steps'}
PROFILES = {'board-text-v1'}
REDUCERS = {('family_macro', '1.0.0')}

CASES = {
    'tw08': 'tw', 'tw11': 'tw', 'tw12': 'tw', 'tw13': 'tw',
    'fv01': 'fv', 'fv02': 'fv', 'fv03': 'fv', 'fv04': 'fv',
}


def validate(value):
    validate_engine_versions(value['engine_versions'], {
        'arcengine': '0.9.3', 'numpy': '2.5.5', 'pyyaml': '6.0.4', 'Pillow': '13.0.0',
    })
    if value['game_id'] not in CASES or value['family'] != CASES[value['game_id']]:
        raise ValueError('unknown WitnessBench game')
