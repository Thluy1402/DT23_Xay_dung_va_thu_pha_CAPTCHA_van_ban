"""Durable decisions shared by local SQLite and hosted PostgreSQL."""
from contextlib import contextmanager
import hashlib
import json
import os
import sqlite3
from uuid import UUID

from src.common.contracts import validate_table
from src.common.utils import require_same_dataset


def uid(value):
    if not isinstance(value, str) or UUID(value).version != 4 or str(UUID(value)) != value:
        raise ValueError('Expected canonical UUID4')
    return value


@contextmanager
def transaction(path=None):
    if path is not None:
        path.parent.mkdir(exist_ok=True, parents=True)
        try:
            conn = sqlite3.connect(path, timeout=5)
            try:
                with conn:
                    conn.execute('BEGIN IMMEDIATE')
                    yield conn.execute
            finally:
                conn.close()
        except sqlite3.Error:
            raise OSError('Ledger unavailable') from None
    else:
        import psycopg
        try:
            with psycopg.connect(os.environ['DT23_DB'], connect_timeout=8,
                                 sslmode='require', prepare_threshold=None) as conn:
                conn.execute("SET LOCAL statement_timeout = '10s'")
                conn.execute("SELECT pg_advisory_xact_lock(230601)")
                yield lambda sql, args=(): conn.execute(sql.replace('?', '%s'), args)
        except psycopg.Error:
            raise OSError('Ledger unavailable') from None


def init(run):
    run('CREATE TABLE IF NOT EXISTS dt23_registry (token text PRIMARY KEY, '
        'release text NOT NULL, sid text UNIQUE, pid text, state text NOT NULL)')
    run('CREATE TABLE IF NOT EXISTS dt23_answers (sid text PRIMARY KEY, payload text NOT NULL)')
    run('CREATE TABLE IF NOT EXISTS dt23_sources (release text PRIMARY KEY, digest text NOT NULL)')


def token(sid):
    return hashlib.sha256(uid(sid).encode()).hexdigest()


def seed_legacy(run, release, groups):
    """Reconcile the immutable source and the ledger inside the same transaction."""
    digest = hashlib.sha256(json.dumps(groups, sort_keys=True).encode()).hexdigest()
    marker = run('SELECT digest FROM dt23_sources WHERE release=?', (release,)).fetchone()
    if marker and marker[0] != digest:
        raise ValueError('Legacy source changed; review before publication')
    for sid, rows in groups.items():
        if not rows:
            raise ValueError('Empty legacy session')
        pid = uid(rows[0]['participant_id'])
        if any((r['session_id'], r['participant_id']) != (sid, pid) for r in rows):
            raise ValueError('Unrecoverable legacy session')
        key = token(sid)
        if not marker:
            run("INSERT INTO dt23_registry VALUES (?,?,?,?,'confirmed')",
                (key, release, sid, pid))
            run('INSERT INTO dt23_answers VALUES (?,?)', (sid, json.dumps(rows)))
        entry = run("SELECT r.pid,a.payload FROM dt23_registry r JOIN dt23_answers a "
                    "ON a.sid=r.sid WHERE r.token=? AND r.release=? AND r.sid=? "
                    "AND r.state='confirmed'", (key, release, sid)).fetchone()
        if not entry or entry[0] != pid or json.loads(entry[1]) != rows:
            raise ValueError('Legacy ledger mismatch')
    if not marker:
        run('INSERT INTO dt23_sources VALUES (?,?)', (release, digest))


def transition(run, release, action, session):
    sid, pid = uid(session['session_id']), uid(session['participant_id'])
    key = token(sid)
    if action == 'begin':
        run("INSERT INTO dt23_registry VALUES (?,?,?,?,'open') ON CONFLICT DO NOTHING",
            (key, release, sid, pid))
    entry = run('SELECT state,sid,pid FROM dt23_registry WHERE token=? AND release=?',
                (key, release)).fetchone()
    if not entry:
        raise ValueError('Unknown session')
    state, registered, participant = entry
    if state == 'withdrawn':
        return state
    if (registered, participant) != (sid, pid):
        raise ValueError('Session identity mismatch')
    stored = run('SELECT payload FROM dt23_answers WHERE sid=?', (sid,)).fetchone()
    if state == 'confirmed':
        if not stored or (action in ('commit','status') and
                          json.loads(stored[0]) != session['records']):
            raise ValueError('Committed session needs review')
        return state
    if state != 'open' or stored:
        raise ValueError('Inconsistent transaction')
    if action in ('begin', 'status'):
        return 'open'
    if action == 'withdraw':
        run("UPDATE dt23_registry SET state='withdrawn', sid=NULL, pid=NULL WHERE token=?", (key,))
        return 'withdrawn'
    if action != 'commit':
        raise ValueError('Invalid action')
    rows = session['records']
    validate_table(rows, 'human', session['data'], session['common'])
    if (len(rows) != 15 or {r['sample_id'] for r in rows} != {r['sample_id'] for r in session['common']}
            or any((r['session_id'], r['participant_id']) != (sid, pid)
                   or r['status'] == 'technical_error' for r in rows)):
        raise ValueError('Incomplete session')
    run('INSERT INTO dt23_answers VALUES (?,?)', (sid, json.dumps(rows)))
    run("UPDATE dt23_registry SET state='confirmed' WHERE token=?", (key,))
    return 'confirmed'


def snapshot(run, release):
    records, sessions = [], {}
    entries = run("SELECT r.sid,r.pid,a.payload FROM dt23_registry r LEFT JOIN dt23_answers a "
                  "ON a.sid=r.sid WHERE r.release=? AND r.state='confirmed' ORDER BY r.sid",
                  (release,)).fetchall()
    for sid, pid, blob in entries:
        sessions[uid(sid)] = uid(pid)
        if blob is not None:
            batch = json.loads(blob)
            if any((r['session_id'], r['participant_id']) != (sid, pid) for r in batch):
                raise ValueError('Wrong session in ledger')
            records.extend(batch)
    withdrawn = run("SELECT count(*) FROM dt23_registry WHERE release=? AND state='withdrawn'",
                    (release,)).fetchone()[0]
    return records, sessions, withdrawn


def local(action, ref):
    from src.survey.storage import read_table
    path = ref['output']
    identity = ref['identity']
    require_same_dataset(identity, identity)
    release = identity['dataset_version']
    with transaction(path.with_suffix('.ledger.sqlite3')) as run:
        init(run)
        groups = {}
        if path.exists():
            require_same_dataset(identity, json.loads(path.with_suffix('.metadata.json').read_bytes()))
            rows = read_table(path, 'human')
            validate_table(rows, 'human', ref['data'], ref['common'])
            for row in rows:
                groups.setdefault(row['session_id'], []).append(row)
        seed_legacy(run, release, groups)
        if action == 'export':
            import csv
            rows, registry, total = snapshot(run, release)
            old = path.with_name('withdrawals.csv')
            if old.exists():
                with old.open(encoding='utf-8', newline='') as stream:
                    total += int(next(csv.DictReader(stream))['count'])
            return rows, registry, total
        return transition(run, release, action, ref)
