import pytest
from pathlib import Path
import json
import shutil
from uuid import uuid4
from src.common.contracts import HEADERS
from src.survey.storage import save, withdraw, read_table, write_table
from src.survey.survey_manager import submit

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT/'src/ui/app.py'


@pytest.fixture(scope='module')
def smoke_root(tmp_path_factory):
    from src.generator.dataset_builder import build_dataset
    root = tmp_path_factory.mktemp('isolated')
    shutil.copytree(ROOT/'config', root/'config')
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(root)
        build_dataset(json.loads(Path('config/captcha.json').read_bytes()),
                      'smoke', Path('data/captchas/smoke'))
    return root


@pytest.fixture
def isolated(smoke_root, monkeypatch):
    monkeypatch.chdir(smoke_root)
    for name in ('DT23_DB', 'RENDER_SERVICE_ID', 'DT23_OPEN'):
        monkeypatch.delenv(name, raising=False)

@pytest.fixture
def lab(tmp_path):
    m,c,o = [tmp_path/n for n in ('manifest.csv','common.csv','results.csv')]
    sample='S00001_Low'
    write_table(m,HEADERS['manifest'],[dict(sample_id=sample,source_id='S00001',level='Low',image_path=f'data/captchas/images/{sample}.png',label='ABCDE',split='test')])
    write_table(c,HEADERS['common'],[dict(sample_id=sample)])
    t={k:str(uuid4()) for k in ('session_id','participant_id','trial_id')}
    t.update(sample_id=sample,level='Low',consent='true',duration_ms='100')
    return m,c,o,t

def test_tc12(lab):
    m,c,o,t=lab
    r=submit(t,' abcde ',m,c)
    assert r['correct']=='1'
    save(r,o); save(r,o)
    assert len(read_table(o,'human'))==1
    with pytest.raises(ValueError): save(dict(r,trial_id=str(uuid4())),o)

@pytest.mark.parametrize('answer,status',[('wrong','answered'),(' ','blank')])
def test_tc13(lab,answer,status):
    m,c,o,t=lab
    r=submit(t,answer,m,c)
    assert (r['correct'],r['status'])==('0',status)

def test_tc14(lab):
    m,c,o,t=lab
    with pytest.raises(ValueError): submit(dict(t,consent='false'),'ABCDE',m,c)
    r=submit(dict(t,email='private'),'ABCDE',m,c)
    assert set(r)==set(HEADERS['human'])
    save(r,o); withdraw(t['session_id'],o)
    assert read_table(o,'human')==[]


def test_wrong_level(lab):
    m, c, _, t = lab
    with pytest.raises(ValueError):
        submit(dict(t, level='High'), 'ABCDE', m, c)


def test_ui(tmp_path, isolated):
    from streamlit.testing.v1 import AppTest
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    next(b for b in app.button if b.label == 'Từ chối').click().run()
    assert not app.exception and 'survey' not in app.session_state
    app.radio[0].set_value('Thống kê').run()
    assert not app.exception and not app.error and len(app.dataframe[0].value) == 9
    app.radio[0].set_value('Khảo sát').run()
    next(b for b in app.button if b.label.startswith('Đồng ý')).click().run()
    assert not app.exception and len(app.text_input) == 1
    app.session_state.survey['output'] = tmp_path/'results.csv'
    start = app.session_state.survey['start']
    app.run()
    assert app.session_state.survey['start'] == start
    app.button[0].click().run()
    assert 'survey' not in app.session_state and not (tmp_path/'results.csv').exists()


def test_existing_smoke_roundtrip(tmp_path, recorded):
    from src.survey.storage import commit_session
    ref = recorded
    batch = ref['records']
    out = tmp_path/'results.csv'
    for _ in range(2):
        commit_session(out, ref['identity'], batch, ref['data'], ref['common'])
    assert read_table(out, 'human') == batch
    with pytest.raises(ValueError):
        commit_session(out, ref['identity'], batch[:-1], ref['data'], ref['common'])


@pytest.mark.parametrize('changes', [
    {'duration_ms':'-1'}, {'duration_ms':'inf'}, {'duration_ms':'nan'},
    {'session_id':'bad'}, {'trial_id':''}, {'sample_id':'S00002_Low'},
])
def test_invalid_trial(lab, changes):
    m,c,_,t = lab
    with pytest.raises(ValueError):
        submit(dict(t, **changes), 'ABCDE', m, c)


def test_clock():
    from src.survey.survey_manager import elapsed_ms
    assert elapsed_ms(200, 1000000200) == 1000
    with pytest.raises(ValueError):
        elapsed_ms(100, 99)


def test_confirm_existing_batch(tmp_path, recorded):
    from streamlit.testing.v1 import AppTest
    batch = recorded['records']
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    next(b for b in app.button if b.label.startswith('Đồng ý')).click().run()
    output = tmp_path/'confirmed.csv'
    app.session_state.survey.update(output=output, records=batch)
    app.run()
    assert not output.exists()
    next(b for b in app.button if b.label.startswith('Xác nhận')).click().run()
    assert not app.exception and read_table(output, 'human') == batch
    assert 'survey' not in app.session_state


@pytest.fixture
def recorded(tmp_path, isolated):
    """Exercise the blank-input contract only in pytest's temporary smoke sandbox."""
    from src.ui.app import references
    from src.survey.survey_manager import score
    ref = references('smoke')
    keys = dict(session_id=str(uuid4()), participant_id=str(uuid4()))
    rows = [score(dict(keys, trial_id=str(uuid4()), sample_id=k,
                       level=ref['index'][k]['level'], consent='true', duration_ms='0'),
                  '', ref['data'], ref['common']) for k in ref['order']]
    return dict(ref, **keys, output=tmp_path/'results.csv', records=rows)


def test_lost_response_after_commit(recorded):
    from src.survey.ledger import local
    from src.ui.app import reconcile
    s = dict(recorded, pending='commit')
    assert local('begin', s) == 'open'

    def lose_response(action, session):
        result = local(action, session)
        if action == 'commit':
            raise OSError('response lost')
        return result

    with pytest.raises(OSError):
        reconcile(lose_response, s)
    assert reconcile(local, s) == 'confirmed'
    assert local('withdraw', s) == 'confirmed'
    assert local('commit', s) == 'confirmed'
    assert local('export', s) == (s['records'], {s['session_id']:s['participant_id']}, 0)


def test_withdraw_retries_without_answers(tmp_path):
    from src.survey.ledger import init, transaction, transition, snapshot
    key = dict(session_id=str(uuid4()), participant_id=str(uuid4()))
    with transaction(tmp_path/'ledger.db') as run:
        init(run)
        assert transition(run, 'scope', 'begin', key) == 'open'
        for action in ('withdraw','withdraw','commit','status'):
            assert transition(run, 'scope', action, key) == 'withdrawn'
        assert snapshot(run, 'scope') == ([],{},1)
        assert run('SELECT sid,pid FROM dt23_registry').fetchone() == (None,None)


def test_rollback_and_missing_batch(recorded):
    from src.survey.ledger import local, transaction, transition
    from src.evaluation.comparison import aggregate
    s = recorded
    local('begin', s)
    file = s['output'].with_suffix('.ledger.sqlite3')
    with pytest.raises(OSError):
        with transaction(file) as run:
            transition(run, s['identity']['dataset_version'], 'commit', s)
            raise OSError('rollback')
    assert local('status', s) == 'open'
    local('commit', s)
    with transaction(file) as run:
        run('DELETE FROM dt23_answers WHERE sid=?', (s['session_id'],))
    rows, sessions, _ = local('export', s)
    assert not rows and len(sessions)==1
    _, shared = aggregate(s['data'], s['common'], {'Human':rows}, sessions)
    assert sum(int(r['missing']) for r in shared if r['method']=='Human') == 15
    with pytest.raises(ValueError):
        local('withdraw', s)


def test_export_binding(recorded, tmp_path):
    from src.survey.bundle import human_bundle
    from src.evaluation.comparison import read_batch
    from zipfile import ZipFile
    s = recorded
    registry = {s['session_id']:s['participant_id']}
    batch, blob = human_bundle(s, s['records'], registry, 0)
    path = tmp_path/'export.zip'
    path.write_bytes(blob)
    args = s['identity'], s['data'], s['common']
    rows, roster, meta = read_batch(path, *args)
    assert (rows, roster, meta['export_id']) == (s['records'],registry,batch)
    with ZipFile(path) as archive:
        archive.extractall(tmp_path)
    csv = tmp_path/'results.csv'
    original = csv.read_bytes()
    csv.write_bytes(original+b'\n')
    with pytest.raises(ValueError):
        read_batch(csv,*args)
    csv.write_bytes(original)
    (tmp_path/'sessions.json').write_bytes(b'{}')
    with pytest.raises(ValueError):
        read_batch(csv,*args)


def test_enrollment_paused(monkeypatch):
    from src.survey.remote import enrollment_open
    monkeypatch.delenv('DT23_OPEN', raising=False)
    assert not enrollment_open()
    monkeypatch.setenv('DT23_OPEN', 'true')
    assert not enrollment_open()


def test_render_rejects_old_invitation(monkeypatch):
    from pathlib import Path
    from streamlit.testing.v1 import AppTest
    for key in ['DT23_DB','DT23_IMAGES','DT23_IMAGES_2','DT23_INVITE']:
        monkeypatch.setenv(key, 'unused')
    monkeypatch.delenv('DT23_OPEN', raising=False)
    app = AppTest.from_file(str(APP), default_timeout=30)
    app.query_params['invite']='unused'
    app.run()
    assert not app.exception and not app.button and not app.radio
    assert 'tạm dừng' in app.info[-1].value


def test_smoke_initial_publish_failure(recorded, monkeypatch):
    import os
    from src.survey.storage import commit_session
    s = recorded
    original = os.replace
    def fail_last(source, target):
        if target == s['output']:
            raise OSError('cannot publish')
        original(source,target)
    monkeypatch.setattr(os, 'replace', fail_last)
    with pytest.raises(OSError):
        commit_session(s['output'],s['identity'],s['records'],s['data'],s['common'])
    assert not s['output'].exists()
    assert not s['output'].with_suffix('.metadata.json').exists()


def test_retry_never_changes_confirmed_decision():
    from src.ui.app import reconcile
    calls = []
    def perform(action, s):
        calls.append(action)
        return 'confirmed'
    assert reconcile(perform, {'pending':'withdraw'}) == 'confirmed'
    assert calls == ['status']


def test_fail_closed_on_unknown_transaction():
    from src.ui.app import reconcile
    with pytest.raises(ValueError):
        reconcile(lambda *_:'unknown', {'pending':'withdraw'})


def test_legacy_reconciliation(recorded):
    from src.survey.ledger import local, transaction
    s = recorded
    path = s['output']
    path.with_suffix('.metadata.json').write_text(json.dumps(s['identity']))
    write_table(path, HEADERS['human'], s['records'])
    expected = s['records'], {s['session_id']: s['participant_id']}, 0
    assert local('export', s) == local('export', s) == expected
    for changed in ([], s['records'][:-1], [dict(r, duration_ms='42') for r in s['records']]):
        write_table(path, HEADERS['human'], changed)
        with pytest.raises(ValueError):
            local('export', s)
    write_table(path, HEADERS['human'], s['records'])
    assert local('export', s) == expected
    with transaction(path.with_suffix('.ledger.sqlite3')) as run:
        run('DELETE FROM dt23_answers')
    with pytest.raises(ValueError, match='ledger mismatch'):
        local('export', s)


def test_overlapping_exports(recorded, tmp_path):
    from src.survey.bundle import human_bundle
    from src.evaluation.comparison import merge_batches
    s = recorded
    roster = {s['session_id']: s['participant_id']}

    def archive(name, sources, rows):
        path = tmp_path / (name + '.zip')
        path.write_bytes(human_bundle(s, rows, roster if rows else {}, sum(sources.values()),
                                      sources=sources)[1])
        return path

    a = archive('a', {'local': 2}, s['records'])
    b = archive('b', {'local': 3}, s['records'])
    c = archive('c', {'render': 1}, [])
    d = archive('d', {'local': 3, 'render': 1}, s['records'])
    args = s['identity'], s['data'], s['common']
    for paths in ([a, a, b, c, c, d], [d, c, b, a]):
        rows, registry, exports, totals = merge_batches(paths, *args)
        assert rows == s['records'] and registry == roster and len(exports) == 4
        assert totals == {'local': 3, 'render': 1}
    conflict = archive('conflict', {'local': 2}, s['records'][:-1])
    with pytest.raises(ValueError, match='Conflicting session'):
        merge_batches([a, conflict], *args)
