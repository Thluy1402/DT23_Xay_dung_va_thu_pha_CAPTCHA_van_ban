"""Anonymous CSV storage (Quân scope; AI-assisted draft)."""
import csv
import os
import tempfile
from pathlib import Path
from filelock import FileLock
from src.common.contracts import HEADERS, Row, validate


def read_table(path: Path, schema: str) -> list[Row]:
    with path.open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != HEADERS[schema]:
            raise ValueError(f'{schema}: invalid header')
        return [validate(row, schema) for row in reader]


def write_table(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def save(record: Row, output: Path) -> str:
    row = validate(record, 'human')
    output.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(output) + '.lock'):
        rows = read_table(output, 'human') if output.exists() else []
        for old in rows:
            if old['trial_id'] == row['trial_id']:
                if old == row:
                    return row['trial_id']
                raise ValueError('Conflicting trial ID')
            if old['session_id'] == row['session_id']:
                if old['participant_id'] != row['participant_id']:
                    raise ValueError('Session mismatch')
                if old['sample_id'] == row['sample_id'] and old['status'] != 'technical_error' and row['status'] != 'technical_error':
                    raise ValueError('Duplicate valid trial')
        write_table(output, HEADERS['human'], rows + [row])
    return row['trial_id']


def withdraw(session_id: str, output: Path) -> None:
    if not output.parent.exists():
        return
    with FileLock(str(output) + '.lock'):
        if output.exists():
            rows = read_table(output, 'human')
            write_table(output, HEADERS['human'], [r for r in rows if r['session_id'] != session_id])


def commit_session(output, identity, records, manifest, common):
    """Legacy smoke only. Full releases must go through the ledger and ZIP export."""
    import json
    from src.common.contracts import validate_table
    from src.common.utils import require_same_dataset

    require_same_dataset(identity, identity)
    if identity.get('profile') != 'smoke':
        raise ValueError('Official writes require the transaction ledger')
    if (len(records) != 15 or len({r['session_id'] for r in records}) != 1
            or {r['sample_id'] for r in records} != {r['sample_id'] for r in common}
            or any(r['status'] == 'technical_error' for r in records)):
        raise ValueError('Incomplete session')
    output.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(output) + '.lock', timeout=5):
        meta = output.with_suffix('.metadata.json')
        if output.exists() or meta.exists():
            require_same_dataset(identity, json.loads(meta.read_bytes()))
        rows = read_table(output, 'human') if output.exists() else []
        prior = [r for r in rows if r['session_id'] == records[0]['session_id']]
        if prior == records:
            return
        if prior:
            raise ValueError('Session already recorded')
        validate_table(rows + records, 'human', manifest, common)
        if meta.exists():
            write_table(output, HEADERS['human'], rows + records)
            return
        with tempfile.TemporaryDirectory(dir=output.parent) as staging:
            candidate = Path(staging)/output.name
            write_table(candidate, HEADERS['human'], records)
            sidecar = candidate.with_suffix('.metadata.json')
            sidecar.write_text(json.dumps(identity), encoding='utf-8')
            os.replace(sidecar, meta)
            try:
                os.replace(candidate, output)
            except OSError:
                if not output.exists():
                    meta.unlink(missing_ok=True)
                raise


def count_withdrawal(output):
    path = output.with_name('withdrawals.csv')
    path.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(path) + '.lock', timeout=5):
        count = int(path.read_text().splitlines()[1]) if path.exists() else 0
        write_table(path, ['count'], [{'count': count + 1}])
