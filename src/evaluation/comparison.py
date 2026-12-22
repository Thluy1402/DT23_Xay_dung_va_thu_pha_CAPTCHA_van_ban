"""Separate verified inputs from provisional on-screen statistics."""
import csv
import io
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from filelock import FileLock
from src.common.contracts import HEADERS, LEVELS, validate_table, validate_summary
from src.common.utils import dataset_identity, require_same_dataset
from src.survey.storage import read_table, write_table
from src.survey.bundle import digest, counters
from src.survey.ledger import uid
from src.evaluation.metrics import FIELDS, summarize
from src.evaluation.ocr_bundle import verify_ocr


def verified_input(body, meta, method, identity, data, selection, *, path=None, raw_metadata=None):
    """For OCR, caller snapshots are consistency assertions only."""
    if method == 'OCR':
        if path is None or raw_metadata is None:
            raise ValueError('OCR requires the complete on-disk bundle')
        return _read_machine(path, method, identity, data, selection,
                             expected=(body, raw_metadata, meta))[0]
    return _validate_rows(body, meta, method, identity, data, selection)


def _validate_rows(body, meta, method, identity, data, selection):
    if not isinstance(meta, dict) or meta.get('method') != method:
        raise ValueError('Wrong or absent method')
    require_same_dataset(identity, meta.get('dataset_identity', meta))
    if any(key in meta and meta[key] != value for key, value in identity.items()):
        raise ValueError('Conflicting metadata')
    if meta.get('results_csv_sha256') != digest(body):
        raise ValueError('Result checksum mismatch')
    schema = 'human' if method == 'Human' else 'machine'
    if schema == 'human':
        uid(meta.get('export_id'))
    elif not isinstance(meta.get('run_id'), str) or not re.fullmatch(
            r'[A-Za-z0-9_-]{1,64}', meta['run_id']):
        raise ValueError('Missing or invalid run')
    reader = csv.DictReader(io.StringIO(body.decode('utf-8'), newline=''), strict=True)
    if tuple(reader.fieldnames or ()) != HEADERS[schema]:
        raise ValueError('Invalid results header')
    rows = list(reader)
    validate_table(rows, schema, data, selection)
    if any(r['method'] != method or (schema == 'machine' and r['run_id'] != meta['run_id'])
           for r in rows):
        raise ValueError('Method or run mismatch')
    return rows


def _unique_keys(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError('Duplicate metadata key')
    return result


def _read_machine(path, method, identity, data, selection, *, expected=None):
    sidecar = path.with_suffix('.metadata.json')
    if path.is_symlink() or sidecar.is_symlink():
        raise ValueError('Redirected machine artifacts')
    raw = sidecar.read_bytes()
    meta = json.loads(raw, object_pairs_hook=_unique_keys)
    body = path.read_bytes()
    if expected is not None:
        csv_snapshot, raw_snapshot, supplied = expected
        if (body != csv_snapshot or raw != raw_snapshot
                or json.dumps(meta, sort_keys=True) != json.dumps(supplied, sort_keys=True)):
            raise ValueError('Caller snapshot differs from machine artifacts')
    rows = _validate_rows(body, meta, method, identity, data, selection)
    if method == 'OCR':
        verify_ocr(path, raw, body, meta, identity, rows, data)
    return rows, meta


def load_results(path, method, identity, data, selection):
    return _read_machine(path, method, identity, data, selection)[0]


def read_batch(path, identity, data, selection):
    if path.suffix == '.zip':
        with ZipFile(path) as z:
            files = z.infolist()
            if len(files) != 3 or sum(f.file_size for f in files) > 32_000_000:
                raise ValueError('Invalid survey archive')
            body, raw, roster = (z.read(n) for n in
                                 ('results.csv','results.metadata.json','sessions.json'))
    else:
        body = path.read_bytes()
        raw = path.with_suffix('.metadata.json').read_bytes()
        roster = path.with_name('sessions.json').read_bytes()
    meta = json.loads(raw)
    rows = verified_input(body, meta, 'Human', identity, data, selection)
    if digest(roster) != meta.get('sessions_sha256'):
        raise ValueError('Unverified session registry')
    reg = json.loads(roster)
    if not isinstance(reg, dict):
        raise ValueError('Invalid registry')
    sessions = {uid(k): uid(v) for k,v in reg.items()}
    if any(sessions.get(r['session_id']) != r['participant_id'] for r in rows):
        raise ValueError('Trial not registered')
    return rows, sessions, meta


def merge_batches(paths, identity, data, selection):
    """Union immutable sessions. Withdrawal counts are cumulative per deployment."""
    exports, registry, batches, origins, totals = {}, {}, {}, {}, {}
    for path in paths:
        rows, roster, meta = read_batch(path, identity, data, selection)
        counts = counters(meta)
        key = meta['export_id']
        if key in exports:
            if exports[key] != meta:
                raise ValueError('Conflicting export ID')
            continue
        if exports and ('legacy' in counts or 'legacy' in totals):
            raise ValueError('Re-export unscoped legacy archives before combining')
        exports[key] = meta
        grouped = {sid: {} for sid in roster}
        for row in rows:
            grouped[row['session_id']][row['trial_id']] = row
        for sid, pid in roster.items():
            if sid in registry:
                if (registry[sid] != pid or batches[sid] != grouped[sid]
                        or not origins[sid].intersection(counts)):
                    raise ValueError('Conflicting session snapshot')
                origins[sid].intersection_update(counts)
            else:
                registry[sid], batches[sid], origins[sid] = pid, grouped[sid], set(counts)
        for source, n in counts.items():
            totals[source] = max(totals.get(source, 0), n)
    merged = [r for batch in batches.values() for r in batch.values()]
    validate_table(merged, 'human', data, selection)
    return merged, registry, [{k:m[k] for k in ('export_id','results_csv_sha256','sessions_sha256')}
                               for m in exports.values()], totals


def eligible(rows, sessions, verified_people):
    # A coordinator supplies one anonymous code per distinct person, independently
    # of the random identifiers that Streamlit issues on each visit.
    from collections import defaultdict
    slots = defaultdict(set)
    for r in rows:
        sid = r['session_id']
        if sessions.get(sid) != r['participant_id']:
            return False
        if r['status'] in ('answered', 'blank'):
            slots[sid].add(r['sample_id'])
    return verified_counts({sid:len(slots[sid]) for sid in sessions}, sessions, verified_people)


def verified_counts(counts, sessions, verified_people):
    if (len(sessions) < 10 or set(verified_people) != set(sessions)
            or set(counts) != set(sessions) or sum(counts.values()) < 150
            or any(n != 15 for n in counts.values())):
        return False
    people = {uid(code) for code in verified_people.values()}
    return (len(set(sessions.values())) == len(sessions) == len(people)
            and people.isdisjoint(sessions) and people.isdisjoint(sessions.values()))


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


def publish(root, full, shared, audit, charts=False):
    """One rename publishes both tables and their provenance, or neither."""
    root = Path(root)
    root.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(root)+'.lock', timeout=5), TemporaryDirectory(dir=root.parent) as tmp:
        if root.exists() and (not root.is_dir() or any(root.iterdir())):
            raise ValueError('Choose a fresh report directory')
        stage = Path(tmp)/'report'
        hashes = {}
        for name, rows in [('full_test.csv', full), ('common.csv', shared)]:
            validate_summary(rows)
            path = stage/name
            write_table(path, FIELDS, rows)
            hashes[name] = digest(path.read_bytes())
            if charts:
                from src.evaluation.charts import plot
                plot(path, path.with_suffix('.png'))
        (stage/'report.json').write_text(json.dumps(dict(audit, checksums=hashes),
                                                    indent=2), encoding='utf-8')
        if root.exists():
            root.rmdir()  # Only the caller's empty target, never an existing report.
        stage.rename(root)
    return root/'full_test.csv', root/'common.csv'


def compare(manifest: Path, common: Path, human: Path, ocr: Path, cnn: Path,
            sessions: dict[str, str], root: Path, *, official=False,
            verified_people=None, charts=False) -> tuple[Path, Path]:
    identity = dataset_identity('full')
    base = Path('data/captchas')
    if (manifest.resolve() != (base/'manifest.csv').resolve()
            or common.resolve() != (base/'common.csv').resolve()):
        raise ValueError('Use approved full references')
    data = read_table(manifest, 'manifest')
    selection = read_table(common, 'common')
    validate_table(selection, 'common', data)
    results = {'Human': []}
    audit = dict(dataset_identity=identity, exports=[], machines={}, withdrawals=0)
    for method, path in [('OCR',ocr), ('CNN',cnn)]:
        results[method], meta = _read_machine(path, method, identity, data, selection)
        audit['machines'][method] = {k:meta[k] for k in ('method','run_id','results_csv_sha256')}
        if method == 'CNN':
            checkpoint = meta.get('checkpoint_sha256')
            details = meta.get('checkpoint')
            if (not isinstance(checkpoint, str) or not re.fullmatch('[0-9a-f]{64}', checkpoint)
                    or not isinstance(details, dict) or details.get('sha256') != checkpoint
                    or details.get('train_manifest_sha256') != identity['manifest_sha256']):
                raise ValueError('CNN checkpoint or training manifest mismatch')
            audit['machines'][method]['checkpoint_sha256'] = checkpoint
            if {r['sample_id'] for r in results[method]} != {
                    r['sample_id'] for r in data if r['split'] == 'test'}:
                raise ValueError('CNN test set mismatch')
    paths = human if isinstance(human, (tuple,list)) else [human]
    results['Human'], registry, audit['exports'], totals = merge_batches(
        paths, identity, data, selection)
    audit.update(withdrawals=sum(totals.values()), withdrawals_by_source=totals)
    if registry != sessions:
        raise ValueError('Coordinator registry mismatch')
    validate_table(results['Human'], 'human', data, selection)
    full, shared = aggregate(data, selection, results, sessions)
    ready = eligible(results['Human'], sessions, verified_people or {})
    if official and (not ready or any(int(r['missing']) or not int(r['valid']) for r in full+shared)):
        raise ValueError('Not eligible for an official report')
    audit.update(status='official' if official else 'preliminary', survey_eligible=ready)
    return publish(root, full, shared, audit, charts)
