"""Validate provenance before grouping by method and difficulty."""
import hashlib
import json
from pathlib import Path

from src.common.contracts import LEVELS, validate_table
from src.common.utils import dataset_identity, require_same_dataset
from src.survey.storage import read_table, write_table
from src.evaluation.metrics import FIELDS, summarize


def load_results(path, method, identity, data, selection):
    meta = json.loads(path.with_suffix('.metadata.json').read_bytes())
    if not isinstance(meta, dict):
        raise ValueError('Invalid result metadata')
    nested = 'dataset_identity' in meta
    require_same_dataset(identity, meta.get('dataset_identity', meta))
    if meta.get('method', method) != method or (nested and not meta.get('run_id')):
        raise ValueError('Invalid run metadata')
    if nested or 'results_csv_sha256' in meta:
        if meta.get('results_csv_sha256') != hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError('Result checksum mismatch')
    schema = 'human' if method == 'Human' else 'machine'
    rows = read_table(path, schema)
    validate_table(rows, schema, data, selection)
    if any(r['method'] != method for r in rows):
        raise ValueError('Wrong method')
    if method != 'Human' and len({r['run_id'] for r in rows}) > 1:
        raise ValueError('Select one run')
    if method != 'Human' and 'run_id' in meta and any(r['run_id'] != meta['run_id'] for r in rows):
        raise ValueError('Run ID mismatch')
    return rows


def aggregate(data, selection, results, sessions):
    ids = {r['sample_id'] for r in selection}
    test = [r for r in data if r['split'] == 'test']
    full, shared = [], []
    for method in ('Human', 'OCR', 'CNN'):
        rows = results.get(method, [])
        if method == 'Human':
            slots = {}
            for r in rows:
                if sessions.get(r['session_id']) != r['participant_id']:
                    raise ValueError('Unknown session')
                key = (r['session_id'], r['sample_id'])
                if key not in slots or slots[key]['status'] == 'technical_error':
                    slots[key] = r
            rows = list(slots.values())
        for level in LEVELS:
            group = [r for r in rows if r['level'] == level]
            samples = {r['sample_id'] for r in test if r['level'] == level}
            if method != 'Human':
                full.append(summarize(group, method, level, len(samples), 0))
            expected = len(samples & ids) * (len(sessions) if method == 'Human' else 1)
            shared.append(summarize([r for r in group if r['sample_id'] in ids],
                                    method, level, expected, 0))
    return full, shared


def compare(manifest: Path, common: Path, human: Path, ocr: Path, cnn: Path,
            sessions: dict[str, str], root: Path) -> tuple[Path, Path]:
    identity = dataset_identity('full')
    base = Path('data/captchas')
    if (manifest.resolve() != (base/'manifest.csv').resolve()
            or common.resolve() != (base/'common.csv').resolve()):
        raise ValueError('Use approved full references')
    data = read_table(manifest, 'manifest')
    selection = read_table(common, 'common')
    validate_table(selection, 'common', data)
    results = {method: load_results(path, method, identity, data, selection)
               for method, path in [('OCR', ocr), ('CNN', cnn), ('Human', human)]}
    full, shared = aggregate(data, selection, results, sessions)
    a, b = root/'full_test.csv', root/'common.csv'
    if a.exists() or b.exists():
        raise ValueError('Choose a new report directory')
    write_table(a, FIELDS, full)
    write_table(b, FIELDS, shared)
    return a, b
