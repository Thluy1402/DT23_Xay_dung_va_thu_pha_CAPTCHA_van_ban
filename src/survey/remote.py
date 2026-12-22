"""Private deployment of the fixed Common set for DT23."""
import base64
import hashlib
import json
import os
import secrets
import time
from datetime import datetime, timezone
from src.survey.bundle import human_bundle
from src.survey.ledger import init, seed_legacy, transaction, transition, snapshot

from src.common.contracts import validate_table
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
    ref = remote_references()
    release = BUNDLE_SHA256
    with transaction() as run:
        init(run)
        groups = {}
        if run("SELECT to_regclass('public.dt23_sessions')").fetchone()[0]:
            entries = run('SELECT id,records FROM dt23_sessions WHERE release=?',
                          (release,)).fetchall()
            groups = {str(sid): rows for sid, rows in entries}
            if len(groups) != len(entries):
                raise ValueError('Duplicate legacy session')
            validate_table([r for batch in groups.values() for r in batch],
                           'human', ref['data'], ref['common'])
        seed_legacy(run, release, groups)
        if action == 'export':
            rows, sessions, count = snapshot(run, release)
            if run("SELECT to_regclass('public.dt23_withdrawals')").fetchone()[0]:
                old = run('SELECT total FROM dt23_withdrawals WHERE release=?', (release,)).fetchone()
                count += old[0] if old else 0
            return rows, sessions, count
        if action == 'begin' and not enrollment_open():
            raise ValueError('Enrollment paused')
        return transition(run, release, action, session)


def enrollment_open():
    end = datetime(2027, 1, 20, tzinfo=timezone.utc)
    return os.getenv('DT23_OPEN') == '1' and datetime.now(timezone.utc) < end


def access(st, admin=False):
    # A shared URL never grants access. Old query-string invitations are retired.
    key = 'DT23_EXPORT' if admin else 'DT23_INVITE_V2'
    secret = os.getenv(key, '')
    if len(secret) < 32 or secret in (os.getenv('DT23_INVITE'), os.getenv(
            'DT23_INVITE_V2' if admin else 'DT23_EXPORT')):
        st.warning('Chức năng này chưa mở.')
        return False
    now = time.monotonic()
    state = st.session_state
    marker = hashlib.sha256(secret.encode()).hexdigest()
    prior, until = state.get(key, ('', 0))
    if until > now and secrets.compare_digest(marker, prior):
        return True
    if state.get('blocked_until', 0) > now:
        st.warning('Vui lòng chờ trước khi thử lại.')
        return False
    with st.form('access_' + key, clear_on_submit=True):
        value = st.text_input('Khóa xuất dữ liệu' if admin else 'Mã mời', type='password',
                              max_chars=128, autocomplete='off')
        if st.form_submit_button('Tiếp tục'):
            if secrets.compare_digest(value.encode(), secret.encode()):
                state[key] = (marker, now + (300 if admin else 1800))
                st.rerun()
            state['blocked_until'] = now + 5
            st.error('Mã không hợp lệ.')
    return False


def export_page(st):
    st.subheader('Xuất dữ liệu dành cho điều phối viên')
    if not access(st, admin=True):
        return
    if st.button('Đăng xuất'):
        st.session_state.pop('DT23_EXPORT', None)
        st.rerun()
    ref = remote_references()
    rows, sessions, withdrawals = database('export')
    batch, archive = human_bundle(ref, rows, sessions, withdrawals, sources={'render': withdrawals})
    st.write(f'{len(sessions)} phiên đã chốt, {len(rows)} lượt, {withdrawals} lượt rút lui.')
    st.download_button('Tải gói đối soát', archive, f'human-{batch}.zip', 'application/zip',
                       on_click='ignore')
