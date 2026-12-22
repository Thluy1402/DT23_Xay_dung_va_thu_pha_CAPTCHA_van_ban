"""Publish a single immutable Human export, containing no raw answers."""
import csv
import hashlib
import io
import json
from uuid import uuid4
from zipfile import ZipFile, ZIP_DEFLATED

from src.common.contracts import HEADERS, validate_table
from src.common.utils import require_same_dataset
from src.survey.ledger import uid


def digest(data):
    return hashlib.sha256(data).hexdigest()


def counters(meta):
    total = meta.get('withdrawals')
    sources = meta.get('withdrawals_by_source', {'legacy': total})
    if (type(total) is not int or not isinstance(sources, dict) or not sources
            or not sources.keys() <= {'local', 'render', 'legacy'}
            or any(type(n) is not int or n < 0 for n in sources.values())
            or sum(sources.values()) != total):
        raise ValueError('Invalid withdrawal counters')
    return sources


def human_bundle(ref, rows, sessions, withdrawals, *, sources=None):
    identity = ref['identity']
    require_same_dataset(identity, identity)
    validate_table(rows, 'human', ref['data'], ref['common'])
    registry = {uid(k): uid(v) for k, v in sessions.items()}
    if any(registry.get(r['session_id']) != r['participant_id'] for r in rows):
        raise ValueError('Unregistered trial')
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=HEADERS['human'], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    body = stream.getvalue().encode()
    roster = json.dumps(registry, sort_keys=True).encode()
    batch = str(uuid4())
    meta = dict(dataset_identity=identity, method='Human', export_id=batch,
                results_csv_sha256=digest(body), sessions_sha256=digest(roster),
                withdrawals=withdrawals)
    meta['withdrawals_by_source'] = {'local': withdrawals} if sources is None else sources
    counters(meta)
    output = io.BytesIO()
    with ZipFile(output, 'w', ZIP_DEFLATED) as archive:
        archive.writestr('results.csv', body)
        archive.writestr('sessions.json', roster)
        archive.writestr('results.metadata.json', json.dumps(meta))
    return batch, output.getvalue()
