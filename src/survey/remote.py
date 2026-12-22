"""Private deployment of the fixed Common set for DT23."""
import base64
import csv
import hashlib
import io
import json
import os
import secrets

from src.common.contracts import HEADERS, validate_table
from src.common.utils import require_same_dataset

BUNDLE_SHA256 = '13f59bc59f35ed4495c55667e54637396c03481e8f55b7e9f4d8671b9874dbfd'


def remote_references():
    blob = os.environ.get('DT23_IMAGES', '') + os.environ.get('DT23_IMAGES_2', '')
    if hashlib.sha256(blob.encode()).hexdigest() != BUNDLE_SHA256:
        raise ValueError('Unknown Common release')
    identity, data, images = json.loads(blob)
    require_same_dataset(identity, identity)
    common = [dict(sample_id=r['sample_id']) for r in data]
    validate_table(common, 'common', data)
    order = [r['sample_id'] for r in data]
    pngs = {key: base64.b64decode(image) for key, image in zip(order, images, strict=True)}
    return dict(identity=identity, data=data, common=common, order=order, images=pngs,
                index=dict(zip(order, data)), checks={k: hashlib.sha256(v).hexdigest()
                                                      for k,v in pngs.items()})


def database(action, session=None):
    import psycopg
    from psycopg.types.json import Jsonb
    try:
        with psycopg.connect(os.environ['DT23_DB'], connect_timeout=10) as db:
            db.execute('CREATE TABLE IF NOT EXISTS dt23_sessions '
                       '(id uuid PRIMARY KEY, release text NOT NULL, records jsonb NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS dt23_withdrawals '
                       '(release text PRIMARY KEY, total integer NOT NULL)')
            if action == 'withdraw':
                db.execute('INSERT INTO dt23_withdrawals VALUES (%s, 1) '
                           'ON CONFLICT (release) DO UPDATE SET total=dt23_withdrawals.total+1',
                           (BUNDLE_SHA256,))
            elif action == 'commit':
                rows = session['records']
                validate_table(rows, 'human', session['data'], session['common'])
                if (len(rows) != 15 or {r['sample_id'] for r in rows} != set(session['order'])
                        or any(r['session_id'] != session['session_id'] or
                               r['status'] == 'technical_error' for r in rows)):
                    raise ValueError('Invalid session')
                db.execute('INSERT INTO dt23_sessions VALUES (%s,%s,%s) ON CONFLICT DO NOTHING',
                           (session['session_id'], BUNDLE_SHA256, Jsonb(rows)))
                saved = db.execute('SELECT records FROM dt23_sessions WHERE id=%s AND release=%s',
                                   (session['session_id'], BUNDLE_SHA256)).fetchone()
                if not saved or saved[0] != rows:
                    raise ValueError('Session conflict')
            elif action == 'export':
                batches = db.execute('SELECT records FROM dt23_sessions WHERE release=%s ORDER BY id',
                                     (BUNDLE_SHA256,)).fetchall()
                count = db.execute('SELECT total FROM dt23_withdrawals WHERE release=%s',
                                   (BUNDLE_SHA256,)).fetchone()
                return [row for batch, in batches for row in batch], count[0] if count else 0
            else:
                raise ValueError('Unknown action')
    except psycopg.Error:
        raise OSError('Database unavailable') from None


def export_page(st):
    st.subheader('Xuất dữ liệu dành cho điều phối viên')
    key = st.text_input('Khóa xuất dữ liệu', type='password')
    expected = os.environ.get('DT23_EXPORT')
    if not expected or not secrets.compare_digest(key.encode(), expected.encode()):
        return
    ref = remote_references()
    rows, withdrawals = database('export')
    validate_table(rows, 'human', ref['data'], ref['common'])
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=HEADERS['human'])
    writer.writeheader()
    writer.writerows(rows)
    st.write(f'{len(rows)//15} phiên trên Render, {len(rows)} lượt, {withdrawals} lượt rút lui.')
    st.download_button('Tải CSV', stream.getvalue(), 'results.csv', 'text/csv')
    st.download_button('Tải metadata', json.dumps(ref['identity']), 'results.metadata.json',
                       'application/json')
