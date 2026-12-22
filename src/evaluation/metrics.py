"""Summary PA1, unrounded rates (AI-assisted draft)."""
from statistics import mean, median
from src.common.contracts import Row, validate, validate_summary

FIELDS = 'method level expected valid correct wrong blank missing technical_errors excluded accuracy_pct error_pct mean_ms median_ms'.split()


def summarize(records: list[Row], method: str, level: str, expected: int, excluded: int) -> Row:
    if any(type(v) is not int or v < 0 for v in (expected, excluded)):
        raise ValueError('Invalid counts')
    for r in records:
        validate(r, 'human' if method == 'Human' else 'machine')
        if (r['method'], r['level']) != (method, level):
            raise ValueError('Wrong group')
    valid = [r for r in records if r['status'] != 'technical_error']
    n = len(valid)
    good = sum(r['correct'] == '1' for r in valid)
    blank = sum(r['status'] == 'blank' for r in valid)
    errors = len(records) - n
    times = [float(r['duration_ms']) for r in valid]
    missing = expected - n - errors - excluded
    if missing < 0:
        raise ValueError('Too many observations')
    values = [method, level, expected, n, good, n-good-blank, blank, missing, errors, excluded,
              100*good/n if n else 'CHƯA ĐO', 100*errors/expected if expected else 'CHƯA ĐO',
              mean(times) if n else 'CHƯA ĐO', median(times) if n else 'CHƯA ĐO']
    row = dict(zip(FIELDS, map(str, values)))
    validate_summary([row])
    return row
