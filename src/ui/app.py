"""Local CAPTCHA study • Trần Thế Quân, with Codex assistance."""
import csv
import hashlib
import io
import json
import os
import random
import time
from collections import Counter
from pathlib import Path
from uuid import uuid4

import streamlit as st

from src.common.contracts import validate_table
from src.common.utils import dataset_identity, resolve_image, require_same_dataset
from src.evaluation.comparison import aggregate, load_results
from src.survey.storage import read_table, commit_session, count_withdrawal
from src.survey.survey_manager import score, elapsed_ms
from src.survey.remote import access, database, enrollment_open, export_page, remote_references
from src.survey.ledger import local
from src.survey.bundle import human_bundle

REMOTE = bool(os.getenv('DT23_DB') or os.getenv('RENDER_SERVICE_ID'))

CONFIG = json.loads(Path('config/survey.json').read_bytes())
STYLE = """
<style>
.stMain {background:linear-gradient(150deg,#35c9bd12,transparent 45%,#6161ee0d)}
.stMainBlockContainer {max-width:1030px;padding-top:3.8rem}
.banner {background:radial-gradient(circle at 95% 125%,#178984,transparent 50%),
linear-gradient(115deg,#101c39,#253976);color:white;padding:26px 32px;
border-radius:22px;margin-bottom:12px;box-shadow:0 12px 28px #13215117}
.banner small {color:#86f5dc;letter-spacing:.18em;font-weight:700}
.banner h1 {color:white;font-size:clamp(25px,4vw,38px);letter-spacing:-.04em;padding:8px 0}
.banner p {margin:0;color:#dbeafe}
[data-testid=stMetric] {border:1px solid #8796bd45;padding:14px;border-radius:16px}
.stButton button,.stFormSubmitButton button {border-radius:12px;transition:transform .18s}
button[kind=primary],button[kind=primaryFormSubmit] {background:#146c69;border-color:#146c69;color:white}
[data-testid=stImage] img {border:8px solid white;border-radius:14px;box-shadow:0 5px 20px #11193222}
@media(prefers-reduced-motion:no-preference){
.banner {animation:enter .35s ease-out}
.stButton button:hover {transform:translateY(-2px)}
@keyframes enter {from {opacity:.6;transform:translateY(5px)}}}
</style>"""


@st.cache_data(max_entries=2, show_spinner='Đang xác minh bộ ảnh lần đầu. Vui lòng chờ…')
def verified_release(profile, fingerprint):
    """Invalidate the expensive pixel check when the local release changes."""
    return dataset_identity(profile)


def release_identity(profile, base):
    files = [base/name for name in ('manifest.csv', 'common.csv', 'metadata.json')]
    files += [Path('config/captcha.json'), *sorted(Path('src/generator').glob('*.py'))]
    digest = hashlib.sha256()
    for path in files:
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    with os.scandir(base/'images') as entries:
        for entry in sorted(entries, key=lambda item: item.name):
            stat = entry.stat(follow_symlinks=False)
            digest.update(repr((entry.name, stat.st_size, stat.st_mtime_ns, stat.st_mode)).encode())
    return verified_release(profile, digest.hexdigest())


def references(profile):
    sub = 'smoke' if profile == 'smoke' else ''
    base = Path('data/captchas') / sub
    identity = release_identity(profile, base)
    output = Path('data/survey') / sub / 'results.csv'
    data = read_table(base/'manifest.csv', 'manifest')
    common = read_table(base/'common.csv', 'common')
    validate_table(common, 'common', data)
    ids = [r['sample_id'] for r in common]
    index = {r['sample_id']: r for r in data if r['sample_id'] in ids}
    if (len(ids) != CONFIG['common_count'] or
            Counter(r['level'] for r in index.values()) !=
            {level: CONFIG['per_level'] for level in CONFIG['levels']}):
        raise ValueError('Invalid selection')
    hashes = json.loads((base/'metadata.json').read_bytes())['sha256']
    checks = {key: hashes[f'images/{key}.png'] for key in ids}
    return dict(identity=identity, base=base, output=output, data=data, checks=checks,
                common=common, index=index, order=ids)


def dashboard(profile):
    import altair as alt
    import pandas as pd
    ref = references(profile)
    output = ref['output']
    paths = {} if profile == 'full' else {'Human': output}
    if profile == 'full':
        paths.update({m: Path('evidence')/m.lower()/'results.csv' for m in ('OCR', 'CNN')})
    results = {}
    for method, path in paths.items():
        if not path.exists():
            continue
        if not path.with_suffix('.metadata.json').is_file():
            st.warning(f'{method} • Thiếu {path.with_suffix(".metadata.json").as_posix()}. '
                       'Đã bỏ qua CSV chưa xác minh.')
            continue
        if profile == 'smoke':
            require_same_dataset(ref['identity'], json.loads(path.with_suffix('.metadata.json').read_bytes()))
            results[method] = read_table(path, 'human')
            validate_table(results[method], 'human', ref['data'], ref['common'])
        else:
            try:
                results[method] = load_results(path, method, ref['identity'], ref['data'], ref['common'])
            except (ValueError, OSError, csv.Error):
                st.warning(f'{method} • Đã bỏ qua vì không xác minh được run, checksum hoặc nội dung.')
    if profile == 'full':
        human, sessions, withdrawals = local('export', ref)
        results['Human'] = human
        batch, archive = human_bundle(ref, human, sessions, withdrawals)
        st.download_button('Tải bản đối soát cục bộ', archive, f'human-{batch}.zip',
                           'application/zip', on_click='ignore')
    else:
        human = results.get('Human', [])
        sessions = {r['session_id']: r['participant_id'] for r in human}
        withdrawals = 0
    st.warning('Báo cáo sơ bộ trên máy. Chưa xác minh số người riêng biệt hoặc gộp dữ liệu Render.')
    valid = [r for r in human if r['status'] != 'technical_error']
    counts = Counter(r['session_id'] for r in valid)
    complete = sum(n == 15 for n in counts.values())
    lost = len(set(sessions) - set(counts))
    if lost:
        st.error(f'{lost} phiên trong sổ không có lượt hợp lệ.')
    full, shared = aggregate(ref['data'], ref['common'], results, sessions)
    cols = st.columns(4)
    goal = CONFIG['min_participants']
    cols[0].metric('Phiên đủ 15 ảnh', str(complete) + (f' / {goal}' if profile == 'full' else ''))
    cols[1].metric('Lượt hợp lệ', len(valid))
    cols[2].metric('Bỏ trống', sum(r['status'] == 'blank' for r in valid))
    counter = output.with_name('withdrawals.csv')
    cols[3].metric('Rút lui đã ghi', withdrawals if profile == 'full' else (
        int(counter.read_text().splitlines()[1]) if counter.exists() else 0))
    if profile == 'full':
        st.progress(min(complete/goal, 1.), text=f'Mục tiêu • {goal} người khác nhau, {goal*15} lượt')
    st.caption('Số phiên không xác nhận số người khác nhau. Bảng tính cả lượt hợp lệ của phiên thiếu.')
    missing = [m for m in ('Human', 'OCR', 'CNN') if not results.get(m)]
    if missing:
        st.info('Chưa có dữ liệu • ' + ', '.join(missing))
    mode = st.radio('Phạm vi', ['Common', 'Full Test'] if profile == 'full' else ['Common'],
                    horizontal=True)
    rows = shared if mode == 'Common' else full
    st.caption('Cùng 15 ảnh • 5 ảnh mỗi mức' if mode == 'Common' else 'Toàn bộ tập test • chỉ OCR và CNN')
    frame = pd.DataFrame(rows)
    for key in frame.columns[2:]:
        frame[key] = pd.to_numeric(frame[key].replace('CHƯA ĐO', None))
    stat = st.selectbox('Chỉ số', ['Độ chính xác (%)', 'Trung bình (ms)', 'Trung vị (ms)', 'Lỗi kỹ thuật (%)'])
    key = {'Độ chính xác (%)':'accuracy_pct', 'Trung bình (ms)':'mean_ms',
           'Trung vị (ms)':'median_ms', 'Lỗi kỹ thuật (%)':'error_pct'}[stat]
    measured = frame[frame.method.isin([m for m in results if results[m]])].dropna(subset=[key])
    if not measured.empty:
        chart = alt.Chart(measured).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
            x=alt.X('level:N', sort=CONFIG['levels'], title=None, axis=alt.Axis(labelAngle=0)),
            xOffset='method:N', y=alt.Y(key+':Q', title=stat,
                scale=alt.Scale(domain=[0,100]) if key.endswith('pct') else alt.Scale(zero=True)),
            color=alt.Color('method:N', title=None, scale=alt.Scale(
                domain=['Human','OCR','CNN'], range=['#0d9488','#6366f1','#e58a26'])),
            tooltip=['method','level','valid',alt.Tooltip(key+':Q',format='.2f')])
        st.altair_chart(chart.properties(height=285), width='stretch')
    else:
        st.info('Chưa đo chỉ số này.')
    frame.columns = ['Phương pháp','Mức','Dự kiến','Hợp lệ','Đúng','Sai','Trống','Thiếu',
                     'Lỗi','Loại','Đúng (%)','Lỗi (%)','TB (ms)','Trung vị (ms)']
    st.dataframe(frame.round(2).astype(object).where(frame.notna(), 'CHƯA ĐO').astype(str),
                 hide_index=True, width='stretch')
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
    st.download_button('Tải bảng tổng hợp', buffer.getvalue().encode('utf-8-sig'),
                       f'preliminary_{profile}_{mode}.csv', 'text/csv')
    if profile == 'full' and not missing and st.button('Xuất báo cáo sơ bộ'):
        from src.evaluation.comparison import publish
        root = Path('evidence/comparison') / uuid4().hex
        publish(root, full, shared, {'status': 'preliminary'}, charts=True)
        st.success(f'Đã xuất tại {root}')


def finish(message):
    del st.session_state.survey
    st.session_state.pop('DT23_INVITE_V2', None)
    st.session_state.notice = message
    st.rerun()


def handle_decision(s, n):
    perform = database if REMOTE else local
    pending = s.get('pending')
    if pending:
        st.warning('Đang đối soát. Không đóng hoặc tải lại trang.')
        if not st.button('Kiểm tra và thử lại', type='primary'):
            return True
    elif st.button('Dừng và rút lui', key='withdraw'):
        s['pending'] = 'withdraw'
    elif n == 15:
        st.success('Đã trả lời 15 ảnh. Sau khi xác nhận, bạn không thể rút lui.')
        if not st.button('Xác nhận kết thúc', type='primary'):
            return True
        s['pending'] = 'commit'
    else:
        return False
    try:
        decision = reconcile(perform, s)
    except (OSError, ValueError, KeyError):
        if not pending:
            st.rerun()
        st.error('Chưa xác minh được trạng thái. Giữ trang này và thử lại.')
        return True
    if decision == 'confirmed':
        finish('Phiên đã được lưu. Không có thao tác rút lui nào được ghi nhận.')
    elif decision == 'withdrawn':
        finish('Đã rút lui. Không lưu câu trả lời.')
    return True


def reconcile(perform, s):
    decision = perform('status', s)
    if decision == 'open':
        decision = perform(s['pending'], s)
    if decision not in ('confirmed', 'withdrawn'):
        raise ValueError('Unknown outcome')
    return decision


def survey(s, received):
    n = len(s['records'])
    st.progress(n/15, text=f'Đã trả lời {n} / 15')
    if s['identity']['profile'] == 'full':
        if handle_decision(s, n):
            return
    else:
        if st.button('Dừng và rút lui', key='withdraw'):
            count_withdrawal(s['output'])
            finish('Đã dừng chạy thử.')
        if n == 15:
            if st.button('Xác nhận kết thúc', type='primary'):
                commit_session(s['output'], s['identity'], s['records'], s['data'], s['common'])
                finish('Đã lưu phiên thử.')
            return
    sample = s['order'][n]
    row = s['index'][sample]
    with st.container(border=True):
        st.subheader(f'Ảnh {n+1:02d} / 15')
        png = s['images'][sample] if REMOTE else resolve_image(row['image_path']).read_bytes()
        if hashlib.sha256(png).hexdigest() != s['checks'][sample]:
            raise ValueError('Image changed during session')
        st.columns([1,3,1])[1].image(png, width=320)
        if s['start'] is None:
            s['start'] = time.monotonic_ns()
        with st.form(s['trial_id'], clear_on_submit=True):
            answer = st.text_input('Nhập ký tự trong ảnh', key=s['trial_id'],
                                   placeholder='Có thể bỏ trống', autocomplete='off')
            sent = st.form_submit_button('Gửi và tiếp tục', type='primary', width='stretch')
        if sent:
            trial = {k:s[k] for k in ('session_id','participant_id','trial_id')}
            trial.update(sample_id=sample, level=row['level'], consent='true',
                         duration_ms=str(elapsed_ms(s['start'], received)))
            record = score(trial, answer, s['data'], s['common'])
            s['records'].append(record)
            s.update(start=None, trial_id=str(uuid4()))
            st.rerun()


def render() -> None:
    received = time.monotonic_ns()
    st.set_page_config(page_title='CAPTCHA Lab', page_icon='🔎', layout='wide')
    if REMOTE and 'invite' in st.query_params:
        del st.query_params['invite']
    if REMOTE and not all(os.getenv(k) for k in ('DT23_DB','DT23_IMAGES','DT23_IMAGES_2')):
        st.error('Khảo sát chưa sẵn sàng.')
        return
    st.markdown(STYLE, unsafe_allow_html=True)
    st.markdown("""<div class="banner"><small>ATTT &nbsp; / &nbsp; DT23</small>
    <h1>CAPTCHA Lab</h1><p>Khả năng đọc ký tự qua ba mức nhiễu</p></div>""", unsafe_allow_html=True)
    state = st.session_state
    if 'notice' in state:
        st.success(state.pop('notice'))
    if 'survey' in state:
        st.caption('Chạy thử' if state.survey['identity']['profile']=='smoke' else 'Khảo sát chính thức')
        survey(state.survey, received)
        return
    if REMOTE and st.query_params.get('export') == '1':
        export_page(st)
        return
    if REMOTE:
        state.pop('DT23_EXPORT', None)
    if REMOTE or os.environ.get('DT23_PARTICIPANT_ONLY') == '1':
        page, profile = 'Khảo sát', 'full'
        st.caption('Khảo sát chính thức · Mỗi người vui lòng tham gia một lần.')
        if REMOTE:
            st.info('Render lưu lượt đã xác nhận trên PostgreSQL và có thể xử lý địa chỉ IP khi kết nối. '
                    'Thời gian đo bao gồm độ trễ mạng. Chỉ nhập ký tự trong ảnh.')
    else:
        left, right = st.columns(2)
        page = left.radio('Không gian', ['Khảo sát', 'Thống kê'], horizontal=True)
        profile = right.radio('Bộ ảnh', ['smoke','full'], horizontal=True,
                              format_func=lambda x: 'Chạy thử' if x=='smoke' else 'Chính thức')
    if profile == 'smoke':
        st.info('Chạy thử • Kết quả lưu riêng và không tính vào nghiên cứu.')
    elif not REMOTE and not Path('data/captchas/manifest.csv').exists():
        st.warning('Chưa có bộ ảnh full đã duyệt. Chưa thể khảo sát hoặc so sánh chính thức.')
        return
    if page == 'Thống kê':
        dashboard(profile)
        return
    if profile == 'full' and not enrollment_open():
        st.info('Khảo sát chính thức đang tạm dừng để đối soát kết quả.')
        return
    if REMOTE and not access(st):
        return
    with st.container(border=True):
        st.subheader('Bạn có muốn tham gia?')
        st.write('Bạn sẽ đọc 15 ảnh theo thứ tự ngẫu nhiên, mỗi mức nhiễu có 5 ảnh. '
                 'Có thể bỏ trống và lượt đó được tính sai.')
        st.write('Khảo sát tự nguyện. Mỗi lượt ghi mã ngẫu nhiên, ảnh, mức nhiễu, trạng thái, '
                 'đúng/sai và thời gian. Không lưu nội dung nhập, tên hoặc thông tin liên hệ.')
        st.caption('Quân và Lũy giữ kết quả đến khi chấm xong, muộn nhất ngày 20/01/2027. Có thể rút lui trước '
                   'khi xác nhận. Tải lại trang sẽ mất phiên chưa chốt. Sau khi lưu không thể tìm theo tên.')
        yes, no = st.columns([2,1])
        if no.button('Từ chối', width='stretch'):
            st.info('Không có dữ liệu nào được ghi.')
        if yes.button('Đồng ý và bắt đầu', type='primary', width='stretch'):
            s = remote_references() if REMOTE else references(profile)
            random.SystemRandom().shuffle(s['order'])
            s.update(session_id=str(uuid4()), participant_id=str(uuid4()), trial_id=str(uuid4()),
                     records=[], start=None)
            if profile == 'full':
                perform = database if REMOTE else local
                if perform('begin', s) != 'open':
                    raise ValueError('Session unavailable')
            state.survey = s
            st.rerun()


if __name__ == '__main__':
    try:
        render()
    except (ValueError, OSError, KeyError, IndexError, csv.Error):
        st.error('Không thể xác minh hoặc ghi dữ liệu. Kiểm tra ảnh, CSV, metadata và quyền truy cập.')
