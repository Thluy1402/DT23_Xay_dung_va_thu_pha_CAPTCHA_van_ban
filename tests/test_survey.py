import pytest
from uuid import uuid4
from src.common.contracts import HEADERS
from src.survey.storage import save, withdraw, read_table, write_table
from src.survey.survey_manager import submit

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


def test_ui(tmp_path):
    from pathlib import Path
    from streamlit.testing.v1 import AppTest
    if not Path('data/captchas/smoke/manifest.csv').exists():
        pytest.skip('Local smoke dataset required')
    app = AppTest.from_file(str(Path('src/ui/app.py').resolve()), default_timeout=30).run()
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


def test_existing_smoke_roundtrip(tmp_path):
    from pathlib import Path
    from src.ui.app import references
    from src.survey.storage import commit_session
    if not Path('data/captchas/smoke/manifest.csv').exists():
        pytest.skip('Local smoke dataset required')
    ref = references('smoke')
    if not ref['output'].exists():
        pytest.skip('No local smoke results')
    rows = read_table(ref['output'], 'human')
    batch = [r for r in rows if r['session_id'] == rows[0]['session_id']]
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


def test_confirm_existing_batch(tmp_path):
    from pathlib import Path
    from streamlit.testing.v1 import AppTest
    source = Path('data/survey/smoke/results.csv')
    if not source.exists():
        pytest.skip('Local smoke results required')
    rows = read_table(source, 'human')
    batch = [r for r in rows if r['session_id'] == rows[0]['session_id']]
    app = AppTest.from_file(str(Path('src/ui/app.py').resolve()), default_timeout=30).run()
    next(b for b in app.button if b.label.startswith('Đồng ý')).click().run()
    output = tmp_path/'confirmed.csv'
    app.session_state.survey.update(output=output, records=batch)
    app.run()
    assert not output.exists()
    next(b for b in app.button if b.label.startswith('Xác nhận')).click().run()
    assert not app.exception and read_table(output, 'human') == batch
    assert 'survey' not in app.session_state
