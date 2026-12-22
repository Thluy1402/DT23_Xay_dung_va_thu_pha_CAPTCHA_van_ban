from src.evaluation.metrics import summarize

def test_tc15():
    rows=[dict(run_id='test',sample_id=f'S0000{i}_Low',level='Low',method='OCR',prediction=p,status=s,correct=c,duration_ms=t) for i,(p,s,c,t) in enumerate([('ABCDE','answered','1','10'),('ABCDE','answered','1','20'),('','blank','0','30'),('','technical_error','','')],1)]
    r=summarize(rows,'OCR','Low',5,0)
    assert r['accuracy_pct']==str(200/3)
    assert r['missing']=='1' and r['blank']=='1' and r['technical_errors']=='1'
    assert float(r['mean_ms'])==20
    assert summarize([],'CNN','High',0,0)['accuracy_pct']=='CHƯA ĐO'


def test_empty_session_and_scopes():
    from src.evaluation.comparison import aggregate
    data = [dict(sample_id=str(i), level='Low', split='test') for i in range(6)]
    full, common = aggregate(data, data[:5], {}, {'lost':'participant'})
    assert len(full) == 6 and len(common) == 9
    assert full[0]['expected'] == '6'
    assert common[0]['missing'] == '5'
    assert common[3]['expected'] == '5'
    assert all(r['accuracy_pct'] == 'CHƯA ĐO' for r in full+common)


def test_even_and_plot(tmp_path):
    from src.evaluation.charts import plot
    from src.evaluation.metrics import FIELDS
    from src.survey.storage import write_table
    rows = [dict(run_id='test', sample_id=f'S0000{i}_Low', level='Low',
                 method='CNN', prediction='ABC', status='answered',
                 correct='0', duration_ms=str(t))
            for i,t in enumerate([1, 10, 20, 81], 1)]
    result = summarize(rows, 'CNN', 'Low', 5, 1)
    assert float(result['median_ms']) == 15 and float(result['mean_ms']) == 28
    csv = tmp_path/'summary.csv'
    write_table(csv, FIELDS, [result, summarize([], 'OCR', 'Low', 0, 0)])
    assert plot(csv, tmp_path/'summary.png').read_bytes().startswith(b'\x89PNG')


def test_cnn_metadata(tmp_path, monkeypatch):
    import hashlib
    import json
    import pytest
    from src.common.contracts import HEADERS
    from src.survey.storage import write_table
    from src.evaluation import comparison
    identity = {'profile': 'full'}
    def require_match(left, right):
        if left != right:
            raise ValueError('Dataset mismatch')
    monkeypatch.setattr(comparison, 'require_same_dataset', require_match)
    path = tmp_path/'results.csv'
    sample = 'S00001_Low'
    manifest = [dict(sample_id=sample, source_id='S00001', level='Low',
                     image_path=f'data/captchas/images/{sample}.png', label='ABCDE', split='test')]
    write_table(path, HEADERS['machine'], [dict(run_id='test', sample_id=sample,
                level='Low', method='CNN', prediction='', status='technical_error',
                correct='', duration_ms='')])
    meta = dict(dataset_identity=identity, run_id='test', method='CNN',
                results_csv_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    def load(metadata):
        path.with_suffix('.metadata.json').write_text(json.dumps(metadata), encoding='utf-8')
        return comparison.load_results(path, 'CNN', identity, manifest, [])
    assert len(load(meta)) == 1
    with pytest.raises(ValueError):
        load(identity)
    for field in meta:
        with pytest.raises(ValueError):
            load({k:v for k,v in meta.items() if k != field})
    for update in [dict(run_id='other'), dict(method='OCR'), dict(results_csv_sha256='bad'),
                   dict(dataset_identity={'profile':'smoke'})]:
        with pytest.raises(ValueError):
            load(dict(meta, **update))


def test_atomic_report_failure(tmp_path, monkeypatch):
    import pytest
    from src.evaluation import comparison
    full, shared = comparison.aggregate([], [], {}, {})
    original = comparison.write_table
    def interrupt(path, fields, rows):
        if path.name == 'common.csv':
            raise OSError('disk full')
        original(path, fields, rows)
    monkeypatch.setattr(comparison, 'write_table', interrupt)
    dest = tmp_path/'new'
    with pytest.raises(OSError):
        comparison.publish(dest,full,shared,{'status':'preliminary'})
    assert not dest.exists()
    monkeypatch.setattr(comparison, 'write_table', original)
    a,b = comparison.publish(dest,full,shared,{'status':'preliminary'})
    assert a.exists() and b.exists() and (dest/'report.json').exists()
    with pytest.raises(ValueError):
        comparison.publish(dest,full,shared,{})


def test_eligibility_fails_without_people():
    from src.evaluation.comparison import eligible
    assert not eligible([], {}, {})
    assert not eligible([], {str(i):str(i) for i in range(10)}, {})


def test_distinct_people_gate_is_separate_from_counts():
    from uuid import uuid4
    from src.evaluation.comparison import verified_counts
    # Threshold arithmetic only, no trial data or exported results.
    ids = {str(uuid4()):str(uuid4()) for _ in range(10)}
    codes = {k:str(uuid4()) for k in ids}
    counts = dict.fromkeys(ids,15)
    first, second = list(ids)[:2]
    assert verified_counts(counts, ids, codes)
    assert not verified_counts(counts, ids, ids)
    assert not verified_counts(counts, ids, {})
    assert not verified_counts(counts, ids, {**codes,first:codes[second]})
    assert not verified_counts({**counts,first:14}, ids, codes)
    assert not verified_counts(counts, {**ids,first:ids[second]}, codes)
