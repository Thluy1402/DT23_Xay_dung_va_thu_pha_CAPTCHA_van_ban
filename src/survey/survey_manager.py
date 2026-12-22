"""Score a consented trial in server memory (AI-assisted draft)."""
from pathlib import Path
from src.common.contracts import Row, HEADERS, normalize, validate, validate_table
from src.survey.storage import read_table


def submit(trial: Row, answer: str, manifest: Path, common: Path) -> Row:
    if trial.get('consent') != 'true':
        raise ValueError('Consent required')
    data = read_table(manifest, 'manifest')
    selection = read_table(common, 'common')
    return score(trial, answer, data, selection)


def score(trial, answer, data, selection):
    if trial.get('consent') != 'true':
        raise ValueError('Consent required')
    validate_table(selection, 'common', data)
    index = {r['sample_id']: r for r in data}
    sample = trial.get('sample_id')
    if sample not in {r['sample_id'] for r in selection}:
        raise ValueError('Sample outside common')
    if trial.get('level') != index[sample]['level']:
        raise ValueError('Level mismatch')
    value = normalize(answer)
    row = {k: trial[k] for k in HEADERS['human'] if k in trial}
    row.update(method='Human', status='answered' if value else 'blank', correct=str(int(value == index[sample]['label'])))
    return validate(row, 'human')



def elapsed_ms(start_ns: int, end_ns: int) -> float:
    if end_ns < start_ns:
        raise ValueError('Invalid clock interval')
    return (end_ns - start_ns) / 1_000_000
